from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Tuple

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from .models import (
    Debate,
    DebateConfig,
    CreateDebateResponse,
    RunDebateResponse,
    DebateRound,
    JudgeVerdict,
    BestLine,
)
from .store import InMemoryStore
from .guards import is_unsafe_topic
from .llm import OpenRouterLLM, LLMError
from .prompts import (
    debater_system,
    debater_user_prompt,
    JUDGE_SYSTEM,
    judge_user_prompt,
)

app = FastAPI(title="Ragebait AIs API", version="1.0.0")

# Allow local dev frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = InMemoryStore()


ROUND_SEQUENCE = ["OPENING", "REBUTTAL", "CLOSING"]


def clamp_chars(text: str, limit: int) -> str:
    t = (text or "").strip()
    if len(t) <= limit:
        return t
    # hard clamp + ellipsis
    return t[: max(0, limit - 1)] + "…"


def judge_schema_json() -> str:
    # Provide the JSON schema as a hint (not guaranteed to be followed by all models).
    return json.dumps(JudgeVerdict.model_json_schema(), indent=2)


async def generate_debater_text(
    llm: OpenRouterLLM,
    role: str,
    cfg: DebateConfig,
    round_name: str,
    opponent_text: Optional[str],
) -> str:
    sys = debater_system(role, cfg)
    user = debater_user_prompt(cfg, round_name, opponent_text)

    raw = await llm.chat_completion(
        messages=[
            {"role": "system", "content": sys},
            {"role": "user", "content": user},
        ],
        temperature=0.9 if cfg.heat_level >= 4 else 0.75,
        max_tokens=350,
        response_format_json=False,
    )

    return clamp_chars(raw, cfg.time_limit_chars)


async def generate_judge_json(
    llm: OpenRouterLLM,
    round_name: str,
    topic: str,
    messages_for_round: List[Dict[str, Any]],
) -> Dict[str, Any]:
    schema = judge_schema_json()
    user = judge_user_prompt(round_name=round_name, topic=topic, messages=messages_for_round, schema_json=schema)

    # First attempt (ask for strict JSON)
    raw = await llm.chat_completion(
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM},
            {"role": "user", "content": user},
        ],
        temperature=0.2,
        max_tokens=650,
        response_format_json=True,
    )

    def parse_and_validate(s: str) -> Dict[str, Any]:
        obj = json.loads(s)
        JudgeVerdict.model_validate(obj)  # throws if invalid
        return obj

    try:
        return parse_and_validate(raw)
    except Exception:
        # Auto-retry once with a stronger instruction
        retry_user = (
            user
            + "\n\nCRITICAL: Your previous output was invalid. Return VALID JSON ONLY that matches the schema EXACTLY. "
              "No extra keys, no markdown, no commentary."
        )
        raw2 = await llm.chat_completion(
            messages=[
                {"role": "system", "content": JUDGE_SYSTEM},
                {"role": "user", "content": retry_user},
            ],
            temperature=0.0,
            max_tokens=650,
            response_format_json=True,
        )
        return parse_and_validate(raw2)


def compute_match_summary(round_judgments: List[Dict[str, Any]]) -> Tuple[str, BestLine]:
    # Tally winners by round
    a = 0
    b = 0
    for r in round_judgments:
        w = r.get("winner")
        if w == "debater_a":
            a += 1
        elif w == "debater_b":
            b += 1

    if a > b:
        winner = "debater_a"
    elif b > a:
        winner = "debater_b"
    else:
        winner = "tie"

    # Best line: pick the one from the last round by default (or first available)
    best_line_obj = None
    for r in reversed(round_judgments):
        if isinstance(r.get("best_line"), dict):
            best_line_obj = r["best_line"]
            break

    if not best_line_obj:
        best_line_obj = {"speaker": "debater_a", "text": "No best line available."}

    best_line = BestLine.model_validate(best_line_obj)
    return winner, best_line


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"ok": "true"}


@app.post("/api/debates", response_model=CreateDebateResponse)
def create_debate(cfg: DebateConfig) -> CreateDebateResponse:
    guard = is_unsafe_topic(cfg.topic)
    debate = store.create_debate(cfg)

    if not guard.allowed:
        debate.status = "REFUSED"
        debate.refusal_reason = f"{guard.reason} Safe alternative: {guard.safe_alternative}"
        store.save_debate(debate)
        return CreateDebateResponse(debate_id=debate.debate_id, status=debate.status)

    store.save_debate(debate)
    return CreateDebateResponse(debate_id=debate.debate_id, status=debate.status)


@app.get("/api/debates/{debate_id}", response_model=Debate)
def get_debate(debate_id: str) -> Debate:
    d = store.get_debate(debate_id)
    if not d:
        raise HTTPException(status_code=404, detail="debate not found")
    return d


@app.post("/api/debates/{debate_id}/run", response_model=RunDebateResponse)
async def run_debate(debate_id: str) -> RunDebateResponse:
    debate = store.get_debate(debate_id)
    if not debate:
        raise HTTPException(status_code=404, detail="debate not found")

    if debate.status == "REFUSED":
        return RunDebateResponse(
            debate_id=debate_id,
            status="REFUSED",
            refusal_reason=debate.refusal_reason,
            transcript=[],
            rounds=[],
            winner=None,
            best_line=None,
        )

    guard = is_unsafe_topic(debate.config.topic)
    if not guard.allowed:
        debate.status = "REFUSED"
        debate.refusal_reason = f"{guard.reason} Safe alternative: {guard.safe_alternative}"
        store.save_debate(debate)
        return RunDebateResponse(
            debate_id=debate_id,
            status="REFUSED",
            refusal_reason=debate.refusal_reason,
            transcript=[],
            rounds=[],
            winner=None,
            best_line=None,
        )

    try:
        llm = OpenRouterLLM()
    except LLMError as e:
        raise HTTPException(status_code=500, detail=str(e))

    cfg = debate.config

    transcript: List[Dict[str, Any]] = []
    round_judgments: List[Dict[str, Any]] = []
    rounds_out: List[DebateRound] = []

    msg_counter = 1

    def mid(role: str) -> str:
        nonlocal msg_counter
        if role == "debater_a":
            mid_ = f"A{msg_counter}"
        elif role == "debater_b":
            mid_ = f"B{msg_counter}"
        else:
            mid_ = f"J{msg_counter}"
        return mid_

    for i, round_name in enumerate(ROUND_SEQUENCE[: cfg.rounds]):
        # Debater A
        a_text = await generate_debater_text(
            llm=llm,
            role="debater_a",
            cfg=cfg,
            round_name=round_name,
            opponent_text=transcript[-1]["text"] if transcript else None,
        )
        a_id = f"A{msg_counter}"
        transcript.append({"id": a_id, "speaker": "debater_a", "round": round_name, "text": a_text})
        msg_counter += 1

        # Debater B
        b_text = await generate_debater_text(
            llm=llm,
            role="debater_b",
            cfg=cfg,
            round_name=round_name,
            opponent_text=a_text,
        )
        b_id = f"B{msg_counter}"
        transcript.append({"id": b_id, "speaker": "debater_b", "round": round_name, "text": b_text})
        msg_counter += 1

        # Judge for this round
        messages_for_round = [
            {"id": a_id, "speaker": "debater_a", "text": a_text},
            {"id": b_id, "speaker": "debater_b", "text": b_text},
        ]
        try:
            judge_obj = await generate_judge_json(
                llm=llm,
                round_name=round_name,
                topic=cfg.topic,
                messages_for_round=messages_for_round,
            )
        except (json.JSONDecodeError, ValidationError) as e:
            debate.status = "ERROR"
            debate.refusal_reason = f"Judge JSON validation failed: {str(e)[:200]}"
            store.save_debate(debate)
            return RunDebateResponse(
                debate_id=debate_id,
                status="ERROR",
                refusal_reason=debate.refusal_reason,
                transcript=transcript,
                rounds=rounds_out,
            )

        round_judgments.append(judge_obj)

        transcript.append(
            {"id": f"J{msg_counter}", "speaker": "judge", "round": round_name, "text": json.dumps(judge_obj)}
        )
        msg_counter += 1

        rounds_out.append(
            DebateRound(
                round_name=round_name, debater_a_text=a_text, debater_b_text=b_text, judge_json=judge_obj
            )
        )

    # Match summary
    winner, best_line = compute_match_summary(round_judgments)

    debate.status = "COMPLETED"
    debate.rounds = rounds_out
    store.save_debate(debate)

    return RunDebateResponse(
        debate_id=debate_id,
        status=debate.status,
        refusal_reason=None,
        transcript=transcript,
        rounds=rounds_out,
        winner=winner,
        best_line=best_line,
    )
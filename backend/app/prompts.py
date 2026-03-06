from __future__ import annotations

from typing import List, Dict
from .models import DebateConfig, RoundName
from .guards import heat_guardrail_text


SYSTEM_BASE = """You are in Ragebait AIs system, a clean aggressive arena.
Safety rules (mandatory):
- Roast ideas, not people.
- No slurs, harassment, hate, or identity-based insults.
- Do not target real private individuals.
- Keep it entertaining but safe and factual where possible.
"""

STYLE_GUIDE = {
    "meme": "Style: internet-meme cadence, clever punchlines, but safe.",
    "formal": "Style: formal, structured, academic debate tone.",
    "sports-caster": "Style: energetic sports-caster commentary; hype and play-by-play.",
    "anime-narrator": "Style: dramatic anime narrator; epic but safe.",
}

ROUND_INSTRUCTIONS = {
    "OPENING": "Round: OPENING. Give your opening statement. Be concise, strong, and clear.",
    "REBUTTAL": "Round: REBUTTAL. Directly rebut the opponent's claims. Point out flaws and counter-argue.",
    "CLOSING": "Round: CLOSING. Summarize your strongest points and land a memorable final line.",
}


def debater_system(role: str, cfg: DebateConfig) -> str:
    # role: "debater_a" or "debater_b"
    stance = "PRO" if role == "debater_a" else "CON"
    return (
        SYSTEM_BASE
        + "\n"
        + f"You are {role} arguing {stance}.\n"
        + STYLE_GUIDE[cfg.style.value]
        + "\n"
        + heat_guardrail_text(cfg.heat_level)
        + "\n"
        + "Hard constraint: Attack the argument, not the person.\n"
        + f"Hard constraint: Your response must be <= {cfg.time_limit_chars} characters.\n"
    )


def debater_user_prompt(cfg: DebateConfig, round_name: RoundName, opponent_text: str | None) -> str:
    prompt = [
        f"Topic: {cfg.topic}",
        ROUND_INSTRUCTIONS[round_name],
    ]
    if opponent_text:
        prompt.append("Opponent said:")
        prompt.append(opponent_text)
    prompt.append("Now respond as your role. Keep it sharp and within the character limit.")
    return "\n".join(prompt)


JUDGE_SYSTEM = """You are the JUDGE AI in Ragebait AIs.

You must return STRICT JSON ONLY with no extra text, no markdown, no code fences.

Your job is to analyze arguments logically and determine the winner.

Score each debater 0–10 (decimals allowed) on:
- logic
- evidence
- persuasion
- clarity
- tone_control

You must reference specific claims using message IDs (A1, B1, A2, B2, ...).

IMPORTANT:
You must actively detect logical fallacies used by debaters.

Common fallacies to detect include:
- ad_hominem: attacking the person instead of the argument
- strawman: misrepresenting opponent's argument
- false_dilemma: presenting only two choices when more exist
- anecdotal_evidence: relying on personal stories instead of data
- slippery_slope: claiming a small step leads to extreme outcomes
- appeal_to_emotion: using feelings instead of logic
- hasty_generalization: drawing conclusions from small evidence
- false_cause: assuming correlation means causation

If ANY fallacy appears, even mildly, include it in fallacies_detected.

Safety rules:
- Roast ideas, not people.
- No harassment, slurs, hate, or identity targeting.
- If a debater violates tone/safety, penalize tone_control.
"""

JUDGE_USER_TEMPLATE = """Evaluate this debate round.

Round: {round_name}
Topic: {topic}

Messages (with IDs):
{messages}

Return ONLY valid JSON matching exactly this schema:
{schema}

Extra requirements:
- key_reasons must be short, specific, and reference message IDs.
- fallacies_detected must list any logical fallacies detected for each debater.
- Use the fallacy names defined in the system prompt.
- If none are found, return [].
- best_line must quote a short line from A or B (must be present in messages).
- winner must be debater_a, debater_b, or tie.
"""


def judge_user_prompt(round_name: RoundName, topic: str, messages: List[Dict], schema_json: str) -> str:
    lines = []
    for m in messages:
        lines.append(f'{m["id"]} ({m["speaker"]}): {m["text"]}')
    joined = "\n".join(lines)
    return JUDGE_USER_TEMPLATE.format(
        round_name=round_name,
        topic=topic,
        messages=joined,
        schema=schema_json,
    )
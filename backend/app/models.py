from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator


class DebateStyle(str, Enum):
    meme = "meme"
    formal = "formal"
    sports_caster = "sports-caster"
    anime_narrator = "anime-narrator"


class DebateConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    topic: str = Field(..., min_length=3, max_length=220)
    rounds: int = Field(default=3, ge=1, le=5)
    heat_level: int = Field(default=2, ge=1, le=5)
    style: DebateStyle = Field(default=DebateStyle.meme)
    time_limit_chars: int = Field(default=800, ge=200, le=1600)

    @field_validator("topic")
    @classmethod
    def strip_topic(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("topic must not be empty")
        return v


RoundName = Literal["OPENING", "REBUTTAL", "CLOSING"]


class MetricScores(BaseModel):
    model_config = ConfigDict(extra="forbid")

    logic: float = Field(..., ge=0, le=10)
    evidence: float = Field(..., ge=0, le=10)
    persuasion: float = Field(..., ge=0, le=10)
    clarity: float = Field(..., ge=0, le=10)
    tone_control: float = Field(..., ge=0, le=10)


class JudgeScores(BaseModel):
    model_config = ConfigDict(extra="forbid")
    debater_a: MetricScores
    debater_b: MetricScores


class BestLine(BaseModel):
    model_config = ConfigDict(extra="forbid")
    speaker: Literal["debater_a", "debater_b"]
    text: str = Field(..., min_length=1, max_length=600)


class ImprovementTips(BaseModel):
    model_config = ConfigDict(extra="forbid")
    debater_a: List[str] = Field(default_factory=list, max_length=8)
    debater_b: List[str] = Field(default_factory=list, max_length=8)


class FallaciesDetected(BaseModel):
    model_config = ConfigDict(extra="forbid")
    debater_a: List[str] = Field(default_factory=list, max_length=10)
    debater_b: List[str] = Field(default_factory=list, max_length=10)


class JudgeVerdict(BaseModel):
    """
    Strict schema for Judge JSON output. MUST validate.
    """
    model_config = ConfigDict(extra="forbid")

    round: RoundName
    scores: JudgeScores
    winner: Literal["debater_a", "debater_b", "tie"]
    key_reasons: List[str] = Field(default_factory=list, max_length=6)
    fallacies_detected: FallaciesDetected
    best_line: BestLine
    improvement_tips: ImprovementTips


class DebateRound(BaseModel):
    model_config = ConfigDict(extra="forbid")

    round_name: RoundName
    debater_a_text: str
    debater_b_text: str
    judge_json: Dict[str, Any]  # stored object (validated separately)


class Debate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    debate_id: str
    status: Literal["CREATED", "COMPLETED", "REFUSED", "ERROR"] = "CREATED"
    created_at: datetime
    config: DebateConfig
    refusal_reason: Optional[str] = None
    rounds: List[DebateRound] = Field(default_factory=list)


class CreateDebateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    debate_id: str
    status: str


class RunDebateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    debate_id: str
    status: str
    refusal_reason: Optional[str] = None
    transcript: List[Dict[str, Any]] = Field(default_factory=list)
    rounds: List[DebateRound] = Field(default_factory=list)
    winner: Optional[Literal["debater_a", "debater_b", "tie"]] = None
    best_line: Optional[BestLine] = None
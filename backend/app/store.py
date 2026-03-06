from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, Optional
import secrets

from .models import Debate, DebateConfig


@dataclass
class InMemoryStore:
    debates: Dict[str, Debate]

    def __init__(self) -> None:
        self.debates = {}

    def create_debate(self, cfg: DebateConfig) -> Debate:
        debate_id = secrets.token_urlsafe(10)
        d = Debate(
            debate_id=debate_id,
            status="CREATED",
            created_at=datetime.now(timezone.utc),
            config=cfg,
            rounds=[],
        )
        self.debates[debate_id] = d
        return d

    def get_debate(self, debate_id: str) -> Optional[Debate]:
        return self.debates.get(debate_id)

    def save_debate(self, debate: Debate) -> None:
        self.debates[debate.debate_id] = debate
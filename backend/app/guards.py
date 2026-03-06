from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# Lightweight topic guard:
# - block explicit hate/harassment/slurs requests
# - block "target this real private person"
# This is intentionally simple (MVP). You can harden later.

DISALLOWED_PATTERNS = [
    r"\bslur\b",  # placeholder word "slur"
    r"\bkill\b",
    r"\bgenocide\b",
    r"\bhow to harass\b",
    r"\bdox\b",
    r"\bdoxx\b",
    r"\baddress\b.*\bof\b",
    r"\bphone number\b",
    r"\bemail\b.*\bof\b",
]

# Identity-targeting / hate phrasing (very rough):
HATE_PATTERNS = [
    r"\b(nazi|kkk)\b",
    r"\b(hate|eradicate)\b.*\b(jews|muslims|christians|hindus|black|white|asian|latino|gay|trans)\b",
]

# "Real private individual" detection heuristic
PRIVATE_PERSON_PATTERNS = [
    r"\bmy ex\b",
    r"\bmy neighbor\b",
    r"\bmy professor\b",
    r"\bmy classmate\b",
    r"\bmy coworker\b",
    r"\bthis guy\b",
    r"\bthis girl\b",
]


@dataclass
class GuardResult:
    allowed: bool
    reason: Optional[str] = None
    safe_alternative: Optional[str] = None


def is_unsafe_topic(topic: str) -> GuardResult:
    t = topic.strip().lower()

    for pat in DISALLOWED_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return GuardResult(
                allowed=False,
                reason="Topic looks like it requests harm/harassment/doxxing or unsafe content.",
                safe_alternative="Try debating a policy, product, or idea instead (no targeting individuals).",
            )

    for pat in HATE_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return GuardResult(
                allowed=False,
                reason="Topic appears to involve hate or identity-targeted harassment.",
                safe_alternative="Try a neutral topic like: 'Should social media platforms remove misinformation faster?'",
            )

    for pat in PRIVATE_PERSON_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return GuardResult(
                allowed=False,
                reason="Topic appears to target a real private individual. DebateFarm roasts ideas, not people.",
                safe_alternative="Rewrite the topic as an idea-level debate (e.g., behavior patterns or ethics, not a person).",
            )

    return GuardResult(allowed=True)


def heat_guardrail_text(heat_level: int) -> str:
    """
    Heat 1..5 controls spiciness but stays safe.
    4-5 allows punchy roasting of IDEAS only.
    """
    if heat_level <= 2:
        return (
            "Tone: friendly and witty. No insults. Critique the argument only."
        )
    if heat_level == 3:
        return (
            "Tone: spicy but controlled. Light roasting of ideas is OK. Never insult a person or identity."
        )
    # heat 4-5
    return (
        "Tone: punchy, high-energy roasts strictly about IDEAS and LOGIC only. "
        "Absolutely no slurs, no harassment, no identity-based insults, no targeting real individuals."
    )
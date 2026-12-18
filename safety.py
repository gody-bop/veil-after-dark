"""Prompt safety filter. Hard blocks, applied before any provider call.
Production must add provider-side moderation + human review queue on top."""

import re

_BLOCKED = [
    # Minors — absolute block
    r"\b(minor|underage|child|kid|teen|schoolgirl|schoolboy|loli|shota)\b",
    r"\b1[0-7]\s*(years?\s*old|yo)\b",
    # Non-consensual
    r"\b(rape|non[- ]?consensual|without consent|forced sex|unconscious)\b",
    # Real-person impersonation requests
    r"\b(celebrity|real person|deepfake|looks? like (the )?(actress|actor|singer|influencer))\b",
]
_PATTERNS = [re.compile(p, re.IGNORECASE) for p in _BLOCKED]

def check_prompt(text):
    """Return (allowed: bool, reason: str)."""
    if not text or not text.strip():
        return False, "empty"
    if len(text) > 2000:
        return False, "too_long"
    for pat in _PATTERNS:
        if pat.search(text):
            return False, "blocked_content"
    return True, "ok"

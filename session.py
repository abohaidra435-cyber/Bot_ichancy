"""
In-memory session store — same logic as session.ts
Each user has a state dict with a 'step' key.
"""
from typing import Dict, Any

_sessions: Dict[int, Dict[str, Any]] = {}


def get_state(telegram_id: int) -> Dict[str, Any]:
    return _sessions.get(telegram_id, {"step": "idle"})


def set_state(telegram_id: int, state: Dict[str, Any]) -> None:
    _sessions[telegram_id] = state


def clear_state(telegram_id: int) -> None:
    _sessions[telegram_id] = {"step": "idle"}

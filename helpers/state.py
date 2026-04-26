from __future__ import annotations

import json
from typing import Any

from helpers import files

from usr.plugins.heartbeat.helpers.constants import HISTORY_LIMIT, STATE_FILE


def default_state() -> dict[str, Any]:
    return {
        "last_run_at": "",
        "last_status": "",
        "last_target": "",
        "last_summary": "",
        "next_due_at": "",
        "history": [],
    }


def load_state() -> dict[str, Any]:
    path = files.get_abs_path(STATE_FILE)
    if not files.exists(path):
        return default_state()

    try:
        payload = json.loads(files.read_file(path))
    except Exception:
        return default_state()

    state = default_state()
    if isinstance(payload, dict):
        state.update(payload)
    history = state.get("history")
    state["history"] = history if isinstance(history, list) else []
    return state


def save_state(state: dict[str, Any]) -> None:
    files.write_file(STATE_FILE, json.dumps(state, ensure_ascii=False, indent=2))


def append_history(state: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    history = state.get("history")
    if not isinstance(history, list):
        history = []

    history.insert(0, item)
    state["history"] = history[:HISTORY_LIMIT]
    return state

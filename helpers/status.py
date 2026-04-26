from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from usr.plugins.heartbeat.helpers.duration import compute_next_due


def _serialize_datetime(value: Any) -> str:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    if isinstance(value, str):
        return value
    return ""


def serialize_context(context: Any) -> dict[str, Any]:
    is_running = False
    if hasattr(context, "is_running"):
        is_running = bool(context.is_running())
    else:
        is_running = bool(getattr(context, "running", False))

    return {
        "id": getattr(context, "id", ""),
        "name": getattr(context, "name", "") or getattr(context, "id", ""),
        "last_message": _serialize_datetime(getattr(context, "last_message", "")),
        "running": is_running,
        "target": f"context:{getattr(context, 'id', '')}",
    }


def build_status_payload(
    *,
    cfg: dict[str, Any],
    state: dict[str, Any],
    contexts: list[Any],
) -> dict[str, Any]:
    serialized_contexts = [serialize_context(context) for context in contexts]
    serialized_contexts.sort(key=lambda item: item.get("last_message", ""), reverse=True)

    next_due_at = state.get("next_due_at", "")
    if not next_due_at:
        next_due_at = compute_next_due(state.get("last_run_at", ""), cfg.get("every"))

    state_payload = {
        "last_run_at": state.get("last_run_at", ""),
        "last_status": state.get("last_status", ""),
        "last_target": state.get("last_target", ""),
        "last_summary": state.get("last_summary", ""),
        "next_due_at": next_due_at,
        "history": state.get("history", []),
    }

    return {
        "success": True,
        "config": {
            "enabled": bool(cfg.get("enabled", False)),
            "every": cfg.get("every", ""),
            "target": cfg.get("target", "none"),
            "active_hours": cfg.get("active_hours", {}),
            "isolated_session": bool(cfg.get("isolated_session", False)),
        },
        "state": state_payload,
        "contexts": serialized_contexts,
    }

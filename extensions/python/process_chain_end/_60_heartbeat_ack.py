from __future__ import annotations

from typing import Any

from helpers.extension import Extension
from helpers.notification import NotificationManager, NotificationPriority, NotificationType
from helpers.persist_chat import save_tmp_chat
from agent import AgentContext, LoopData

from usr.plugins.heartbeat.helpers.constants import (
    CTX_HEARTBEAT_CFG,
    CTX_HEARTBEAT_ISOLATED,
    CTX_HEARTBEAT_MANUAL,
    CTX_HEARTBEAT_TARGET,
    CTX_IS_HEARTBEAT,
)
from usr.plugins.heartbeat.helpers.runner import _record_state_event, classify_heartbeat_response, resolve_target_context


class HeartbeatResultHandler(Extension):

    async def execute(self, loop_data: LoopData = LoopData(), **kwargs: Any) -> None:
        if not self.agent or self.agent.number != 0:
            return

        context = self.agent.context
        if not context.data.get(CTX_IS_HEARTBEAT):
            return

        cfg, target_value, isolated = _consume_heartbeat_context_data(context)

        response_item = _extract_last_response_item(context)
        response_text = response_item.content if response_item else ""
        ack_max_chars = int(cfg.get("ack_max_chars", 300) or 300)
        result = classify_heartbeat_response(
            response_text,
            ack_max_chars=ack_max_chars,
            target=target_value,
        )

        if result["status"] == "suppressed":
            _record_state_event(
                status="suppressed",
                cfg=cfg,
                target_value=target_value,
                summary="",
            )
            if isolated:
                AgentContext.remove(context.id)
            return

        summary = result["summary"] or "Heartbeat alert"
        deliver_text = result["deliver_text"] or summary

        _record_state_event(
            status="alert",
            cfg=cfg,
            target_value=target_value,
            summary=summary,
        )
        _send_notification(summary, deliver_text)
        _route_alert(target_value, deliver_text, source_context=context)

        if isolated:
            AgentContext.remove(context.id)


def _extract_last_response_item(context: AgentContext):
    with context.log._lock:
        logs = list(context.log.logs)
    for item in reversed(logs):
        if item.type == "response":
            return item
    return None


def _consume_heartbeat_context_data(
    context: AgentContext,
) -> tuple[dict[str, Any], str, bool]:
    cfg = context.data.pop(CTX_HEARTBEAT_CFG, {}) or {}
    target_value = context.data.pop(CTX_HEARTBEAT_TARGET, cfg.get("target", "none"))
    isolated = bool(
        context.data.pop(CTX_HEARTBEAT_ISOLATED, cfg.get("isolated_session", True))
    )
    context.data.pop(CTX_HEARTBEAT_MANUAL, None)
    context.data.pop(CTX_IS_HEARTBEAT, None)
    return cfg, target_value, isolated


def _send_notification(summary: str, detail: str) -> None:
    NotificationManager.send_notification(
        NotificationType.WARNING,
        NotificationPriority.HIGH,
        summary,
        title="Heartbeat Alert",
        detail=detail,
        display_time=8,
        group="heartbeat",
    )


def _route_alert(target_value: str, text: str, *, source_context: AgentContext) -> None:
    if (target_value or "none") == "none":
        return

    target_context = resolve_target_context(target_value)
    if not target_context or target_context.id == source_context.id:
        return

    target_context.log.log(
        type="response",
        heading="Heartbeat Alert",
        content=text,
    )
    save_tmp_chat(target_context)

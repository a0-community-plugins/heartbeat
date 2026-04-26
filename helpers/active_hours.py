from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def _parse_hhmm(value: str) -> int:
    text = (value or "").strip()
    if text == "24:00":
        return 24 * 60

    parts = text.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid time value: {value}")

    hour = int(parts[0])
    minute = int(parts[1])
    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        raise ValueError(f"Invalid time value: {value}")
    return hour * 60 + minute


def _resolve_timezone(cfg: dict) -> str:
    timezone_name = ((cfg.get("active_hours") or {}).get("timezone") or "").strip()
    if timezone_name:
        return timezone_name

    try:
        from helpers.localization import Localization

        return Localization.get().get_timezone() or "UTC"
    except Exception:
        return "UTC"


def in_active_hours(cfg: dict, *, now_utc: datetime | None = None) -> bool:
    section = cfg.get("active_hours") or {}
    if not section.get("enabled"):
        return True

    start_minutes = _parse_hhmm(section.get("start", "00:00"))
    end_minutes = _parse_hhmm(section.get("end", "24:00"))
    if start_minutes == end_minutes:
        return False

    current_utc = now_utc or datetime.now(timezone.utc)
    if current_utc.tzinfo is None:
        current_utc = current_utc.replace(tzinfo=timezone.utc)
    else:
        current_utc = current_utc.astimezone(timezone.utc)

    timezone_name = _resolve_timezone(cfg)
    try:
        local_now = current_utc.astimezone(ZoneInfo(timezone_name))
    except ZoneInfoNotFoundError:
        local_now = current_utc.astimezone(ZoneInfo("UTC"))

    current_minutes = local_now.hour * 60 + local_now.minute

    if end_minutes == 24 * 60:
        if start_minutes < end_minutes:
            return start_minutes <= current_minutes < end_minutes
        return current_minutes >= start_minutes or current_minutes < 0

    if start_minutes < end_minutes:
        return start_minutes <= current_minutes < end_minutes

    return current_minutes >= start_minutes or current_minutes < end_minutes

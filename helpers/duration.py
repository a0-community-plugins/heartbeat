from __future__ import annotations

from datetime import datetime, timedelta, timezone
import re


_DURATION_RE = re.compile(r"(\d+)\s*([smhd])", re.IGNORECASE)
_UNIT_SECONDS = {
    "s": 1,
    "m": 60,
    "h": 3600,
    "d": 86400,
}


def parse_duration(value: str | None) -> timedelta | None:
    text = (value or "").strip().lower()
    if not text:
        raise ValueError("Duration is required")

    matches = list(_DURATION_RE.finditer(text))
    if not matches:
        raise ValueError(f"Invalid duration: {value}")

    consumed = "".join(match.group(0).replace(" ", "") for match in matches)
    if consumed != re.sub(r"\s+", "", text):
        raise ValueError(f"Invalid duration: {value}")

    total_seconds = 0
    for match in matches:
        amount = int(match.group(1))
        unit = match.group(2).lower()
        total_seconds += amount * _UNIT_SECONDS[unit]

    if total_seconds <= 0:
        return None

    return timedelta(seconds=total_seconds)


def compute_next_due(last_run_at: str | None, every: str | None) -> str:
    interval = parse_duration(every)
    if interval is None:
        return ""

    if not last_run_at:
        return datetime.now(timezone.utc).isoformat()

    last_run = datetime.fromisoformat(last_run_at)
    if last_run.tzinfo is None:
        last_run = last_run.replace(tzinfo=timezone.utc)
    return (last_run.astimezone(timezone.utc) + interval).isoformat()


def is_due(last_run_at: str | None, every: str | None, *, now_utc: datetime | None = None) -> bool:
    interval = parse_duration(every)
    if interval is None:
        return False

    if not last_run_at:
        return True

    current = now_utc or datetime.now(timezone.utc)
    last_run = datetime.fromisoformat(last_run_at)
    if last_run.tzinfo is None:
        last_run = last_run.replace(tzinfo=timezone.utc)
    else:
        last_run = last_run.astimezone(timezone.utc)
    return current >= (last_run + interval)

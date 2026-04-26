from typing import Any

from helpers.extension import Extension
from helpers import plugins

from usr.plugins.heartbeat.helpers.constants import PLUGIN_NAME
from usr.plugins.heartbeat.helpers.active_hours import in_active_hours
from usr.plugins.heartbeat.helpers.duration import is_due, parse_duration
from usr.plugins.heartbeat.helpers.runner import fire_heartbeat
from usr.plugins.heartbeat.helpers.state import load_state


class HeartbeatScheduler(Extension):

    async def execute(self, **kwargs: Any) -> None:
        cfg = plugins.get_plugin_config(PLUGIN_NAME) or {}
        if not cfg.get("enabled", False):
            return

        try:
            interval = parse_duration(cfg.get("every", ""))
        except ValueError:
            return

        if interval is None:
            return

        state = load_state()
        if not is_due(state.get("last_run_at"), cfg.get("every")):
            return

        if not in_active_hours(cfg):
            return

        await fire_heartbeat(cfg, manual=False, force=False, text=None)

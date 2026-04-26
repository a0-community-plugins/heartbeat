from helpers.api import ApiHandler, Request, Response
from helpers import plugins

from usr.plugins.heartbeat.helpers.constants import PLUGIN_NAME
from usr.plugins.heartbeat.helpers.runner import fire_heartbeat


class Wake(ApiHandler):

    async def process(self, input: dict, request: Request) -> dict | Response:
        cfg = plugins.get_plugin_config(PLUGIN_NAME) or {}
        force = bool(input.get("force", False))
        text = (input.get("text") or "").strip() or None
        return await fire_heartbeat(cfg, manual=True, force=force, text=text)

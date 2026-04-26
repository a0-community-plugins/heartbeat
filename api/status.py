from helpers.api import ApiHandler, Request, Response
from helpers import plugins

from usr.plugins.heartbeat.helpers.constants import PLUGIN_NAME
from usr.plugins.heartbeat.helpers.runner import list_live_contexts
from usr.plugins.heartbeat.helpers.state import load_state
from usr.plugins.heartbeat.helpers.status import build_status_payload


class Status(ApiHandler):

    async def process(self, input: dict, request: Request) -> dict | Response:
        cfg = plugins.get_plugin_config(PLUGIN_NAME) or {}
        state = load_state()
        contexts = list_live_contexts()
        return build_status_payload(cfg=cfg, state=state, contexts=contexts)

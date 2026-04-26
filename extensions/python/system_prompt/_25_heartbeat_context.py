from typing import Any

from helpers.extension import Extension
from agent import LoopData

from usr.plugins.heartbeat.helpers.constants import CTX_HEARTBEAT_CFG, CTX_IS_HEARTBEAT


class HeartbeatContextPrompt(Extension):

    async def execute(
        self,
        system_prompt: list[str] = [],
        loop_data: LoopData = LoopData(),
        **kwargs: Any,
    ) -> None:
        if not self.agent:
            return

        context = self.agent.context
        if not context.data.get(CTX_IS_HEARTBEAT):
            return

        cfg = context.data.get(CTX_HEARTBEAT_CFG, {}) or {}
        system_prompt.append(self.agent.read_prompt("fw.heartbeat.system.md"))
        if cfg.get("light_context"):
            system_prompt.append(
                "Prefer the heartbeat prompt and HEARTBEAT.md over unrelated workspace context for this run."
            )

## Heartbeat

This is a scheduled heartbeat run.

- Treat the current user message as the heartbeat instruction for this run.
- If nothing needs attention, reply with `HEARTBEAT_OK` at the start or end of your response.
- If something needs attention, reply with the alert content only and do not include `HEARTBEAT_OK`.
- Do not revive stale tasks from prior conversations unless the current heartbeat prompt or `HEARTBEAT.md` tells you to.

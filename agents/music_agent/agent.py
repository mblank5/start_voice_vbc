"""Music Agent. Playback control + content search + preference-driven suggestions."""

from __future__ import annotations

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, ResponseStatus
from packages.contracts.common import AgentId, now_ms
from packages.core import BaseAgent


class MusicAgent(BaseAgent):
    AGENT_ID = AgentId("music")

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.REFUSED,
            result={"summary": ""},
            error_message="not_implemented",
            completed_at=now_ms(),
        )

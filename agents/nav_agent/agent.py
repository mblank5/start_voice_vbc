"""Nav Agent. Handles simple and complex routing, multi-turn navigation dialogs.

Phase 0: skeleton only; implements the minimal `BaseAgent` contract.
"""

from __future__ import annotations

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, ResponseStatus
from packages.contracts.common import AgentId, now_ms
from packages.core import BaseAgent


class NavAgent(BaseAgent):
    AGENT_ID = AgentId("nav")

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        # TODO (spec: docs/specs/nav-agent/): route planning, multi-turn disambiguation
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.REFUSED,
            result={"summary": ""},
            error_message="not_implemented",
            completed_at=now_ms(),
        )

"""SystemAgent — plan, dispatch, compose. Stub for Phase 0.

The System Agent's `handle_request` is not the primary entry point — the harness invokes
`plan_and_compose` directly during turn handling. We still implement `handle_request` so
the type contract holds (it delegates to `plan_and_compose`).
"""

from __future__ import annotations

from dataclasses import dataclass

from packages.contracts.agent_protocol import (
    AgentRequest,
    AgentResponse,
    ResponseStatus,
)
from packages.contracts.common import AgentId, now_ms
from packages.core import AgentContext, BaseAgent

from harness import ParallelDispatcher, ReActExecutor


@dataclass(slots=True)
class SystemAgentConfig:
    max_react_cycles: int = 3
    per_action_budget_ms: int = 600


class SystemAgent(BaseAgent):
    AGENT_ID = AgentId("system")

    def __init__(self, ctx: AgentContext, config: SystemAgentConfig | None = None) -> None:
        super().__init__(ctx)
        self._config = config or SystemAgentConfig()
        self._executor = ReActExecutor(
            ParallelDispatcher(ctx.transport),
            max_cycles=self._config.max_react_cycles,
        )

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        # Not the normal entry point. See plan_and_compose.
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.REFUSED,
            error_message="SystemAgent is invoked via plan_and_compose, not call_agent",
            completed_at=now_ms(),
        )

    async def plan_and_compose(self, request: AgentRequest) -> AgentResponse:
        """Primary entry point invoked by the harness.

        TODO (Phase 1):
        - Build planner with prompt `system_agent.planner` + LLM client
        - Run executor
        - Compose final reply with persona + observations
        - Emit streaming TTS text chunks
        """
        raise NotImplementedError("Phase 1: wire planner + composer")

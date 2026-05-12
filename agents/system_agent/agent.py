"""SystemAgent — plan, dispatch, compose.

The System Agent's `handle_request` is not the primary entry point — the harness invokes
`plan_and_compose` directly during turn handling. We still implement `handle_request` so
the type contract holds (it delegates to `plan_and_compose`).
"""

from __future__ import annotations

from dataclasses import dataclass

import structlog

from packages.contracts.agent_protocol import (
    AgentRequest,
    AgentResponse,
    ResponseStatus,
)
from packages.contracts.common import AgentId, SpanId, TraceId, new_id, now_ms
from packages.core import AgentContext, BaseAgent
from packages.core.budget import Budget
from packages.core.llm_client import LLMClient
from packages.prompts import PromptRegistry, load_default_registry

from agents.system_agent.composer import Composer
from agents.system_agent.planner import Planner
from harness import ParallelDispatcher, ReActExecutor

_log = structlog.get_logger(__name__)


@dataclass(slots=True)
class SystemAgentConfig:
    max_react_cycles: int = 3
    per_action_budget_ms: int = 600


class SystemAgent(BaseAgent):
    AGENT_ID = AgentId("system")

    def __init__(
        self,
        ctx: AgentContext,
        llm: LLMClient,
        config: SystemAgentConfig | None = None,
        prompt_registry: PromptRegistry | None = None,
    ) -> None:
        super().__init__(ctx)
        self._llm = llm
        self._config = config or SystemAgentConfig()
        self._executor = ReActExecutor(
            ParallelDispatcher(ctx.transport),
            max_cycles=self._config.max_react_cycles,
        )
        self._composer = Composer(llm)
        # Registry 加载失败不阻塞启动 —— Planner 有 fallback。
        if prompt_registry is None:
            try:
                prompt_registry = load_default_registry()
            except Exception as e:  # noqa: BLE001
                _log.warning("prompt_registry_init_failed", error=repr(e))
                prompt_registry = None
        self._prompt_registry = prompt_registry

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

        1. Build planner with the user utterance and context.
        2. Run the ReAct executor.
        3. Compose final reply from observations.
        """
        # Build vehicle state summary for planner context.
        vehicle = await self.ctx.state.get_vehicle()
        vehicle_summary = (
            f"档位={vehicle.gear.value}, "
            f"位置=({vehicle.location.lat:.4f},{vehicle.location.lng:.4f}), "
            f"速度={vehicle.location.speed_kmh}km/h, "
            f"电量={vehicle.battery_pct}%"
        )

        planner = Planner(
            self._llm,
            user_utterance=request.utterance,
            vehicle_summary=vehicle_summary,
            registry=self._prompt_registry,
        )

        budget = Budget.from_ms(request.budget.wall_ms)

        result = await self._executor.run(
            planner,
            trace_id=request.trace_id,
            session_id=request.session_id,
            turn_id=request.turn_id,
            parent_span_id=SpanId(new_id("span")),
            budget=budget,
            per_action_budget_ms=self._config.per_action_budget_ms,
            context_ref=request.context_ref,
            state_version=vehicle.version,
        )

        # Compose final reply.
        reply = await self._composer.compose(result.responses, request.utterance)

        _log.info(
            "plan_and_compose_done",
            cycles=result.total_cycles,
            terminated=result.terminated.value,
            reply_preview=reply[:60],
        )

        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": reply, "reply": reply},
            completed_at=now_ms(),
        )

"""ReAct executor for the System Agent.

Implements the Parallel-ReAct loop described in ADR-0006:

    repeat up to MAX_CYCLES or until terminate:
        thought, actions = await planner(state)                # LLM call
        if not actions:                                        # planner wants to stop
            break
        observations = await dispatcher.dispatch(actions)      # fan-out
        state.record(thought, actions, observations)
        if wall_clock_exceeded:
            early_stop("budget")
            break

Design choices:
- Planner is injected as a callable (`PlannerFn`). The System Agent composes it from
  prompt + LLM. This keeps the executor testable with trivial fake planners.
- `ReActState` is the running trace of Thought/Action/Observation cycles — fed back into
  the planner and stored in the root span's ReActStep list.
- Budget-checking happens *between* cycles, not inside tool calls (the Transport enforces
  per-call budgets). This keeps the loop branch-free on the fast path.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

import structlog

from harness.dispatcher import ParallelDispatcher
from packages.contracts.agent_protocol import AgentRequest, AgentResponse
from packages.contracts.agent_protocol import Budget as MsgBudget
from packages.contracts.common import RequestId, SessionId, SpanId, TraceId, TurnId, new_id, now_ms
from packages.contracts.telemetry_schema import ReActStep
from packages.core.budget import Budget

_log = structlog.get_logger(__name__)


class ReActTermination(StrEnum):
    """Why the loop stopped."""

    PLAN_EMPTY = "plan_empty"  # planner returned no actions
    MAX_CYCLES = "max_cycles"  # hit cycle cap
    BUDGET = "budget"  # wall-clock budget exhausted
    PLANNER_STOP = "planner_stop"  # planner explicitly signaled stop


@dataclass(slots=True)
class PlannerAction:
    """One action in a plan: dispatch an utterance+slots to a Domain Agent."""

    agent_id: str
    utterance: str
    slots: dict[str, Any] = field(default_factory=dict)
    intent_hint: str | None = None


@dataclass(slots=True)
class PlannerOutput:
    """What the planner returns each cycle."""

    thought: str
    actions: list[PlannerAction]
    stop: bool = False
    """If True and actions is empty, loop ends with PLANNER_STOP."""


# Planner is a coroutine: given (cycle_index, history) returns PlannerOutput.
PlannerFn = Callable[[int, "list[ReActStep]"], Awaitable[PlannerOutput]]


@dataclass(slots=True)
class ReActResult:
    steps: list[ReActStep]
    terminated: ReActTermination
    total_cycles: int
    responses: list[AgentResponse]
    """Flat list of all AgentResponses collected across cycles, in dispatch order."""


class ReActExecutor:
    """Runs the bounded ReAct loop. One instance per turn (cheap to construct)."""

    __slots__ = ("_dispatcher", "_max_cycles")

    def __init__(self, dispatcher: ParallelDispatcher, *, max_cycles: int = 3) -> None:
        if max_cycles < 1:
            msg = "max_cycles must be >= 1"
            raise ValueError(msg)
        self._dispatcher = dispatcher
        self._max_cycles = max_cycles

    async def run(
        self,
        planner: PlannerFn,
        *,
        trace_id: TraceId,
        session_id: SessionId,
        turn_id: TurnId,
        parent_span_id: SpanId,
        budget: Budget,
        per_action_budget_ms: int,
        context_ref: str,
        state_version: int,
    ) -> ReActResult:
        steps: list[ReActStep] = []
        responses: list[AgentResponse] = []

        for cycle_index in range(self._max_cycles):
            if budget.expired():
                steps.append(
                    ReActStep(
                        cycle_index=cycle_index,
                        thought="",
                        actions=[],
                        observations=[],
                        early_stop=True,
                        reason=ReActTermination.BUDGET.value,
                    )
                )
                return ReActResult(
                    steps=steps,
                    terminated=ReActTermination.BUDGET,
                    total_cycles=cycle_index,
                    responses=responses,
                )

            plan = await planner(cycle_index, steps)

            # Empty plan or explicit stop → terminate.
            if plan.stop or not plan.actions:
                steps.append(
                    ReActStep(
                        cycle_index=cycle_index,
                        thought=plan.thought,
                        actions=[],
                        observations=[],
                        early_stop=False,
                        reason=None,
                    )
                )
                terminated = (
                    ReActTermination.PLANNER_STOP if plan.stop else ReActTermination.PLAN_EMPTY
                )
                return ReActResult(
                    steps=steps,
                    terminated=terminated,
                    total_cycles=cycle_index + 1,
                    responses=responses,
                )

            # Build AgentRequests. Per-action budget is capped against remaining group budget.
            remaining = budget.remaining_ms()
            action_budget_ms = min(per_action_budget_ms, max(1, remaining))
            requests = [
                _build_request(
                    a,
                    trace_id=trace_id,
                    session_id=session_id,
                    turn_id=turn_id,
                    parent_span_id=parent_span_id,
                    context_ref=context_ref,
                    state_version=state_version,
                    wall_ms=action_budget_ms,
                )
                for a in plan.actions
            ]
            observations_raw = await self._dispatcher.dispatch(requests, budget=budget)
            responses.extend(observations_raw)

            steps.append(
                ReActStep(
                    cycle_index=cycle_index,
                    thought=plan.thought,
                    actions=[
                        {"agent": a.agent_id, "utterance": a.utterance, "slots": a.slots}
                        for a in plan.actions
                    ],
                    observations=[
                        {
                            "agent": r.request_id,
                            "status": r.status.value,
                            "summary": r.result.get("summary", ""),
                        }
                        for r in observations_raw
                    ],
                    early_stop=False,
                    reason=None,
                )
            )

        return ReActResult(
            steps=steps,
            terminated=ReActTermination.MAX_CYCLES,
            total_cycles=self._max_cycles,
            responses=responses,
        )


def _build_request(
    action: PlannerAction,
    *,
    trace_id: TraceId,
    session_id: SessionId,
    turn_id: TurnId,
    parent_span_id: SpanId,
    context_ref: str,
    state_version: int,
    wall_ms: int,
) -> AgentRequest:
    return AgentRequest(
        request_id=RequestId(new_id("req")),
        trace_id=trace_id,
        parent_span_id=parent_span_id,
        session_id=session_id,
        turn_id=turn_id,
        target_agent=action.agent_id,  # type: ignore[arg-type]
        utterance=action.utterance,
        intent_hint=action.intent_hint,
        slots=action.slots,
        context_ref=context_ref,
        state_version=state_version,
        budget=MsgBudget(wall_ms=wall_ms),
        created_at=now_ms(),
    )

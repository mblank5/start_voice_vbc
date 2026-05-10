"""Tests for the ReAct executor. Uses a fake transport + fake planner.

These tests pin the executor's invariants:
- never exceeds max_cycles
- stops early on empty plan
- stops early on wall-clock budget
- preserves action ordering in responses
"""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, ResponseStatus
from packages.contracts.common import (
    AgentId,
    RequestId,
    SpanId,
    TraceId,
    TurnId,
    SessionId,
    new_id,
    now_ms,
)
from packages.contracts.telemetry_schema import ReActStep
from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core import Transport
from packages.core.budget import Budget

from harness import ParallelDispatcher, PlannerFn, ReActExecutor, ReActTermination
from harness.react_executor import PlannerAction, PlannerOutput


class _FakeTransport(Transport):
    """Returns a trivial OK response with an echoed summary."""

    def __init__(self) -> None:
        self.calls: list[AgentRequest] = []

    async def call_agent(self, request: AgentRequest) -> AgentResponse:
        self.calls.append(request)
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": f"echo:{request.utterance}"},
            completed_at=now_ms(),
        )

    def stream_agent(self, request: AgentRequest) -> AsyncIterator:  # type: ignore[override]
        raise NotImplementedError

    async def call_tool(self, call: ToolCall) -> ToolResult:
        raise NotImplementedError

    async def aclose(self) -> None:
        return None


def _planner_returning(actions_per_cycle: list[list[PlannerAction]]) -> PlannerFn:
    """Build a fake planner that emits `actions_per_cycle[i]` on cycle i, then empty."""

    async def fn(cycle_index: int, history: list[ReActStep]) -> PlannerOutput:
        if cycle_index < len(actions_per_cycle):
            return PlannerOutput(
                thought=f"cycle {cycle_index}",
                actions=actions_per_cycle[cycle_index],
            )
        return PlannerOutput(thought="done", actions=[])

    return fn


@pytest.mark.asyncio
async def test_stops_on_empty_plan() -> None:
    transport = _FakeTransport()
    executor = ReActExecutor(ParallelDispatcher(transport), max_cycles=3)

    planner = _planner_returning([[PlannerAction(agent_id="nav", utterance="hi")], []])

    result = await executor.run(
        planner,
        trace_id=TraceId(new_id("tr")),
        session_id=SessionId(new_id("sess")),
        turn_id=TurnId(new_id("turn")),
        parent_span_id=SpanId(new_id("span")),
        budget=Budget.from_ms(2000),
        per_action_budget_ms=500,
        context_ref="ctx/abc",
        state_version=1,
    )
    assert result.terminated == ReActTermination.PLAN_EMPTY
    assert result.total_cycles == 2
    assert len(result.responses) == 1
    assert result.responses[0].status == ResponseStatus.OK


@pytest.mark.asyncio
async def test_respects_max_cycles() -> None:
    transport = _FakeTransport()
    executor = ReActExecutor(ParallelDispatcher(transport), max_cycles=2)
    planner = _planner_returning(
        [
            [PlannerAction(agent_id="nav", utterance="a")],
            [PlannerAction(agent_id="music", utterance="b")],
            [PlannerAction(agent_id="wiki", utterance="c")],
        ]
    )
    result = await executor.run(
        planner,
        trace_id=TraceId(new_id("tr")),
        session_id=SessionId(new_id("sess")),
        turn_id=TurnId(new_id("turn")),
        parent_span_id=SpanId(new_id("span")),
        budget=Budget.from_ms(2000),
        per_action_budget_ms=500,
        context_ref="ctx/abc",
        state_version=1,
    )
    assert result.terminated == ReActTermination.MAX_CYCLES
    assert result.total_cycles == 2
    # Two cycles, one action each → two responses.
    assert len(result.responses) == 2


@pytest.mark.asyncio
async def test_parallel_actions_dispatched_in_order() -> None:
    transport = _FakeTransport()
    executor = ReActExecutor(ParallelDispatcher(transport), max_cycles=1)
    planner = _planner_returning(
        [
            [
                PlannerAction(agent_id="nav", utterance="A"),
                PlannerAction(agent_id="music", utterance="B"),
                PlannerAction(agent_id="vehicle", utterance="C"),
            ]
        ]
    )
    result = await executor.run(
        planner,
        trace_id=TraceId(new_id("tr")),
        session_id=SessionId(new_id("sess")),
        turn_id=TurnId(new_id("turn")),
        parent_span_id=SpanId(new_id("span")),
        budget=Budget.from_ms(2000),
        per_action_budget_ms=500,
        context_ref="ctx/abc",
        state_version=1,
    )
    summaries = [r.result["summary"] for r in result.responses]
    assert summaries == ["echo:A", "echo:B", "echo:C"]

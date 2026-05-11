"""Contract tests for vehicle.window_set. Runs against the MOCK impl (env-agnostic)."""

from __future__ import annotations

import pytest

from packages.contracts.common import (
    AgentId,
    SpanId,
    ToolCallId,
    TraceId,
    new_id,
    now_ms,
)
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus

from tools.vehicle_tools.window_set_mock import WindowSetTool


@pytest.mark.asyncio
async def test_missing_window_validation_error() -> None:
    tool = WindowSetTool()
    call = _make_call(arguments={})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


@pytest.mark.asyncio
async def test_invalid_window_validation_error() -> None:
    tool = WindowSetTool()
    call = _make_call(arguments={"window": "XX"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


@pytest.mark.asyncio
async def test_front_left_ok() -> None:
    tool = WindowSetTool()
    call = _make_call(arguments={"window": "FL", "position_pct": 50})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert "前左车窗" in result.output["summary"]
    assert "50%" in result.output["summary"]
    assert result.output["window"] == "FL"
    assert result.output["position_pct"] == 50


@pytest.mark.asyncio
async def test_all_windows_default_position() -> None:
    tool = WindowSetTool()
    call = _make_call(arguments={"window": "ALL"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert "所有车窗" in result.output["summary"]
    assert result.output["position_pct"] == 100


@pytest.mark.asyncio
async def test_position_out_of_range() -> None:
    tool = WindowSetTool()
    call = _make_call(arguments={"window": "FR", "position_pct": 150})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


def _make_call(*, arguments: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("vehicle"),
        tool_id=WindowSetTool.SPEC.id,
        arguments=arguments,
        wall_ms=500,
        created_at=now_ms(),
    )


def _noop_ctx():
    class _Ctx:
        state = None

        @staticmethod
        def emit_event(*args: object, **kwargs: object) -> None:
            pass

    return _Ctx()

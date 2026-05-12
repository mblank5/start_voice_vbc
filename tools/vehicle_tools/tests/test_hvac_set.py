"""Contract tests for vehicle.hvac_set. Runs against the MOCK impl."""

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

from tools.vehicle_tools.hvac_set_mock import HvacSetTool


@pytest.mark.asyncio
async def test_missing_on_validation_error() -> None:
    tool = HvacSetTool()
    call = _make_call(arguments={})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


@pytest.mark.asyncio
async def test_turn_on_with_default_temp() -> None:
    tool = HvacSetTool()
    call = _make_call(arguments={"on": True})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert "空调已开启" in result.output["summary"]
    assert "22度" in result.output["summary"]


@pytest.mark.asyncio
async def test_turn_off() -> None:
    tool = HvacSetTool()
    call = _make_call(arguments={"on": False})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert "空调已关闭" in result.output["summary"]


@pytest.mark.asyncio
async def test_custom_temperature() -> None:
    tool = HvacSetTool()
    call = _make_call(arguments={"on": True, "temperature_c": 20, "ac_on": True})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert "20度" in result.output["summary"]


@pytest.mark.asyncio
async def test_temperature_out_of_range() -> None:
    tool = HvacSetTool()
    call = _make_call(arguments={"on": True, "temperature_c": 40})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


def _make_call(*, arguments: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("vehicle"),
        tool_id=HvacSetTool.SPEC.id,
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

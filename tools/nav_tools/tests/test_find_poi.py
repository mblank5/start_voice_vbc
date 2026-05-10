"""Contract tests for find_poi. Tests run against the MOCK impl (env-agnostic).

Real-impl tests will live under `tools/nav_tools/tests/integration/` and require live
credentials to the nav provider. They are gated in CI by the `integration` mark.
"""

from __future__ import annotations

import pytest

from packages.contracts.common import (
    SpanId,
    ToolCallId,
    TraceId,
    new_id,
    now_ms,
)
from packages.contracts.common import AgentId
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus

from tools.nav_tools.find_poi_mock import FindPoiTool


@pytest.mark.asyncio
async def test_query_required() -> None:
    tool = FindPoiTool()
    call = _make_call(arguments={"query": ""})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


@pytest.mark.asyncio
async def test_query_returns_match() -> None:
    tool = FindPoiTool()
    call = _make_call(arguments={"query": "天安"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert any("天安门" == r["name"] for r in result.output["results"])


@pytest.mark.asyncio
async def test_unknown_query_returns_empty_not_error() -> None:
    tool = FindPoiTool()
    call = _make_call(arguments={"query": "不存在的地方"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert result.output["results"] == []


def _make_call(*, arguments: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("nav"),
        tool_id=FindPoiTool.SPEC.id,
        arguments=arguments,
        wall_ms=500,
        created_at=now_ms(),
    )


def _noop_ctx():
    # Minimal ToolContext stand-in: mock impl doesn't touch state or emit_event.
    class _Ctx:
        state = None

        @staticmethod
        def emit_event(*args: object, **kwargs: object) -> None:
            pass

    return _Ctx()

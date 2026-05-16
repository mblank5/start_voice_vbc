"""Contract test: manual_search mock."""

from __future__ import annotations

import pytest

from packages.contracts.common import AgentId, SpanId, ToolCallId, TraceId, new_id, now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus

from tools.manual_tools.manual_search_mock import ManualSearchTool


def _make_call(args: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("manual_qa"),
        tool_id=ManualSearchTool.SPEC.id,
        arguments=args,
        wall_ms=500,
        created_at=now_ms(),
    )


def _noop_ctx():
    class _C:
        state = None
        emit_event = staticmethod(lambda **kw: None)
    return _C()


@pytest.mark.asyncio
async def test_tire_pressure_hit():
    r = await ManualSearchTool().execute(_make_call({"query": "胎压"}), ctx=_noop_ctx())
    assert r.status == ToolResultStatus.OK
    results = r.output["results"]
    assert results
    assert "2.4" in results[0]["answer"]


@pytest.mark.asyncio
async def test_no_match_empty():
    r = await ManualSearchTool().execute(_make_call({"query": "完全无关"}), ctx=_noop_ctx())
    assert r.status == ToolResultStatus.OK
    assert r.output["results"] == []


@pytest.mark.asyncio
async def test_query_required():
    r = await ManualSearchTool().execute(_make_call({"query": ""}), ctx=_noop_ctx())
    assert r.status == ToolResultStatus.VALIDATION_ERROR

"""Contract test: ltm_query / ltm_upsert mock."""

from __future__ import annotations

import pytest

from packages.contracts.common import AgentId, SpanId, ToolCallId, TraceId, new_id, now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus

from tools.memory_tools import _store
from tools.memory_tools.ltm_query_mock import LtmQueryTool
from tools.memory_tools.ltm_upsert_mock import LtmUpsertTool


def _make_call(tool_id, args: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("memory"),
        tool_id=tool_id,
        arguments=args,
        wall_ms=200,
        created_at=now_ms(),
    )


def _noop_ctx():
    class _C:
        state = None
        emit_event = staticmethod(lambda **kw: None)
    return _C()


@pytest.mark.asyncio
async def test_upsert_then_query():
    _store.clear()
    upsert = LtmUpsertTool()
    query = LtmQueryTool()

    r1 = await upsert.execute(
        _make_call(LtmUpsertTool.SPEC.id, {"key": "home", "value": "我家在朝阳区"}),
        ctx=_noop_ctx(),
    )
    assert r1.status == ToolResultStatus.OK
    assert r1.output["saved"] is True

    r2 = await query.execute(
        _make_call(LtmQueryTool.SPEC.id, {"query": "我家"}),
        ctx=_noop_ctx(),
    )
    assert r2.status == ToolResultStatus.OK
    results = r2.output["results"]
    assert results
    assert results[0]["value"] == "我家在朝阳区"


@pytest.mark.asyncio
async def test_query_empty():
    _store.clear()
    r = await LtmQueryTool().execute(
        _make_call(LtmQueryTool.SPEC.id, {"query": "anything"}),
        ctx=_noop_ctx(),
    )
    assert r.status == ToolResultStatus.OK
    assert r.output["results"] == []


@pytest.mark.asyncio
async def test_upsert_value_required():
    r = await LtmUpsertTool().execute(
        _make_call(LtmUpsertTool.SPEC.id, {}),
        ctx=_noop_ctx(),
    )
    assert r.status == ToolResultStatus.VALIDATION_ERROR

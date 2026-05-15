"""Contract test for wiki.web_search mock."""

from __future__ import annotations

import pytest

from packages.contracts.common import AgentId, SpanId, ToolCallId, TraceId, new_id, now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus

from tools.wiki_tools.web_search_mock import WebSearchTool


def _make_call(args: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("wiki"),
        tool_id=WebSearchTool.SPEC.id,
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
async def test_query_required():
    tool = WebSearchTool()
    r = await tool.execute(_make_call({"query": ""}), ctx=_noop_ctx())
    assert r.status == ToolResultStatus.VALIDATION_ERROR


@pytest.mark.asyncio
async def test_weather_hit():
    tool = WebSearchTool()
    r = await tool.execute(_make_call({"query": "今天天气怎么样"}), ctx=_noop_ctx())
    assert r.status == ToolResultStatus.OK
    results = r.output["results"]
    assert results
    assert "北京" in results[0]["snippet"]


@pytest.mark.asyncio
async def test_no_match_returns_empty_not_error():
    tool = WebSearchTool()
    r = await tool.execute(_make_call({"query": "完全没意义的杂音"}), ctx=_noop_ctx())
    assert r.status == ToolResultStatus.OK
    assert r.output["results"] == []

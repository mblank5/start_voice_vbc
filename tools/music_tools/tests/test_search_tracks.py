"""Contract tests for music.search_tracks. Runs against the MOCK impl."""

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

from tools.music_tools.search_tracks_mock import SearchTracksTool


@pytest.mark.asyncio
async def test_empty_query_validation_error() -> None:
    tool = SearchTracksTool()
    call = _make_call(arguments={"query": ""})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


@pytest.mark.asyncio
async def test_light_music_returns_canon() -> None:
    tool = SearchTracksTool()
    call = _make_call(arguments={"query": "轻音乐"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    names = [t["name"] for t in result.output["results"]]
    assert "卡农" in names


@pytest.mark.asyncio
async def test_rock_returns_beyond() -> None:
    tool = SearchTracksTool()
    call = _make_call(arguments={"query": "摇滚"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    names = [t["name"] for t in result.output["results"]]
    assert "光辉岁月" in names or "海阔天空" in names


@pytest.mark.asyncio
async def test_unknown_query_returns_default_not_error() -> None:
    tool = SearchTracksTool()
    call = _make_call(arguments={"query": "foo_unknown_xxxx"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert len(result.output["results"]) > 0


def _make_call(*, arguments: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("music"),
        tool_id=SearchTracksTool.SPEC.id,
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

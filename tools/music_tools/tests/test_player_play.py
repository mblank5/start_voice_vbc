"""Contract tests for music.player_play. Runs against the MOCK impl."""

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

from tools.music_tools.player_play_mock import PlayerPlayTool


@pytest.mark.asyncio
async def test_empty_track_name_validation_error() -> None:
    tool = PlayerPlayTool()
    call = _make_call(arguments={"track_name": ""})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.VALIDATION_ERROR


@pytest.mark.asyncio
async def test_track_name_plays_ok() -> None:
    tool = PlayerPlayTool()
    call = _make_call(arguments={"track_name": "卡农"})
    result = await tool.execute(call, ctx=_noop_ctx())
    assert result.status == ToolResultStatus.OK
    assert "正在播放" in result.output["summary"]
    assert "卡农" in result.output["summary"]


def _make_call(*, arguments: dict) -> ToolCall:
    return ToolCall(
        call_id=ToolCallId(new_id("tc")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        caller_agent=AgentId("music"),
        tool_id=PlayerPlayTool.SPEC.id,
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

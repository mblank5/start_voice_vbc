"""Mock player_pause. Always succeeds with a fixed summary."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.music_tools._shared import PLAYER_PAUSE_SPEC


class PlayerPauseTool(BaseTool):
    SPEC = PLAYER_PAUSE_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={"summary": "已暂停播放"},
            latency_ms=1,
            completed_at=now_ms(),
        )

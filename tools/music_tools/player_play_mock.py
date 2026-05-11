"""Mock player_play. Returns summary '正在播放《XXX》'."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.music_tools._shared import PLAYER_PLAY_SPEC


class PlayerPlayTool(BaseTool):
    SPEC = PLAYER_PLAY_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        track_name = str(call.arguments.get("track_name", "")).strip()
        if not track_name:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="track_name is required",
                latency_ms=0,
                completed_at=now_ms(),
            )

        track_id = call.arguments.get("track_id")
        summary = f"正在播放《{track_name}》"

        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={
                "summary": summary,
                "track_name": track_name,
                "track_id": track_id,
            },
            latency_ms=1,
            completed_at=now_ms(),
        )

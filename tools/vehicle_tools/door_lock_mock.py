"""Mock door_lock. Returns summary '已锁车' or '已解锁'."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.vehicle_tools._shared import DOOR_LOCK_SPEC


class DoorLockTool(BaseTool):
    SPEC = DOOR_LOCK_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        if "locked" not in call.arguments:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="'locked' is required (bool)",
                latency_ms=0,
                completed_at=now_ms(),
            )
        locked = bool(call.arguments.get("locked"))
        summary = "已锁车" if locked else "已解锁"

        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={"summary": summary, "locked": locked},
            latency_ms=1,
            completed_at=now_ms(),
        )

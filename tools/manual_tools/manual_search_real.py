"""Real manual_search. Phase 0 skeleton."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.manual_tools._shared import MANUAL_SEARCH_SPEC


class ManualSearchTool(BaseTool):
    SPEC = MANUAL_SEARCH_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.FAILED,
            error_message="manual_search real impl not implemented yet; use sandbox mode",
            latency_ms=0,
            completed_at=now_ms(),
        )

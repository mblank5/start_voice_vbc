"""Real ltm_upsert. Phase 0 skeleton: not implemented."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.memory_tools._shared import LTM_UPSERT_SPEC


class LtmUpsertTool(BaseTool):
    SPEC = LTM_UPSERT_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.FAILED,
            error_message="ltm_upsert real impl not implemented yet; use sandbox mode",
            latency_ms=0,
            completed_at=now_ms(),
        )

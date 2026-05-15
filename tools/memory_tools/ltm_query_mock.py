"""Mock ltm_query. Reads from in-process _store."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.memory_tools import _store
from tools.memory_tools._shared import LTM_QUERY_SPEC


class LtmQueryTool(BaseTool):
    SPEC = LTM_QUERY_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        query = str(call.arguments.get("query", "")).strip()
        if not query:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="query must be non-empty",
                latency_ms=0,
                completed_at=now_ms(),
            )
        try:
            limit = int(call.arguments.get("limit", 3))
        except (TypeError, ValueError):
            limit = 3
        limit = max(1, min(limit, 20))

        hits = _store.query(query, limit=limit)
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={"results": hits},
            latency_ms=1,
            completed_at=now_ms(),
        )

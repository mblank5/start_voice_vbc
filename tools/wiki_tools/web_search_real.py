"""Real web_search. Phase 0 skeleton: not implemented; returns FAILED."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.wiki_tools._shared import WEB_SEARCH_SPEC


class WebSearchTool(BaseTool):
    SPEC = WEB_SEARCH_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        # TODO (spec: docs/specs/wiki-agent/): wire to real web search provider.
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.FAILED,
            error_message="web_search real impl not implemented yet; use sandbox mode",
            latency_ms=0,
            completed_at=now_ms(),
        )

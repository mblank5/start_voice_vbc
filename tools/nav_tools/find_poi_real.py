"""Real find_poi. Calls the external nav provider.

Phase 0: skeleton only. Raises NotImplementedError on execute. Real impl must:
- Use a shared httpx.AsyncClient from the tool-registry service (no per-call client).
- Respect `call.wall_ms` via `anyio.fail_after` or similar.
- Parse provider response into `ToolResult.output`.
- On provider failure, return `ToolResult(status=FAILED)` — never raise.
"""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.nav_tools._shared import SPEC


class FindPoiTool(BaseTool):
    SPEC = SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        # TODO (spec: docs/specs/nav-agent/): wire to real nav provider.
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.FAILED,
            error_message="find_poi real impl not implemented yet; use sandbox mode",
            latency_ms=0,
            completed_at=now_ms(),
        )

"""Mock ltm_upsert. Writes to in-process _store."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.memory_tools import _store
from tools.memory_tools._shared import LTM_UPSERT_SPEC


class LtmUpsertTool(BaseTool):
    SPEC = LTM_UPSERT_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        value = str(call.arguments.get("value", "")).strip()
        if not value:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="value must be non-empty",
                latency_ms=0,
                completed_at=now_ms(),
            )
        # 没传 key 就用 value 的前 12 字作 key（确定性）。
        key = str(call.arguments.get("key", "")).strip() or value[:12]
        _store.upsert(key, value)
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={"key": key, "value": value, "saved": True},
            latency_ms=1,
            completed_at=now_ms(),
        )

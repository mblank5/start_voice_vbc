"""Tool executor for sandbox. Routes ToolCall to mock tool instances."""

from __future__ import annotations

import structlog

from packages.contracts.common import ToolId, now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core.tool_base import BaseTool, ToolContext

_log = structlog.get_logger(__name__)


def build_tool_executor(
    tools: dict[ToolId, BaseTool],
    tool_ctx: ToolContext,
) -> "callable":
    """Return an async callable that resolves and executes tool calls.

    Suitable as the `tool_executor` argument for InProcTransport.
    """

    async def executor(call: ToolCall) -> ToolResult:
        tool = tools.get(call.tool_id)
        if tool is None:
            _log.warning("tool_not_found", tool_id=call.tool_id)
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.FAILED,
                error_message=f"tool '{call.tool_id}' not registered",
                latency_ms=0,
                completed_at=now_ms(),
            )
        try:
            return await tool.execute(call, tool_ctx)
        except Exception as e:  # noqa: BLE001
            _log.exception("tool_execution_error", tool_id=call.tool_id, call_id=call.call_id)
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.FAILED,
                error_message=repr(e),
                latency_ms=0,
                completed_at=now_ms(),
            )

    return executor

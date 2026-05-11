"""Mock window_set. Deterministic, no network. Validates args; returns summary with label."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.vehicle_tools._shared import WINDOW_SET_SPEC

_WINDOW_LABELS: dict[str, str] = {
    "FL": "前左车窗",
    "FR": "前右车窗",
    "RL": "后左车窗",
    "RR": "后右车窗",
    "ALL": "所有车窗",
}


class WindowSetTool(BaseTool):
    SPEC = WINDOW_SET_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        window_raw = call.arguments.get("window")
        if not window_raw:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="window is required (FL|FR|RL|RR|ALL)",
                latency_ms=0,
                completed_at=now_ms(),
            )
        window = str(window_raw).upper()
        if window not in _WINDOW_LABELS:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message=f"window must be one of FL|FR|RL|RR|ALL, got: {window}",
                latency_ms=0,
                completed_at=now_ms(),
            )

        # position_pct: default 100 (fully open). Clamp to [0, 100].
        try:
            position_pct = int(call.arguments.get("position_pct", 100))
        except (TypeError, ValueError):
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="position_pct must be an integer",
                latency_ms=0,
                completed_at=now_ms(),
            )
        if position_pct < 0 or position_pct > 100:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="position_pct must be between 0 and 100",
                latency_ms=0,
                completed_at=now_ms(),
            )

        label = _WINDOW_LABELS[window]
        summary = f"已将{label}调到 {position_pct}%"

        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={
                "summary": summary,
                "window": window,
                "position_pct": position_pct,
            },
            latency_ms=1,
            completed_at=now_ms(),
        )

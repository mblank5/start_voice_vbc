"""Mock hvac_set. Deterministic. Validates args and returns a natural-language summary."""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.vehicle_tools._shared import HVAC_SET_SPEC


class HvacSetTool(BaseTool):
    SPEC = HVAC_SET_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        if "on" not in call.arguments:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="'on' is required (bool)",
                latency_ms=0,
                completed_at=now_ms(),
            )
        on = bool(call.arguments.get("on"))

        # temperature_c default 22
        try:
            temperature_c = float(call.arguments.get("temperature_c", 22))
        except (TypeError, ValueError):
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="temperature_c must be a number",
                latency_ms=0,
                completed_at=now_ms(),
            )
        if temperature_c < 16 or temperature_c > 32:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="temperature_c must be between 16 and 32",
                latency_ms=0,
                completed_at=now_ms(),
            )

        ac_on = bool(call.arguments.get("ac_on", True))

        if not on:
            summary = "空调已关闭"
        else:
            # Format integer temperatures without trailing .0 for friendlier TTS.
            temp_str = f"{int(temperature_c)}" if temperature_c.is_integer() else f"{temperature_c}"
            summary = f"空调已开启，温度设为{temp_str}度"

        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={
                "summary": summary,
                "on": on,
                "temperature_c": temperature_c,
                "ac_on": ac_on,
            },
            latency_ms=1,
            completed_at=now_ms(),
        )

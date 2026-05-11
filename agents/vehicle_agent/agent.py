"""Vehicle Agent. State-aware car control + active clarification + safety refusal.

Behavior:
1. Read current `VehicleState` via `self.ctx.state.get_vehicle()` at entry.
2. Parse utterance to classify intent:
   - Window (开窗/关窗/车窗) → `vehicle.window_set`. Require explicit window target; otherwise
     return CLARIFICATION_NEEDED.
   - HVAC (空调/温度/制冷/制热) → `vehicle.hvac_set`. Extract temperature from the utterance
     (e.g. "调到22度"); default 22.
   - Door (锁门/解锁) → `vehicle.door_lock`.
3. Safety refusal: if `vehicle.location.speed_kmh > 5` AND the utterance mentions 后备箱 →
   refuse with "行驶中不能打开后备箱".
4. Return OK with a natural-language summary for the composer.
"""

from __future__ import annotations

import re

import structlog

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, ResponseStatus
from packages.contracts.common import AgentId, SpanId, ToolCallId, ToolId, new_id, now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus
from packages.core import BaseAgent

_log = structlog.get_logger(__name__)


# Utterance fragment → canonical window enum.
_WINDOW_PATTERNS: list[tuple[str, str]] = [
    ("前左", "FL"),
    ("左前", "FL"),
    ("前右", "FR"),
    ("右前", "FR"),
    ("后左", "RL"),
    ("左后", "RL"),
    ("后右", "RR"),
    ("右后", "RR"),
    ("所有", "ALL"),
    ("全部", "ALL"),
    ("全车", "ALL"),
]


def _parse_window(utterance: str) -> str | None:
    """Return the canonical window code if the utterance names one, else None."""
    for frag, code in _WINDOW_PATTERNS:
        if frag in utterance:
            return code
    return None


def _parse_temperature(utterance: str) -> float | None:
    """Extract an explicit temperature like '调到22度' → 22.0, else None."""
    m = re.search(r"(\d+(?:\.\d+)?)\s*度", utterance)
    if not m:
        return None
    try:
        return float(m.group(1))
    except (TypeError, ValueError):
        return None


class VehicleAgent(BaseAgent):
    AGENT_ID = AgentId("vehicle")

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        utterance = request.utterance.strip()
        if not utterance:
            return self._clarify(request, "您想控制车上哪部分？")

        vehicle = await self.ctx.state.get_vehicle()
        speed = vehicle.location.speed_kmh

        # Safety: trunk-open while moving is refused outright.
        if "后备箱" in utterance and speed > 5:
            _log.info("vehicle_safety_refuse_trunk", speed_kmh=speed)
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.REFUSED,
                result={"summary": "行驶中不能打开后备箱，请停车后再操作"},
                error_message="行驶中不能打开后备箱",
                completed_at=now_ms(),
            )

        # Window control.
        if any(kw in utterance for kw in ("开窗", "关窗", "车窗", "窗")):
            window = _parse_window(utterance)
            is_close = "关" in utterance
            if window is None:
                # Special case: "关窗" (close) without a specifier is safe and universal,
                # we default to ALL. "开窗" (open) without a specifier is ambiguous — ask.
                if is_close and ("开" not in utterance):
                    window = "ALL"
                else:
                    return self._clarify(
                        request,
                        "您要开/关哪扇窗？前左、前右、后左、后右，还是所有？",
                    )
            # 关窗 → 0%; open → 100%.
            position_pct = 0 if is_close else 100
            return await self._call_tool(
                request,
                tool_id="vehicle.window_set",
                arguments={"window": window, "position_pct": position_pct},
            )

        # HVAC control.
        if any(kw in utterance for kw in ("空调", "温度", "制冷", "制热")):
            # Default: turn on unless user clearly said 关.
            on = not ("关" in utterance and "空调" in utterance)
            temperature_c = _parse_temperature(utterance) or 22.0
            ac_on = True
            if "制热" in utterance:
                ac_on = False
            return await self._call_tool(
                request,
                tool_id="vehicle.hvac_set",
                arguments={"on": on, "temperature_c": temperature_c, "ac_on": ac_on},
            )

        # Door control.
        if "解锁" in utterance:
            return await self._call_tool(
                request,
                tool_id="vehicle.door_lock",
                arguments={"locked": False},
            )
        if "锁门" in utterance or "锁车" in utterance:
            return await self._call_tool(
                request,
                tool_id="vehicle.door_lock",
                arguments={"locked": True},
            )

        # Nothing matched.
        return self._clarify(request, "抱歉，我没听清您想控制哪个部件，能再说一次吗？")

    async def _call_tool(
        self,
        request: AgentRequest,
        *,
        tool_id: str,
        arguments: dict,
    ) -> AgentResponse:
        """Invoke a vehicle tool via transport and map the result to an AgentResponse."""
        tool_call = ToolCall(
            call_id=ToolCallId(new_id("tc")),
            trace_id=request.trace_id,
            parent_span_id=SpanId(new_id("span")),
            caller_agent=self.AGENT_ID,
            tool_id=ToolId(tool_id),
            arguments=arguments,
            wall_ms=request.budget.wall_ms,
            created_at=now_ms(),
        )
        result = await self.ctx.transport.call_tool(tool_call)

        if result.status != ToolResultStatus.OK:
            _log.warning(
                "vehicle_tool_failed",
                tool_id=tool_id,
                status=result.status.value,
                error=result.error_message,
            )
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.FAILED,
                result={"summary": ""},
                error_message=result.error_message or f"tool {tool_id} failed",
                completed_at=now_ms(),
            )

        summary = result.output.get("summary", "")
        _log.info("vehicle_tool_ok", tool_id=tool_id, summary=summary[:80])
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": summary, "tool_output": result.output},
            completed_at=now_ms(),
        )

    @staticmethod
    def _clarify(request: AgentRequest, question: str) -> AgentResponse:
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.CLARIFICATION_NEEDED,
            result={"summary": question},
            clarification_question=question,
            completed_at=now_ms(),
        )

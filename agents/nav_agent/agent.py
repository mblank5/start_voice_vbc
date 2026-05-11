"""Nav Agent. Handles navigation requests by calling nav tools via transport.

On handle_request:
- Calls `nav.find_poi` tool via transport to resolve POI.
- If results found, returns the top result as summary.
- If no results, returns CLARIFICATION_NEEDED.
"""

from __future__ import annotations

import structlog

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, ResponseStatus
from packages.contracts.common import AgentId, SpanId, ToolCallId, ToolId, now_ms, new_id
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus
from packages.core import BaseAgent

_log = structlog.get_logger(__name__)


class NavAgent(BaseAgent):
    AGENT_ID = AgentId("nav")

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        """Resolve POI from user utterance using nav.find_poi tool."""
        utterance = request.utterance.strip()
        if not utterance:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.CLARIFICATION_NEEDED,
                result={"summary": ""},
                clarification_question="请问您要去哪里？",
                completed_at=now_ms(),
            )

        # Call the find_poi tool via transport.
        tool_call = ToolCall(
            call_id=ToolCallId(new_id("tc")),
            trace_id=request.trace_id,
            parent_span_id=SpanId(new_id("span")),
            caller_agent=self.AGENT_ID,
            tool_id=ToolId("nav.find_poi"),
            arguments={"query": utterance},
            wall_ms=request.budget.wall_ms,
            created_at=now_ms(),
        )

        result = await self.ctx.transport.call_tool(tool_call)

        if result.status != ToolResultStatus.OK:
            _log.warning("find_poi_failed", status=result.status, error=result.error_message)
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.CLARIFICATION_NEEDED,
                result={"summary": ""},
                clarification_question="POI查找失败，请再说一次目的地。",
                completed_at=now_ms(),
            )

        hits = result.output.get("results", [])
        if not hits:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.CLARIFICATION_NEEDED,
                result={"summary": ""},
                clarification_question="没有找到匹配的地点，请再说具体一点。",
                completed_at=now_ms(),
            )

        # If multiple results with different names, ask for clarification.
        unique_names = {h["name"] for h in hits}
        if len(unique_names) > 1:
            names_str = "、".join(unique_names)
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.CLARIFICATION_NEEDED,
                result={"summary": f"找到多个地点：{names_str}"},
                clarification_question=f"找到多个地点：{names_str}，请问您要去哪个？",
                completed_at=now_ms(),
            )

        # Single result or all same name — return it.
        top = hits[0]
        summary = f"已找到{top['name']}，地址：{top.get('address', '未知')}，距离{top.get('distance_m', 0)}米"

        _log.info("nav_poi_resolved", name=top["name"], distance_m=top.get("distance_m"))

        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={
                "summary": summary,
                "poi": top,
            },
            completed_at=now_ms(),
        )

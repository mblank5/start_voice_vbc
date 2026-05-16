"""Manual QA Agent. 车辆手册 RAG。

简单一刀切：所有请求走 manual_search 拿 top-1 + 引用页码。
没有命中就返回"手册里没找到，请联系 4S 店"。
"""

from __future__ import annotations

import structlog

from packages.contracts.agent_protocol import (
    AgentRequest,
    AgentResponse,
    ResponseStatus,
)
from packages.contracts.common import (
    AgentId,
    SpanId,
    ToolCallId,
    ToolId,
    TraceId,
    new_id,
    now_ms,
)
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus
from packages.core import BaseAgent

_log = structlog.get_logger(__name__)


class ManualQaAgent(BaseAgent):
    AGENT_ID = AgentId("manual_qa")

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        utt = request.utterance or ""
        wall_ms = max(80, min(700, request.budget.wall_ms - 50))

        call = ToolCall(
            call_id=ToolCallId(new_id("tc")),
            trace_id=TraceId(request.trace_id),
            parent_span_id=SpanId(new_id("sp")),
            caller_agent=self.AGENT_ID,
            tool_id=ToolId("manual.manual_search"),
            arguments={"query": utt},
            wall_ms=wall_ms,
            created_at=now_ms(),
        )
        result = await self.ctx.transport.call_tool(call)

        if result.status != ToolResultStatus.OK:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.FAILED,
                result={"summary": ""},
                error_message=result.error_message or "manual_search failed",
                completed_at=now_ms(),
            )

        results = result.output.get("results") or []
        if not results:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.OK,
                result={"summary": "手册里没找到相关说明，建议联系 4S 店或翻阅完整手册。"},
                completed_at=now_ms(),
            )

        top = results[0]
        summary = f"{top.get('answer', '')}（手册 {top.get('page', '')}）"
        _log.info("manual_qa_hit", topic=top.get("topic"), page=top.get("page"))
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": summary, "raw": result.output},
            completed_at=now_ms(),
        )

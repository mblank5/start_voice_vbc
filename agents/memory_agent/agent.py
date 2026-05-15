"""Memory Agent. 长期记忆读写。

策略（见 agents/memory_agent/CLAUDE.md）：
- 含"记住" / "记一下" / "请记得" → 调 memory.ltm_upsert 写入
- 否则 → 调 memory.ltm_query 查询，把 top-1 转成自然语言
"""

from __future__ import annotations

from typing import ClassVar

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


class MemoryAgent(BaseAgent):
    AGENT_ID = AgentId("memory")

    _SAVE_KW: ClassVar[tuple[str, ...]] = (
        "记住", "记一下", "请记得", "帮我记", "存一下",
    )

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        utt = request.utterance or ""
        budget_ms = max(40, min(400, request.budget.wall_ms - 50))

        if any(kw in utt for kw in self._SAVE_KW):
            value = self._strip_save_prefix(utt)
            if not value:
                return AgentResponse(
                    request_id=request.request_id,
                    trace_id=request.trace_id,
                    status=ResponseStatus.CLARIFICATION_NEEDED,
                    result={"summary": "您想让我记住什么？"},
                    clarification_question="您想让我记住什么？",
                    completed_at=now_ms(),
                )
            return await self._upsert(request, value, budget_ms)

        return await self._query(request, utt, budget_ms)

    @staticmethod
    def _strip_save_prefix(utt: str) -> str:
        for kw in MemoryAgent._SAVE_KW:
            if utt.startswith(kw):
                return utt[len(kw) :].strip(" ：:，,。.")
        # 中部出现："请记得我家在朝阳区" → 取关键词后的内容
        for kw in MemoryAgent._SAVE_KW:
            idx = utt.find(kw)
            if idx >= 0:
                return utt[idx + len(kw) :].strip(" ：:，,。.")
        return utt.strip()

    async def _upsert(self, request: AgentRequest, value: str, wall_ms: int) -> AgentResponse:
        call = ToolCall(
            call_id=ToolCallId(new_id("tc")),
            trace_id=TraceId(request.trace_id),
            parent_span_id=SpanId(new_id("sp")),
            caller_agent=self.AGENT_ID,
            tool_id=ToolId("memory.ltm_upsert"),
            arguments={"value": value},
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
                error_message=result.error_message or "ltm_upsert failed",
                completed_at=now_ms(),
            )
        _log.info("memory_saved", value=value[:60])
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": f"好的，我记住了：{value}"},
            completed_at=now_ms(),
        )

    async def _query(self, request: AgentRequest, hint: str, wall_ms: int) -> AgentResponse:
        call = ToolCall(
            call_id=ToolCallId(new_id("tc")),
            trace_id=TraceId(request.trace_id),
            parent_span_id=SpanId(new_id("sp")),
            caller_agent=self.AGENT_ID,
            tool_id=ToolId("memory.ltm_query"),
            arguments={"query": hint, "limit": 3},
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
                error_message=result.error_message or "ltm_query failed",
                completed_at=now_ms(),
            )
        results = result.output.get("results") or []
        if not results:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.OK,
                result={"summary": "我之前没记住相关的事。"},
                completed_at=now_ms(),
            )
        top = results[0]
        summary = f"我记得：{top.get('value', '')}"
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": summary, "raw": result.output},
            completed_at=now_ms(),
        )

"""Wiki Agent. 知识问答：静态事实直接答 / 动态事实走 web_search / 模糊地点走 geo_search。

三级策略（见 ADR 中 wiki-agent 设计 + agents/wiki_agent/CLAUDE.md）：
  Tier-1 静态事实  → 不调 tool，让 SystemAgent 的 composer / LLM 来回答
  Tier-2 动态事实  → 调 wiki.web_search（天气、股价、新闻、最新…）
  Tier-3 模糊地点  → 调 wiki.geo_search（附近的咖啡 / 加油站 / …）

为了让车端语音体验快，关键词命中即决策；用 LLM 做二次判别成本太高（多一次 LLM 调用）。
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
    new_id,
    now_ms,
)
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus
from packages.core import BaseAgent

_log = structlog.get_logger(__name__)


class WikiAgent(BaseAgent):
    AGENT_ID = AgentId("wiki")

    # Tier-2 触发：动态信息
    _DYNAMIC_KW: ClassVar[tuple[str, ...]] = (
        "天气", "气温", "下雨", "雪",
        "股价", "股票", "市值",
        "新闻", "今天发生", "最新", "最近",
        "油价", "汽油", "柴油",
        "今天", "现在",
    )
    # Tier-3 触发：模糊地点（带"附近"等空间限定词）
    _GEO_KW: ClassVar[tuple[str, ...]] = (
        "附近", "周围", "旁边", "周边", "最近的",
    )

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        utt = request.utterance or ""
        budget_ms = max(50, request.budget.wall_ms - 50)

        # Tier-3：模糊地点 —— 优先（"附近的天气"也归地点的话用户多半要 POI）
        if any(kw in utt for kw in self._GEO_KW):
            return await self._call_tool(
                request,
                tool_id="wiki.geo_search",
                arguments={"query": utt, "limit": 3},
                wall_ms=budget_ms,
                summary_builder=self._geo_summary,
            )

        # Tier-2：动态事实
        if any(kw in utt for kw in self._DYNAMIC_KW):
            return await self._call_tool(
                request,
                tool_id="wiki.web_search",
                arguments={"query": utt, "limit": 3},
                wall_ms=budget_ms,
                summary_builder=self._web_summary,
            )

        # Tier-1：静态事实 —— 不调 tool，把 utterance 原样回带给 SystemAgent 的 composer
        # 让 LLM 来回答即可；这里不返回错误，返回 OK 但不带 tool 输出。
        _log.info("wiki_static_fact", utterance=utt)
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={
                "summary": "",
                "tier": "static",
                "passthrough_utterance": utt,
            },
            completed_at=now_ms(),
        )

    async def _call_tool(
        self,
        request: AgentRequest,
        *,
        tool_id: str,
        arguments: dict,
        wall_ms: int,
        summary_builder,
    ) -> AgentResponse:
        from packages.contracts.common import ToolId, TraceId
        from packages.contracts.tool_protocol import ToolCall  # local import to avoid cycle

        call = ToolCall(
            call_id=ToolCallId(new_id("tc")),
            trace_id=TraceId(request.trace_id),
            parent_span_id=SpanId(new_id("sp")),
            caller_agent=self.AGENT_ID,
            tool_id=ToolId(tool_id),
            arguments=arguments,
            wall_ms=wall_ms,
            created_at=now_ms(),
        )
        result = await self.ctx.transport.call_tool(call)

        if result.status != ToolResultStatus.OK:
            _log.warning("wiki_tool_failed", tool_id=tool_id, status=result.status.value)
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.FAILED,
                result={"summary": ""},
                error_message=result.error_message or f"{tool_id} failed",
                completed_at=now_ms(),
            )

        summary = summary_builder(result.output, request.utterance)
        _log.info("wiki_tool_ok", tool_id=tool_id, summary=summary[:80])
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": summary, "raw": result.output},
            completed_at=now_ms(),
        )

    @staticmethod
    def _web_summary(output: dict, utt: str) -> str:
        results = output.get("results") or []
        if not results:
            return f"没有找到关于「{utt}」的实时信息"
        top = results[0]
        snippet = top.get("snippet") or top.get("title") or ""
        return snippet

    @staticmethod
    def _geo_summary(output: dict, utt: str) -> str:
        results = output.get("results") or []
        if not results:
            return "附近没有找到相关地点"
        names = [
            f"{r.get('name', '?')}（{r.get('distance_m', '?')} 米）"
            for r in results[:3]
        ]
        return "附近找到：" + "、".join(names)

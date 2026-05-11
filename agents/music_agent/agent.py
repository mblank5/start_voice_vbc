"""Music Agent. Playback control + content search.

Modes:
1. Transport-control (下一首/上一首/暂停/继续) → direct `music.player_*` tool call.
2. Content search (听 / 播放 / 来首 / 放首 + content) → `music.search_tracks` then
   `music.player_play` with the top result.
3. Underspecified ("放首歌" with nothing else) → CLARIFICATION_NEEDED.
"""

from __future__ import annotations

import re

import structlog

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, ResponseStatus
from packages.contracts.common import AgentId, SpanId, ToolCallId, ToolId, new_id, now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResultStatus
from packages.core import BaseAgent

_log = structlog.get_logger(__name__)


_CONTROL_KEYWORDS: list[tuple[str, str]] = [
    ("下一首", "music.player_next"),
    ("上一首", "music.player_next"),  # mock doesn't distinguish; production will.
    ("暂停", "music.player_pause"),
    ("继续", "music.player_pause"),  # resume modeled via same tool in mock.
    ("停止", "music.player_pause"),
]

# Content words that imply "I want to hear X". X must be non-trivial.
_CONTENT_TRIGGER = ("听", "播放", "来首", "放首", "来一首", "放一首")

# Words that, when alone, indicate a generic "play something" request — ambiguous.
_GENERIC_MARKERS = ("歌", "音乐", "首歌")


def _extract_query(utterance: str) -> str:
    """Strip control/trigger words to get the content keyword.

    E.g. "放首轻音乐" → "轻音乐"; "听周杰伦的歌" → "周杰伦的歌".
    """
    cleaned = utterance
    for trigger in _CONTENT_TRIGGER + ("点", "我想", "给我", "帮我"):
        cleaned = cleaned.replace(trigger, "")
    # Drop filler characters.
    cleaned = re.sub(r"[的,，。！!？\?\s]+", "", cleaned)
    return cleaned.strip()


class MusicAgent(BaseAgent):
    AGENT_ID = AgentId("music")

    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        utterance = request.utterance.strip()
        if not utterance:
            return self._clarify(request, "您想听什么？")

        # 1. Control mode first — cheapest and never ambiguous.
        for kw, tool_id in _CONTROL_KEYWORDS:
            if kw in utterance:
                return await self._call_single_tool(
                    request,
                    tool_id=tool_id,
                    arguments={},
                )

        # 2. Content mode.
        has_trigger = any(t in utterance for t in _CONTENT_TRIGGER)
        if has_trigger:
            query = _extract_query(utterance)
            # If the residual is only a generic marker like "歌" or empty, ask for type.
            if not query or query in _GENERIC_MARKERS or query in {"一首", "首", "一曲", "曲"}:
                return self._clarify(
                    request,
                    "您想听什么类型？流行、摇滚、古典、还是随便放一首？",
                )
            return await self._search_and_play(request, query)

        # Fallback: treat as a direct content query.
        return await self._search_and_play(request, utterance)

    async def _search_and_play(self, request: AgentRequest, query: str) -> AgentResponse:
        """Search for tracks, then play the top result."""
        search_result = await self._call_tool(
            request,
            tool_id="music.search_tracks",
            arguments={"query": query, "limit": 5},
        )
        if search_result.status != ToolResultStatus.OK:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.FAILED,
                result={"summary": ""},
                error_message=search_result.error_message or "search failed",
                completed_at=now_ms(),
            )

        hits = search_result.output.get("results", [])
        if not hits:
            return self._clarify(request, f"没找到和'{query}'相关的歌曲，要换一首吗？")

        top = hits[0]
        play_result = await self._call_tool(
            request,
            tool_id="music.player_play",
            arguments={"track_name": top["name"]},
        )
        if play_result.status != ToolResultStatus.OK:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.FAILED,
                result={"summary": ""},
                error_message=play_result.error_message or "play failed",
                completed_at=now_ms(),
            )

        summary = play_result.output.get("summary", f"正在播放《{top['name']}》")
        _log.info("music_play_ok", track=top["name"])
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={
                "summary": summary,
                "track": top,
                "search_hits": hits,
            },
            completed_at=now_ms(),
        )

    async def _call_single_tool(
        self,
        request: AgentRequest,
        *,
        tool_id: str,
        arguments: dict,
    ) -> AgentResponse:
        """Call one control tool and map result to AgentResponse."""
        result = await self._call_tool(request, tool_id=tool_id, arguments=arguments)
        if result.status != ToolResultStatus.OK:
            return AgentResponse(
                request_id=request.request_id,
                trace_id=request.trace_id,
                status=ResponseStatus.FAILED,
                result={"summary": ""},
                error_message=result.error_message or f"tool {tool_id} failed",
                completed_at=now_ms(),
            )
        summary = result.output.get("summary", "")
        return AgentResponse(
            request_id=request.request_id,
            trace_id=request.trace_id,
            status=ResponseStatus.OK,
            result={"summary": summary, "tool_output": result.output},
            completed_at=now_ms(),
        )

    async def _call_tool(
        self,
        request: AgentRequest,
        *,
        tool_id: str,
        arguments: dict,
    ):
        """Thin wrapper that builds a ToolCall and dispatches via transport."""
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
        return await self.ctx.transport.call_tool(tool_call)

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

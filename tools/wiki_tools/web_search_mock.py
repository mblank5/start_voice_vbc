"""Mock web_search. Hardcoded FAQ — deterministic, no network."""

from __future__ import annotations

from typing import Any

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.wiki_tools._shared import WEB_SEARCH_SPEC

# Hardcoded "FAQ" results. Order matters — first keyword hit wins.
# Each result is a list[dict] (top-N snippets) for a given keyword set.
_CORPUS: list[tuple[tuple[str, ...], list[dict[str, Any]]]] = [
    (
        ("天气", "气温"),
        [
            {
                "title": "今日北京天气",
                "snippet": "今天北京晴 22°C，南风 3 级，空气良好。",
                "url": "https://example.com/weather/beijing",
            }
        ],
    ),
    (
        ("特斯拉", "tesla", "股价"),
        [
            {
                "title": "特斯拉(TSLA)股价",
                "snippet": "特斯拉最新股价约 250 美元，今日小幅上涨 1.2%。",
                "url": "https://example.com/stocks/tsla",
            }
        ],
    ),
    (
        ("新闻", "最新", "今天发生"),
        [
            {
                "title": "今日要闻",
                "snippet": "今天暂无重大突发新闻，市场总体稳定。",
                "url": "https://example.com/news/today",
            }
        ],
    ),
    (
        ("奥运", "世界杯"),
        [
            {
                "title": "体育赛事速览",
                "snippet": "近期无大型体育赛事进行中。",
                "url": "https://example.com/sports",
            }
        ],
    ),
    (
        ("油价", "汽油"),
        [
            {
                "title": "今日油价",
                "snippet": "92号汽油 7.85 元/升，95号 8.32 元/升（北京）。",
                "url": "https://example.com/oil",
            }
        ],
    ),
]


def _search(query: str, limit: int) -> list[dict[str, Any]]:
    q_lower = query.lower()
    for keywords, hits in _CORPUS:
        for kw in keywords:
            if kw in query or kw in q_lower:
                return hits[:limit]
    return []


class WebSearchTool(BaseTool):
    SPEC = WEB_SEARCH_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        query = str(call.arguments.get("query", "")).strip()
        if not query:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="query must be non-empty",
                latency_ms=0,
                completed_at=now_ms(),
            )
        try:
            limit = int(call.arguments.get("limit", 3))
        except (TypeError, ValueError):
            limit = 3
        limit = max(1, min(limit, 10))

        hits = _search(query, limit)
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={"results": hits},
            latency_ms=2,
            completed_at=now_ms(),
        )

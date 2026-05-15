"""Mock geo_search. Returns 3 nearby POIs deterministically.

Differs from `nav.find_poi` in that this returns lifestyle metadata (rating, category)
suitable for "nearby coffee" or "good restaurant" queries — not navigation routing.
"""

from __future__ import annotations

from typing import Any

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.wiki_tools._shared import GEO_SEARCH_SPEC

# Category → list[POI]. Each POI has a "category" tag for ranking.
_CORPUS: list[tuple[tuple[str, ...], list[dict[str, Any]]]] = [
    (
        ("咖啡", "coffee", "星巴克", "瑞幸"),
        [
            {"name": "星巴克(国贸店)", "category": "咖啡", "rating": 4.5, "distance_m": 320},
            {"name": "瑞幸咖啡(SOHO店)", "category": "咖啡", "rating": 4.3, "distance_m": 480},
            {"name": "Manner Coffee", "category": "咖啡", "rating": 4.6, "distance_m": 720},
        ],
    ),
    (
        ("吃饭", "餐厅", "饭店", "美食"),
        [
            {"name": "海底捞火锅", "category": "餐厅", "rating": 4.7, "distance_m": 580},
            {"name": "西贝莜面村", "category": "餐厅", "rating": 4.4, "distance_m": 820},
            {"name": "九毛九", "category": "餐厅", "rating": 4.3, "distance_m": 950},
        ],
    ),
    (
        ("加油", "加油站"),
        [
            {"name": "中石化(朝阳门站)", "category": "加油站", "rating": 4.2, "distance_m": 410},
            {"name": "中石油(东四环)", "category": "加油站", "rating": 4.0, "distance_m": 1200},
            {"name": "壳牌加油站", "category": "加油站", "rating": 4.5, "distance_m": 1500},
        ],
    ),
    (
        ("超市", "便利店", "买东西"),
        [
            {"name": "全家便利店", "category": "便利店", "rating": 4.3, "distance_m": 180},
            {"name": "永辉超市", "category": "超市", "rating": 4.5, "distance_m": 760},
            {"name": "7-Eleven", "category": "便利店", "rating": 4.2, "distance_m": 230},
        ],
    ),
]


def _search(query: str, limit: int) -> list[dict[str, Any]]:
    q_lower = query.lower()
    for keywords, hits in _CORPUS:
        for kw in keywords:
            if kw in query or kw in q_lower:
                return hits[:limit]
    # Default fallback — first category.
    return _CORPUS[0][1][:limit]


class GeoSearchTool(BaseTool):
    SPEC = GEO_SEARCH_SPEC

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

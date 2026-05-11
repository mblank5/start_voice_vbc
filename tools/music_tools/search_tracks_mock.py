"""Mock search_tracks. Deterministic corpus keyed by genre/mood keywords."""

from __future__ import annotations

from typing import Any

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.music_tools._shared import SEARCH_TRACKS_SPEC

# Category → ordered track list. First match wins when scanning the query.
_CORPUS: list[tuple[tuple[str, ...], list[dict[str, Any]]]] = [
    (
        ("轻音乐", "轻松", "舒缓"),
        [
            {"name": "卡农", "artist": "Johann Pachelbel"},
            {"name": "夜曲", "artist": "肖邦"},
        ],
    ),
    (
        ("摇滚", "rock"),
        [
            {"name": "光辉岁月", "artist": "Beyond"},
            {"name": "海阔天空", "artist": "Beyond"},
        ],
    ),
    (
        ("古典",),
        [
            {"name": "月光奏鸣曲", "artist": "贝多芬"},
            {"name": "G弦上的咏叹调", "artist": "巴赫"},
        ],
    ),
    (
        ("流行", "pop"),
        [
            {"name": "七里香", "artist": "周杰伦"},
            {"name": "晴天", "artist": "周杰伦"},
        ],
    ),
]

# Default fallback corpus — when nothing specific is matched.
_DEFAULT_TRACKS: list[dict[str, Any]] = [
    {"name": "夜曲", "artist": "肖邦"},
    {"name": "卡农", "artist": "Johann Pachelbel"},
]


def _search(query: str, limit: int) -> list[dict[str, Any]]:
    for keywords, tracks in _CORPUS:
        for kw in keywords:
            if kw in query.lower() or kw in query:
                return tracks[:limit]
    # No genre/mood match — try name match across all tracks.
    all_tracks = [t for _, tracks in _CORPUS for t in tracks]
    name_hits = [t for t in all_tracks if query in t["name"] or t["name"] in query]
    if name_hits:
        return name_hits[:limit]
    # Fallback.
    return _DEFAULT_TRACKS[:limit]


class SearchTracksTool(BaseTool):
    SPEC = SEARCH_TRACKS_SPEC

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
            limit = int(call.arguments.get("limit", 5))
        except (TypeError, ValueError):
            limit = 5
        limit = max(1, min(limit, 20))

        hits = _search(query, limit)

        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={"results": hits},
            latency_ms=1,
            completed_at=now_ms(),
        )

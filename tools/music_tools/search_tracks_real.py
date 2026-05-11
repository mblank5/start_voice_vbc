"""Real search_tracks. Phase 0: skeleton only."""

from __future__ import annotations

from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core import BaseTool, ToolContext

from tools.music_tools._shared import SEARCH_TRACKS_SPEC


class SearchTracksTool(BaseTool):
    SPEC = SEARCH_TRACKS_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        raise NotImplementedError("search_tracks real impl not implemented yet; use sandbox mode")

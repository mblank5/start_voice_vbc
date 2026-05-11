"""Real player_play. Calls the music provider API. Phase 0: skeleton only."""

from __future__ import annotations

from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core import BaseTool, ToolContext

from tools.music_tools._shared import PLAYER_PLAY_SPEC


class PlayerPlayTool(BaseTool):
    SPEC = PLAYER_PLAY_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        # TODO (spec: docs/specs/music-agent/): wire to real music provider.
        raise NotImplementedError("player_play real impl not implemented yet; use sandbox mode")

"""Real player_pause. Phase 0: skeleton only."""

from __future__ import annotations

from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core import BaseTool, ToolContext

from tools.music_tools._shared import PLAYER_PAUSE_SPEC


class PlayerPauseTool(BaseTool):
    SPEC = PLAYER_PAUSE_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        raise NotImplementedError("player_pause real impl not implemented yet; use sandbox mode")

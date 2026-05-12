"""Real door_lock. Calls the vehicle edge control bus. Phase 0: skeleton only."""

from __future__ import annotations

from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core import BaseTool, ToolContext

from tools.vehicle_tools._shared import DOOR_LOCK_SPEC


class DoorLockTool(BaseTool):
    SPEC = DOOR_LOCK_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        # TODO (spec: docs/specs/vehicle-agent/): wire to real vehicle control bus.
        raise NotImplementedError("door_lock real impl not implemented yet; use sandbox mode")

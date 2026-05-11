"""Real hvac_set. Calls the vehicle edge control bus. Phase 0: skeleton only."""

from __future__ import annotations

from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core import BaseTool, ToolContext

from tools.vehicle_tools._shared import HVAC_SET_SPEC


class HvacSetTool(BaseTool):
    SPEC = HVAC_SET_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        # TODO (spec: docs/specs/vehicle-agent/): wire to real vehicle control bus.
        raise NotImplementedError("hvac_set real impl not implemented yet; use sandbox mode")

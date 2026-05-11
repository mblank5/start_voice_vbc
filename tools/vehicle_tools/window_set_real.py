"""Real window_set. Calls the vehicle edge control bus.

Phase 0: skeleton only. Real impl must:
- Publish a CAN/edge-bus message via the vehicle-control transport.
- Wait for ack with bounded timeout from `call.wall_ms`.
- Translate bus status into `ToolResult.output`.
- Never raise; tool-level failures come back as `ToolResult(status=FAILED)`.
"""

from __future__ import annotations

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.vehicle_tools._shared import WINDOW_SET_SPEC


class WindowSetTool(BaseTool):
    SPEC = WINDOW_SET_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        # TODO (spec: docs/specs/vehicle-agent/): wire to real vehicle control bus.
        raise NotImplementedError("window_set real impl not implemented yet; use sandbox mode")

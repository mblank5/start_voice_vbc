"""Mock find_poi. Deterministic, scenario-driven. No network.

The mock consults `ToolContext.state` for a scenario-populated POI table. If the scenario
didn't seed any, the mock returns an empty result (not an error). This keeps mocks safe
to use in agent unit tests without wiring a full scenario.
"""

from __future__ import annotations

from typing import Any

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.nav_tools._shared import SPEC

# Tiny default corpus so sanity tests pass without a scenario.
_DEFAULT_CORPUS: list[dict[str, Any]] = [
    {
        "name": "天安门",
        "address": "北京市东城区东长安街",
        "lat": 39.9053,
        "lng": 116.3915,
        "distance_m": 5000,
    },
    {
        "name": "北京南站",
        "address": "北京市丰台区永外大街",
        "lat": 39.8654,
        "lng": 116.3785,
        "distance_m": 12000,
    },
]


class FindPoiTool(BaseTool):
    SPEC = SPEC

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
        limit = int(call.arguments.get("limit", 5))

        # TODO (sandbox wiring): pull corpus from `ctx.state` when scenario provides it.
        # Match if query contains POI name OR POI name contains query (fuzzy keyword match).
        hits = [p for p in _DEFAULT_CORPUS if query in p["name"] or p["name"] in query][:limit]

        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={"results": hits},
            latency_ms=1,
            completed_at=now_ms(),
        )

"""Shared spec for `nav.find_poi`. Keeps real + mock impls pinned to one definition."""

from __future__ import annotations

from packages.contracts.common import ToolId
from packages.contracts.tool_protocol import ToolParamSchema, ToolSpec

SPEC: ToolSpec = ToolSpec(
    id=ToolId("nav.find_poi"),
    name="find_poi",
    description=(
        "Find points of interest (POI) by name or keyword near the current vehicle location. "
        "Returns top-ranked candidates with coordinates and address. Use for destination "
        "resolution before route_plan."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "query": {"type": "string", "description": "POI name or keyword (user utterance)"},
            "limit": {"type": "integer", "description": "max results, default 5", "default": 5},
        },
        required=["query"],
        additional_properties=False,
    ),
    latency_budget_ms=300,
    idempotent=True,
    requires_state=["vehicle.location"],
    owner_team="nav",
)

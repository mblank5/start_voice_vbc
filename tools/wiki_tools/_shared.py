"""Shared specs for wiki tools (web_search / geo_search). Real + mock impls share these."""

from __future__ import annotations

from packages.contracts.common import ToolId
from packages.contracts.tool_protocol import ToolParamSchema, ToolSpec

WEB_SEARCH_SPEC: ToolSpec = ToolSpec(
    id=ToolId("wiki.web_search"),
    name="web_search",
    description=(
        "Open-domain web search for dynamic facts (weather / stock prices / news / current "
        "events / latest things). Returns a top snippet ready for read-out. Do NOT use for "
        "static knowledge that the LLM already knows."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "query": {"type": "string", "description": "natural-language search query"},
            "limit": {"type": "integer", "description": "max results, default 3", "default": 3},
        },
        required=["query"],
        additional_properties=False,
    ),
    latency_budget_ms=600,
    idempotent=True,
    requires_state=[],
    owner_team="wiki",
)


GEO_SEARCH_SPEC: ToolSpec = ToolSpec(
    id=ToolId("wiki.geo_search"),
    name="geo_search",
    description=(
        "Search nearby points-of-interest (附近 / 旁边 / 周围) by category or keyword. "
        "Differs from `nav.find_poi` in that this returns reviews / category data, not "
        "just navigation-quality coordinates. Pair with nav.find_poi for routing."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "query": {"type": "string", "description": "POI category or keyword"},
            "radius_m": {"type": "integer", "description": "search radius in meters", "default": 1000},
            "limit": {"type": "integer", "description": "max results, default 3", "default": 3},
        },
        required=["query"],
        additional_properties=False,
    ),
    latency_budget_ms=400,
    idempotent=True,
    requires_state=["vehicle.location"],
    owner_team="wiki",
)

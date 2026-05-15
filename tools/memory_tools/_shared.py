"""Shared specs for memory tools (ltm_query / ltm_upsert)."""

from __future__ import annotations

from packages.contracts.common import ToolId
from packages.contracts.tool_protocol import ToolParamSchema, ToolSpec

LTM_QUERY_SPEC: ToolSpec = ToolSpec(
    id=ToolId("memory.ltm_query"),
    name="ltm_query",
    description=(
        "Query long-term memory by natural-language hint. Returns top matching memories. "
        "Use for 'do I remember…' style queries."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "query": {"type": "string", "description": "natural-language hint"},
            "limit": {"type": "integer", "description": "max results, default 3", "default": 3},
        },
        required=["query"],
        additional_properties=False,
    ),
    latency_budget_ms=40,  # 40ms 硬预算，对齐 agents/memory_agent/CLAUDE.md
    idempotent=True,
    requires_state=[],
    owner_team="memory",
)


LTM_UPSERT_SPEC: ToolSpec = ToolSpec(
    id=ToolId("memory.ltm_upsert"),
    name="ltm_upsert",
    description=(
        "Save a fact to long-term memory. Use when user explicitly asks to remember "
        "something ('记住…' / '请记得…')."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "key": {"type": "string", "description": "stable canonical key, e.g. 'home.address'"},
            "value": {"type": "string", "description": "the fact to remember"},
        },
        required=["value"],
        additional_properties=False,
    ),
    latency_budget_ms=80,
    idempotent=False,
    requires_state=[],
    owner_team="memory",
)

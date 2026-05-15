"""Shared spec for manual_search."""

from __future__ import annotations

from packages.contracts.common import ToolId
from packages.contracts.tool_protocol import ToolParamSchema, ToolSpec

MANUAL_SEARCH_SPEC: ToolSpec = ToolSpec(
    id=ToolId("manual.manual_search"),
    name="manual_search",
    description=(
        "RAG over the vehicle owner's manual. Returns the most relevant FAQ entry with "
        "a citation page reference. Use for 'how do I…' / 'what does X warning mean' "
        "type questions."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "query": {"type": "string", "description": "user's question, in Chinese"},
        },
        required=["query"],
        additional_properties=False,
    ),
    latency_budget_ms=600,
    idempotent=True,
    requires_state=[],
    owner_team="manual_qa",
)

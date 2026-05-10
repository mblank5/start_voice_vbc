"""Tool specifications. Tools register these with the Tool Registry at boot."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import ToolId


class ToolParamSchema(BaseModel):
    """JSON-schema-compatible parameter schema. Kept minimal; we don't need the full spec."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    type: str = Field(description="'object' for tool params; other types used for nested fields.")
    properties: dict[str, dict[str, Any]] = Field(default_factory=dict)
    required: list[str] = Field(default_factory=list)
    additional_properties: bool = Field(default=False)


class ToolSpec(BaseModel):
    """What a tool advertises to the registry and to LLM tool-calling prompts.

    `idempotent` and `requires_state` are voice-vbc extensions beyond MCP: the System Agent's
    planner uses them to decide whether a tool is safe to retry and whether a fresh state
    snapshot must be fetched before calling.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: ToolId
    name: str = Field(description="Human-readable camelCase name surfaced to the LLM.")
    description: str = Field(description="One-paragraph description used verbatim in prompts.")
    params: ToolParamSchema

    # voice-vbc extensions
    latency_budget_ms: int = Field(ge=1, description="Soft SLO; planner uses this.")
    idempotent: bool = Field(description="Safe to retry? Non-idempotent tools get no retries.")
    requires_state: list[str] = Field(
        default_factory=list,
        description="State keys (dot paths) this tool needs fresh before invocation.",
    )
    owner_team: str = Field(description="Team responsible for this tool, for on-call routing.")

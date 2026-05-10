"""Tool call and result envelopes. Wire-compatible with MCP `tools/call` shape plus our fields."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import (
    AgentId,
    EpochMs,
    SpanId,
    ToolCallId,
    ToolId,
    TraceId,
)


class ToolResultStatus(StrEnum):
    OK = "ok"
    FAILED = "failed"
    TIMEOUT = "timeout"
    DENIED = "denied"  # permissions/scope denial by the registry
    VALIDATION_ERROR = "validation_error"


class ToolCall(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    call_id: ToolCallId
    trace_id: TraceId
    parent_span_id: SpanId
    caller_agent: AgentId
    tool_id: ToolId
    arguments: dict[str, Any] = Field(description="Validated against ToolSpec.params.")
    wall_ms: int = Field(ge=1, description="Soft deadline; registry enforces a hard cutoff.")
    created_at: EpochMs


class ToolResult(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    call_id: ToolCallId
    trace_id: TraceId
    status: ToolResultStatus
    output: dict[str, Any] = Field(default_factory=dict)
    error_message: str | None = None
    latency_ms: int = Field(ge=0)
    completed_at: EpochMs

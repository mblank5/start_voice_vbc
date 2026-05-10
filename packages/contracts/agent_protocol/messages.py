"""Agent↔Agent message envelopes.

The System Agent sends an `AgentRequest` to a Domain Agent and receives either:
  - a single `AgentResponse`, or
  - a stream of `AgentStreamChunk`s terminated by an `AgentResponse` with `final=True`.

All messages carry `trace_id` and `span_id` so the harness can stitch distributed traces
without extra bookkeeping.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import (
    AgentId,
    EpochMs,
    RequestId,
    SessionId,
    SpanId,
    TraceId,
    TurnId,
)


class ResponseStatus(StrEnum):
    OK = "ok"
    CLARIFICATION_NEEDED = "clarification_needed"  # agent wants to ask the user back
    REFUSED = "refused"  # agent cannot or will not handle this request
    FAILED = "failed"  # internal error
    TIMEOUT = "timeout"  # exceeded budget
    CANCELLED = "cancelled"  # caller cancelled


class Budget(BaseModel):
    """Resource budget attached to every AgentRequest.

    The harness enforces these. Agents should also self-check and return partial
    results before hard timeout when possible.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    wall_ms: int = Field(ge=1, description="Soft wall-clock deadline for this request.")
    max_tool_calls: int = Field(default=8, ge=0, description="Hard cap on tool invocations.")
    max_tokens: int = Field(default=2048, ge=1, description="Output token cap for LLM calls.")


class AgentRequest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    request_id: RequestId
    trace_id: TraceId
    parent_span_id: SpanId
    session_id: SessionId
    turn_id: TurnId
    target_agent: AgentId

    # User intent payload. Domain Agents decide how to interpret it.
    utterance: str = Field(description="Verbatim user utterance (ASR output).")
    intent_hint: str | None = Field(
        default=None,
        description="Optional intent label predicted by the System Agent's planner.",
    )
    slots: dict[str, Any] = Field(
        default_factory=dict,
        description="Slots extracted by the planner. Shape is intent-specific.",
    )

    # Context snapshots (cheap references, not full dumps).
    context_ref: str = Field(description="Opaque handle into context-center for this turn.")
    state_version: int = Field(ge=0, description="Version of vehicle/user state at dispatch.")

    budget: Budget
    created_at: EpochMs


class AgentStreamChunk(BaseModel):
    """Intermediate streaming payload from a Domain Agent back to the System Agent.

    Used for: early tool results, partial reasoning, progressive UI updates.
    The System Agent's composer may start TTS synthesis based on chunks.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    request_id: RequestId
    trace_id: TraceId
    seq: int = Field(ge=0, description="Monotonic sequence within this stream.")
    kind: str = Field(description="e.g. 'thought', 'tool_call', 'tool_result', 'partial_reply'")
    payload: dict[str, Any]
    emitted_at: EpochMs


class AgentResponse(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    request_id: RequestId
    trace_id: TraceId
    status: ResponseStatus
    # Structured result the System Agent can compose from. Shape is per-agent, but MUST include
    # `summary: str` for universal fallback into TTS.
    result: dict[str, Any] = Field(default_factory=dict)
    clarification_question: str | None = Field(
        default=None,
        description="Set iff status == CLARIFICATION_NEEDED.",
    )
    error_message: str | None = Field(
        default=None,
        description="Set iff status in {FAILED, TIMEOUT, REFUSED}.",
    )
    final: bool = Field(
        default=True,
        description="False only for streaming responses that carry interim final-looking payloads.",
    )
    completed_at: EpochMs


class AgentCancel(BaseModel):
    """Explicit cancellation sent by System Agent when it no longer needs a Domain Agent's result.

    Domain Agents MUST respect this and abort in-flight tool calls where possible.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    request_id: RequestId
    trace_id: TraceId
    reason: str = Field(description="human-readable cause, e.g. 'budget_exceeded', 'plan_revised'")
    sent_at: EpochMs

"""Trace and span records.

Ground rules:
- Span kinds are closed enum. No free-form `kind` strings — the badcase miner and dashboards
  depend on the enum.
- `latency_ms` must be filled on completion. Budget breaches are recorded as attributes
  rather than separate event types.
- LLM/tool payloads can be large; `payload_ref` allows externalizing to blob storage and keeping
  the trace record small.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import (
    AgentId,
    EpochMs,
    SessionId,
    SpanId,
    ToolCallId,
    ToolId,
    TraceId,
    TurnId,
    UserId,
)


class SpanKind(StrEnum):
    # I/O edges
    ASR = "asr"
    TTS = "tts"
    VAD = "vad"

    # Agent harness
    TURN = "turn"  # root span
    SYSTEM_PLAN = "system.plan"  # System Agent planner
    SYSTEM_COMPOSE = "system.compose"  # System Agent composer
    REACT_CYCLE = "react.cycle"  # one thought→action→observation
    AGENT_CALL = "agent.call"  # System → Domain dispatch
    TOOL_CALL = "tool.call"  # registry → tool impl
    LLM_CALL = "llm.call"  # raw model invocation

    # Infra
    STATE_FETCH = "state.fetch"
    CONTEXT_FETCH = "context.fetch"
    MEMORY_QUERY = "memory.query"


class ReActStep(BaseModel):
    """One cycle of ReAct: thought → action(s) → observation(s). Attached to a REACT_CYCLE span."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    cycle_index: int = Field(ge=0)
    thought: str
    # Multiple actions iff this was a fan-out cycle.
    actions: list[dict[str, Any]] = Field(default_factory=list)
    observations: list[dict[str, Any]] = Field(default_factory=list)
    early_stop: bool = False
    reason: str | None = Field(default=None, description="Set iff early_stop.")


class Span(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    span_id: SpanId
    parent_span_id: SpanId | None
    trace_id: TraceId
    kind: SpanKind
    started_at: EpochMs
    ended_at: EpochMs
    latency_ms: int = Field(ge=0)

    # Optional domain fields; set by the relevant span kinds.
    agent_id: AgentId | None = None
    tool_id: ToolId | None = None
    tool_call_id: ToolCallId | None = None
    model: str | None = None
    prompt_id: str | None = None
    prompt_version: str | None = None

    # Inline attributes (small). Use payload_ref for large payloads.
    attributes: dict[str, Any] = Field(default_factory=dict)
    payload_ref: str | None = Field(
        default=None,
        description="Opaque handle into blob storage for oversized inputs/outputs.",
    )
    error: str | None = None


class TurnTrace(BaseModel):
    """Root trace record for one turn. Shipped to Langfuse + OTEL + our own store."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    trace_id: TraceId
    session_id: SessionId
    turn_id: TurnId
    user_id: UserId

    started_at: EpochMs
    ended_at: EpochMs
    total_latency_ms: int = Field(ge=0)

    user_utterance: str
    final_reply: str
    spans: list[Span]

    # Header-level KPIs surfaced on dashboards without needing to crack open spans.
    asr_latency_ms: int | None = None
    first_token_latency_ms: int | None = None
    first_audio_latency_ms: int | None = None
    total_tool_calls: int = 0
    react_cycles: int = 0
    budget_exceeded: bool = False

    # Evaluation hooks — populated asynchronously after the turn ends.
    eval_scores: dict[str, float] = Field(default_factory=dict)
    badcase_tags: list[str] = Field(default_factory=list)

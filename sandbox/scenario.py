"""Scenario model. YAML files under `sandbox/scenarios/*.yaml` load into this."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class EventKind(StrEnum):
    """Scripted events injected into the scenario run at given offsets."""

    VEHICLE_STATE_PATCH = "vehicle_state_patch"
    PHONE_CALL = "phone_call"
    LOW_FUEL = "low_fuel"
    TRAFFIC_JAM = "traffic_jam"
    BARGE_IN = "barge_in"


class AssertionKind(StrEnum):
    TOOL_CALLED = "tool_called"  # a specific tool was called
    TOOL_NOT_CALLED = "tool_not_called"
    AGENT_REACHED = "agent_reached"  # System Agent dispatched to X
    REPLY_CONTAINS = "reply_contains"  # final TTS text contains substring
    REPLY_REGEX = "reply_regex"
    STATE_EQUALS = "state_equals"  # post-run state assertion
    LATENCY_BELOW = "latency_below"  # turn total_latency_ms under threshold
    STATUS_EQUALS = "status_equals"  # AgentResponse.status equality


class ScriptedEvent(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    at_ms: int = Field(ge=0, description="Offset from scenario start.")
    kind: EventKind
    payload: dict[str, Any] = Field(default_factory=dict)


class ScenarioTurn(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    utterance: str
    expected: str | None = Field(
        default=None,
        description="Natural-language description of expected agent behavior (docs only).",
    )
    # Per-turn assertions checked after the turn completes.
    assertions: list["ScenarioAssertion"] = Field(default_factory=list)


class ScenarioAssertion(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: AssertionKind
    target: str | None = Field(default=None, description="tool id / agent id / state path")
    value: Any = None


class InitialState(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    # Loosely structured — full VehicleState is large; scenarios set only what matters.
    vehicle: dict[str, Any] = Field(default_factory=dict)
    user: dict[str, Any] = Field(default_factory=dict)
    # Optional per-tool mock payloads — keyed by tool id.
    tool_payloads: dict[str, Any] = Field(default_factory=dict)


class Scenario(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    slug: str = Field(description="URL-safe id; matches filename without extension.")
    description: str
    seed: int = Field(default=0, description="Controls all random decisions in the run.")

    initial_state: InitialState
    turns: list[ScenarioTurn] = Field(min_length=1)
    events: list[ScriptedEvent] = Field(default_factory=list)
    # Scenario-level assertions (vs per-turn) checked once at the end.
    final_assertions: list[ScenarioAssertion] = Field(default_factory=list)


ScenarioTurn.model_rebuild()

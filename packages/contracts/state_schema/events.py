"""State change events. Every mutation on any state class MUST emit one of these.

The state-center service is the fan-out point; edge and cloud subscribe based on what
they own vs replicate.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import EpochMs


class StateSource(StrEnum):
    EDGE = "edge"
    CLOUD = "cloud"
    SANDBOX = "sandbox"  # synthesized by a scenario; must be tagged so traces are clean


class StateEventKind(StrEnum):
    VEHICLE_DELTA = "vehicle.delta"
    USER_PROFILE_UPDATE = "user.profile.update"
    SESSION_START = "session.start"
    SESSION_END = "session.end"
    TURN_START = "turn.start"
    TURN_END = "turn.end"


class StateEvent(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: StateEventKind
    source: StateSource
    version: int = Field(ge=0, description="Monotonic per (entity_kind, entity_id).")
    entity_id: str = Field(description="vehicle_id / user_id / session_id depending on kind")
    # Dotted-path → new-value deltas. Empty dict permitted for pure marker events (session.start).
    changes: dict[str, Any] = Field(default_factory=dict)
    emitted_at: EpochMs
    # Correlation: state changes triggered by a specific turn/trace should reference it.
    trace_id: str | None = None

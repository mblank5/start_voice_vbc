"""Vehicle + user + session state.

State is edge-owned for vehicle telemetry, cloud-owned for user profile, and co-owned for
session-derived fields. Every change produces a `StateEvent` with (version, source, ts).

See ADR-0005 for edge/cloud sync protocol.
"""

from packages.contracts.state_schema.events import StateEvent, StateEventKind, StateSource
from packages.contracts.state_schema.session import SessionState
from packages.contracts.state_schema.user import UserProfile
from packages.contracts.state_schema.vehicle import (
    GearPosition,
    HvacState,
    Location,
    VehicleState,
)

__all__ = [
    "GearPosition",
    "HvacState",
    "Location",
    "SessionState",
    "StateEvent",
    "StateEventKind",
    "StateSource",
    "UserProfile",
    "VehicleState",
]

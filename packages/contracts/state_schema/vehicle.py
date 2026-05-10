"""Vehicle state. Edge-owned; cloud receives deltas via WebSocket."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import EpochMs


class GearPosition(StrEnum):
    P = "P"
    R = "R"
    N = "N"
    D = "D"


class Location(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    heading_deg: float = Field(ge=0, lt=360)
    speed_kmh: float = Field(ge=0)


class HvacState(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    on: bool
    temperature_c: float = Field(ge=16, le=32)
    fan_level: int = Field(ge=0, le=7)
    ac_on: bool
    defrost_front: bool = False
    defrost_rear: bool = False


class VehicleState(BaseModel):
    """Snapshot. Not everything an agent might want — agents can request richer slices via tools."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    version: int = Field(ge=0, description="Monotonic per-vehicle version.")
    updated_at: EpochMs

    gear: GearPosition
    location: Location
    hvac: HvacState

    battery_pct: float = Field(ge=0, le=100)
    range_km: float = Field(ge=0)
    doors_locked: bool
    windows_open_pct: dict[str, int] = Field(
        default_factory=dict,
        description="per-window 0..100; keys: FL, FR, RL, RR",
    )
    adas_engaged: bool = False
    driver_present: bool = True

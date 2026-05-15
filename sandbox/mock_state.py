"""Mock state backend for sandbox runs. Returns static state from scenario initial_state."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from packages.contracts.common import UserId
from packages.contracts.state_schema import (
    GearPosition,
    HvacState,
    Location,
    SessionState,
    StateEvent,
    StateEventKind,
    UserProfile,
    VehicleState,
)
from packages.core.state_backend import StateBackend, StateSubscription
from sandbox.scenario import InitialState


class _EmptySubscription(StateSubscription):
    """No-op subscription; sandbox doesn't emit live state events."""

    def __aiter__(self) -> AsyncIterator[StateEvent]:
        return self

    async def __anext__(self) -> StateEvent:
        raise StopAsyncIteration

    async def aclose(self) -> None:
        pass


class MockStateBackend(StateBackend):
    """Static state backend driven by scenario's initial_state."""

    __slots__ = ("_vehicle", "_user", "_session", "_tool_payloads")

    def __init__(self, initial: InitialState) -> None:
        self._tool_payloads = initial.tool_payloads
        self._vehicle = self._build_vehicle(initial.vehicle)
        self._user = self._build_user(initial.user)
        self._session = self._build_session()

    @staticmethod
    def _build_vehicle(v: dict[str, Any]) -> VehicleState:
        loc = v.get("location", {})
        hvac = v.get("hvac", {})
        return VehicleState(
            version=1,
            updated_at=0,
            gear=GearPosition(v.get("gear", "P")),
            location=Location(
                lat=loc.get("lat", 39.9),
                lng=loc.get("lng", 116.4),
                heading_deg=loc.get("heading_deg", 0),
                speed_kmh=loc.get("speed_kmh", 0),
            ),
            hvac=HvacState(
                on=hvac.get("on", True),
                temperature_c=hvac.get("temperature_c", 24),
                fan_level=hvac.get("fan_level", 3),
                ac_on=hvac.get("ac_on", True),
                defrost_front=hvac.get("defrost_front", False),
                defrost_rear=hvac.get("defrost_rear", False),
            ),
            battery_pct=v.get("battery_pct", 80),
            range_km=v.get("range_km", 400),
            doors_locked=v.get("doors_locked", True),
            windows_open_pct=v.get("windows_open_pct", {}),
        )

    @staticmethod
    def _build_user(u: dict[str, Any]) -> UserProfile:
        return UserProfile(
            user_id=UserId(u.get("user_id", "u_mock")),
            display_name=u.get("display_name", "车主"),
            updated_at=0,
            persona_id=u.get("persona_id", "default"),
            preferred_language=u.get("preferred_language", "zh-CN"),
        )

    def _build_session(self) -> SessionState:
        return SessionState(
            session_id="sess_mock",
            user_id=self._user.user_id,
            started_at=0,
            last_activity_at=0,
            turn_count=0,
        )

    @property
    def tool_payloads(self) -> dict[str, Any]:
        return self._tool_payloads

    async def get_vehicle(self, *, min_version: int = 0) -> VehicleState:
        return self._vehicle

    async def get_user(self, user_id: UserId) -> UserProfile:
        return self._user

    async def get_session(self, session_id: str) -> SessionState:
        return self._session

    async def subscribe(
        self, *, kinds: list[StateEventKind] | None = None
    ) -> StateSubscription:
        return _EmptySubscription()

    async def aclose(self) -> None:
        pass

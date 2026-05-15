"""State backend abstraction.

Two concrete implementations:
- `CloudStateBackend` — talks to state-center via HTTP + WebSocket subscription.
- `SandboxStateBackend` — driven by scenario scripts; deterministic.

Contract:
- `get_vehicle` returns a consistent snapshot at or after the provided `min_version`.
- `subscribe` returns an async iterator of `StateEvent`s; backends must filter by `kinds`
  if provided.
- Backends MUST guarantee monotonic `version` per entity.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from packages.contracts.common import UserId
from packages.contracts.state_schema import (
    SessionState,
    StateEvent,
    StateEventKind,
    UserProfile,
    VehicleState,
)


class StateSubscription(ABC):
    """Handle to an active subscription. `aclose` MUST be idempotent."""

    @abstractmethod
    def __aiter__(self) -> AsyncIterator[StateEvent]: ...

    @abstractmethod
    async def aclose(self) -> None: ...


class StateBackend(ABC):
    @abstractmethod
    async def get_vehicle(self, *, min_version: int = 0) -> VehicleState:
        """Snapshot of current vehicle state with version >= `min_version`."""

    @abstractmethod
    async def get_user(self, user_id: UserId) -> UserProfile: ...

    @abstractmethod
    async def get_session(self, session_id: str) -> SessionState: ...

    @abstractmethod
    async def subscribe(
        self, *, kinds: list[StateEventKind] | None = None
    ) -> StateSubscription:
        """Subscribe to state events. `kinds=None` means subscribe to everything."""

    @abstractmethod
    async def aclose(self) -> None: ...

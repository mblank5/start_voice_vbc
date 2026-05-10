"""Session management. One `Session` per ongoing user interaction.

A session owns:
- its SessionId
- a cursor into state-center for snapshot reads
- a list of in-flight turns (usually 0 or 1)
- a cancellation scope for barge-in

The harness creates a Session at VAD wake and tears it down on end-of-conversation.
"""

from __future__ import annotations

import anyio

from packages.contracts.common import SessionId, UserId, new_id
from packages.contracts.state_schema import SessionState
from packages.core import StateBackend, Transport


class Session:
    __slots__ = ("_cancel_scope", "id", "state", "transport", "user_id")

    def __init__(
        self,
        *,
        id: SessionId,
        user_id: UserId,
        transport: Transport,
        state: StateBackend,
    ) -> None:
        self.id = id
        self.user_id = user_id
        self.transport = transport
        self.state = state
        self._cancel_scope: anyio.CancelScope | None = None

    @classmethod
    def start(cls, user_id: UserId, transport: Transport, state: StateBackend) -> "Session":
        return cls(
            id=SessionId(new_id("sess")),
            user_id=user_id,
            transport=transport,
            state=state,
        )

    async def fetch_state(self) -> SessionState:
        return await self.state.get_session(self.id)

    def barge_in(self) -> None:
        """Cancel any in-flight turn (user started speaking over TTS)."""
        if self._cancel_scope is not None:
            self._cancel_scope.cancel()

    def bind_cancel(self, scope: anyio.CancelScope) -> None:
        self._cancel_scope = scope

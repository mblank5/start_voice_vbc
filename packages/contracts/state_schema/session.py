"""Session state. Co-owned: created on edge at wake-up, propagated to cloud, updated by both."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import EpochMs, SessionId, TurnId, UserId


class SessionState(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    session_id: SessionId
    user_id: UserId
    started_at: EpochMs
    last_activity_at: EpochMs
    turn_count: int = Field(ge=0)
    active_turn_id: TurnId | None = None
    # True while assistant is speaking; used for barge-in handling.
    tts_speaking: bool = False

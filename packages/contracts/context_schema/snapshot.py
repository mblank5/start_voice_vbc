"""Context snapshot. Immutable view fetched once per turn."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import EpochMs, SessionId, TurnId, UserId
from packages.contracts.context_schema.memory import MemoryRef
from packages.contracts.context_schema.persona import Persona


class ConversationTurn(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    turn_id: TurnId
    user_utterance: str
    assistant_reply: str
    completed_at: EpochMs


class ContextSnapshot(BaseModel):
    """Everything an agent needs to reason about this turn, minus live state and tool outputs."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    session_id: SessionId
    turn_id: TurnId
    user_id: UserId
    fetched_at: EpochMs

    persona: Persona
    recent_turns: list[ConversationTurn] = Field(
        default_factory=list,
        description="Ordered oldest→newest. Rolling window, default last 6.",
    )
    memories: list[MemoryRef] = Field(
        default_factory=list,
        description="Retrieved by memory-agent at turn start; top-k by salience.",
    )

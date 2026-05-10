"""Memory types.

- Long-term memory: stable facts about the user (preferences, relationships, attributes).
- Episodic memory: things that happened (events bound to time/place/participants).

Memory Agent owns storage; Context Center only carries `MemoryRef`s into the context snapshot
so we don't duplicate retrieval results on the wire.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import EpochMs, UserId


class MemoryKind(StrEnum):
    LONG_TERM = "long_term"
    EPISODIC = "episodic"


class MemoryRef(BaseModel):
    """Lightweight handle put into ContextSnapshot; fetch full content via memory-agent tools."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    kind: MemoryKind
    summary: str = Field(max_length=200, description="Short summary for LLM context.")
    salience: float = Field(ge=0, le=1, description="Ranker score at retrieval time.")


class LongTermMemory(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    user_id: UserId
    category: str = Field(description="e.g. 'preference', 'relationship', 'attribute'")
    key: str = Field(description="normalized key, e.g. 'music.favorite_genre'")
    value: Any
    confidence: float = Field(ge=0, le=1)
    source_trace_id: str | None = None
    created_at: EpochMs
    updated_at: EpochMs


class EpisodicMemory(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    user_id: UserId
    summary: str = Field(max_length=500)
    happened_at: EpochMs
    location: str | None = None
    participants: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    source_trace_id: str | None = None

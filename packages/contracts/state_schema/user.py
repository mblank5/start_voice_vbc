"""User profile. Cloud-owned. Edge reads only."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from packages.contracts.common import EpochMs, UserId


class UserProfile(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    user_id: UserId
    display_name: str
    updated_at: EpochMs

    # Persona — user-configurable; used by System Agent composer.
    persona_id: str = Field(default="default", description="id into persona registry.")
    preferred_reply_length: str = Field(
        default="balanced",
        description="terse | balanced | verbose",
    )
    preferred_language: str = Field(default="zh-CN")

    # Coarse profile fields. Fine-grained long-term memory lives in memory-agent's store.
    age_range: str | None = None
    address_home: str | None = None
    address_work: str | None = None

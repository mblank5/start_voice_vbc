"""Assistant persona. User-configurable; selected by `UserProfile.persona_id`."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class Persona(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(description="stable slug, e.g. 'default', 'sunny', 'calm', 'geek'")
    display_name: str
    # Short natural-language description injected into System Agent composer prompt.
    # Keep under 80 tokens — the composer budget is tight.
    style_prompt: str = Field(max_length=500)
    # Tunables the composer may consult explicitly.
    humor_level: float = Field(ge=0, le=1, default=0.3)
    formality_level: float = Field(ge=0, le=1, default=0.5)
    verbosity: str = Field(default="balanced", description="terse | balanced | verbose")

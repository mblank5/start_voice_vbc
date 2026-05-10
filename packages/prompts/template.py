"""Prompt template and eval declarations. Pure data."""

from __future__ import annotations

import hashlib

from pydantic import BaseModel, ConfigDict, Field


class PromptInput(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    type: str = Field(description="Python-ish type annotation, e.g. 'str', 'list[str]'")
    description: str | None = None


class PromptEval(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    dataset: str = Field(description="Path relative to repo root; jsonl of cases.")
    metric: str = Field(description="Metric name; must resolve in eval_runner.METRICS.")
    threshold: float = Field(ge=0, le=1)


class PromptTemplate(BaseModel):
    """Loaded from YAML. Immutable once loaded."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    version: str
    model: str
    description: str = ""
    inputs: list[PromptInput]
    template: str
    evals: list[PromptEval] = Field(min_length=1, description="At least one eval required.")

    @property
    def fqid(self) -> str:
        return f"{self.id}@{self.version}"

    @property
    def content_hash(self) -> str:
        """SHA-256 of the rendered content. Used to detect accidental edits to a locked version."""
        h = hashlib.sha256()
        h.update(self.id.encode())
        h.update(self.version.encode())
        h.update(self.template.encode())
        for inp in self.inputs:
            h.update(inp.name.encode())
            h.update(inp.type.encode())
        return h.hexdigest()[:16]

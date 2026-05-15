"""LLM client abstraction. Agents and harness depend on this; concrete impls are injected.

Two bindings:
- `OpenAILLMClient` — production; uses openai SDK.
- `MockLLMClient` — sandbox; rule-based or scripted responses.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class LLMClient(ABC):
    """Minimal async LLM interface. Implementations are stateless and reusable."""

    @abstractmethod
    async def chat(self, messages: list[dict], **kwargs: object) -> str:
        """Send a chat completion request; return the assistant message content as a string.

        `messages` follows the OpenAI chat format: [{"role": ..., "content": ...}].
        """

    async def aclose(self) -> None:  # noqa: B027 - intentional empty default; override is optional
        """Release resources. Default is no-op."""

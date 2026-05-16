"""LLM client abstraction. Agents and harness depend on this; concrete impls are injected.

Two bindings:
- `LongCatClient` — production；OpenAI 兼容流式接口。
- `MockLLMClient` — sandbox；规则驱动，stream 退化到一次 yield。

接口最小：
- `chat(messages, **kw)` 一次返回完整字符串
- `stream_chat(messages, **kw)` 异步生成器，逐 token 产出文本片段（用于 composer + TTS 早播）
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator


class LLMClient(ABC):
    """最小异步 LLM 接口。实现必须无状态、可重用。"""

    @abstractmethod
    async def chat(self, messages: list[dict], **kwargs: object) -> str:
        """Send a chat completion request; return the full assistant message content as string."""

    async def stream_chat(
        self, messages: list[dict], **kwargs: object
    ) -> AsyncIterator[str]:
        """流式 chat completion，逐片段 yield 字符串。

        默认实现退化到 chat() 单次返回，让没实现流式的子类仍然可用 ——
        生产 LongCatClient 会真流式，Mock 会按整段一次性 yield。
        """
        full = await self.chat(messages, **kwargs)
        yield full

    async def aclose(self) -> None:  # noqa: B027 - intentional empty default; override is optional
        """Release resources. Default is no-op."""

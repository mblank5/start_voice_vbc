"""System Agent composer. Takes observations from domain agents and produces a final reply.

For MVP: uses LLM client (mock) in composer mode, or falls back to simple concatenation.
支持非流式 compose() 和流式 stream_compose()，后者让 TTS 边收边合成。
"""

from __future__ import annotations

from collections.abc import AsyncIterator

import structlog

from packages.contracts.agent_protocol import AgentResponse, ResponseStatus
from packages.core.llm_client import LLMClient

_log = structlog.get_logger(__name__)


class Composer:
    """Composes final user-facing reply from domain agent observations."""

    __slots__ = ("_llm",)

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    @staticmethod
    def _summaries(responses: list[AgentResponse]) -> tuple[list[str], str | None]:
        """提取 summary 列表 + 提前返回的 clarification（若有）。

        返回 (summaries, clarification_or_None)。
        clarification 非 None 时调用方应直接返回它，不走 LLM。
        """
        for resp in responses:
            if resp.status == ResponseStatus.CLARIFICATION_NEEDED:
                question = resp.clarification_question or resp.result.get("summary", "")
                if question:
                    return [], question

        summaries: list[str] = []
        for resp in responses:
            summary = resp.result.get("summary", "")
            if summary:
                summaries.append(summary)
        return summaries, None

    @staticmethod
    def _build_messages(observations_text: str, user_utterance: str) -> list[dict]:
        return [
            {
                "role": "system",
                "content": "合成最终回复。根据以下观测结果，生成一句自然的中文车载语音助手回复。",
            },
            {
                "role": "user",
                "content": f"用户说：{user_utterance}\n观测结果：{observations_text}",
            },
        ]

    async def compose(self, responses: list[AgentResponse], user_utterance: str) -> str:
        """Compose a natural Chinese reply from agent responses (non-streaming)."""
        summaries, clarification = self._summaries(responses)
        if clarification is not None:
            return clarification
        if not summaries:
            return "抱歉，我没有找到相关信息，请再说一次。"

        observations_text = "；".join(summaries)
        messages = self._build_messages(observations_text, user_utterance)
        return await self._llm.chat(messages)

    async def stream_compose(
        self, responses: list[AgentResponse], user_utterance: str
    ) -> AsyncIterator[str]:
        """流式版本：逐片段 yield 文本，用于 TTS 边收边合成。

        若是澄清/无观测的情况，依然一次性 yield —— 这些场景没有"边收边播"的价值。
        """
        summaries, clarification = self._summaries(responses)
        if clarification is not None:
            yield clarification
            return
        if not summaries:
            yield "抱歉，我没有找到相关信息，请再说一次。"
            return

        observations_text = "；".join(summaries)
        messages = self._build_messages(observations_text, user_utterance)
        async for piece in self._llm.stream_chat(messages):
            if piece:
                yield piece

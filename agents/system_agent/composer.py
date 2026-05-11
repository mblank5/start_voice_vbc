"""System Agent composer. Takes observations from domain agents and produces a final reply.

For MVP: uses LLM client (mock) in composer mode, or falls back to simple concatenation.
"""

from __future__ import annotations

import structlog

from packages.contracts.agent_protocol import AgentResponse, ResponseStatus
from packages.core.llm_client import LLMClient

_log = structlog.get_logger(__name__)


class Composer:
    """Composes final user-facing reply from domain agent observations."""

    __slots__ = ("_llm",)

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    async def compose(self, responses: list[AgentResponse], user_utterance: str) -> str:
        """Compose a natural Chinese reply from agent responses.

        For MVP: if any agent returned CLARIFICATION_NEEDED, surface that directly.
        Otherwise, summarize observations via LLM (mock) in compose mode.
        """
        # Check for clarification needed first.
        for resp in responses:
            if resp.status == ResponseStatus.CLARIFICATION_NEEDED:
                question = resp.clarification_question or resp.result.get("summary", "")
                if question:
                    return question

        # Gather summaries from all OK responses.
        summaries: list[str] = []
        for resp in responses:
            summary = resp.result.get("summary", "")
            if summary:
                summaries.append(summary)

        if not summaries:
            return "抱歉，我没有找到相关信息，请再说一次。"

        # Use LLM in compose mode.
        observations_text = "；".join(summaries)
        messages = [
            {
                "role": "system",
                "content": "合成最终回复。根据以下观测结果，生成一句自然的中文车载语音助手回复。",
            },
            {
                "role": "user",
                "content": f"用户说：{user_utterance}\n观测结果：{observations_text}",
            },
        ]

        reply = await self._llm.chat(messages)
        return reply

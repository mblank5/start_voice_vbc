"""LLM 流式输出 + composer 流式 compose 测试。

Mock LLM 的 stream_chat 是默认实现（一次 yield 全部）；
LongCat real-LLM stream 测试在有 LONGCAT_API_KEY 时才跑。
"""

from __future__ import annotations

import os

import pytest

from packages.contracts.agent_protocol import AgentResponse, ResponseStatus
from packages.contracts.common import RequestId, TraceId, new_id, now_ms
from sandbox.mock_llm import MockLLMClient


@pytest.mark.asyncio
async def test_mock_stream_chat_yields_full_content():
    """MockLLM 的 stream_chat（默认实现）应该 yield 出和 chat() 等价的内容。"""
    llm = MockLLMClient()
    messages = [{"role": "user", "content": "导航去天安门"}]
    pieces: list[str] = []
    async for piece in llm.stream_chat(messages):
        pieces.append(piece)
    assert pieces, "至少 yield 一次"
    full = "".join(pieces)
    # 确认是 plan 模式输出（含 thought/actions JSON）
    assert "thought" in full
    assert "actions" in full


@pytest.mark.asyncio
async def test_mock_stream_chat_consistent_with_chat():
    """stream_chat 拼出来的字符串 == chat 一次返回的字符串（默认实现保证）。"""
    llm = MockLLMClient()
    messages = [{"role": "user", "content": "关窗"}]
    full_chat = await llm.chat(messages)
    pieces: list[str] = []
    async for piece in llm.stream_chat(messages):
        pieces.append(piece)
    assert "".join(pieces) == full_chat


@pytest.mark.asyncio
async def test_composer_stream_compose_clarification_short_circuits():
    """澄清场景：直接 yield 一次 question，不走 LLM。"""
    from agents.system_agent.composer import Composer

    llm = MockLLMClient()
    composer = Composer(llm)

    responses = [
        AgentResponse(
            request_id=RequestId(new_id("req")),
            trace_id=TraceId(new_id("tr")),
            status=ResponseStatus.CLARIFICATION_NEEDED,
            clarification_question="您要哪扇窗？",
            result={"summary": "您要哪扇窗？"},
            completed_at=now_ms(),
        )
    ]
    pieces: list[str] = []
    async for piece in composer.stream_compose(responses, "开窗"):
        pieces.append(piece)
    assert "".join(pieces) == "您要哪扇窗？"


@pytest.mark.asyncio
async def test_composer_stream_compose_yields_text():
    """正常路径：composer 流式 yield 出 LLM 合成的文本。"""
    from agents.system_agent.composer import Composer

    llm = MockLLMClient()
    composer = Composer(llm)

    responses = [
        AgentResponse(
            request_id=RequestId(new_id("req")),
            trace_id=TraceId(new_id("tr")),
            status=ResponseStatus.OK,
            result={"summary": "已为您找到天安门，距离 5 公里"},
            completed_at=now_ms(),
        )
    ]
    pieces: list[str] = []
    async for piece in composer.stream_compose(responses, "导航去天安门"):
        pieces.append(piece)
    assembled = "".join(pieces)
    assert assembled
    # Mock 的 compose mode 命中"天安门"分支
    assert "天安门" in assembled


@pytest.mark.skipif(
    not os.environ.get("LONGCAT_API_KEY"),
    reason="LONGCAT_API_KEY 未配置，跳过真实流式测试",
)
@pytest.mark.asyncio
async def test_longcat_stream_real():
    """真实 LongCat 流式：验证能拿到多个 chunk。"""
    from packages.core.llm_clients.longcat import LongCatClient

    client = LongCatClient()
    try:
        messages = [{"role": "user", "content": "用一句话介绍天安门"}]
        pieces: list[str] = []
        async for piece in client.stream_chat(messages, max_tokens=80):
            pieces.append(piece)
        full = "".join(pieces)
        assert pieces, "应至少 yield 一次"
        assert full, "拼接后非空"
        assert "天安" in full or len(full) > 5
    finally:
        await client.aclose()

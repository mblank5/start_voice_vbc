"""真实 LLM（LongCat）端到端集成测试。

默认 skip —— 只有 `LONGCAT_API_KEY` 被设置时才跑，避免 CI 跑不起。
开发者在本地跑 `LONGCAT_API_KEY=xxx pytest sandbox/tests/test_real_llm_longcat.py`
时用来验证架构在真实 LLM 下仍然可用。

这套测试证明的事：
- Transport-agnostic + LLM-agnostic 不是口号，真实替换 Mock → Real 是 0 行业务代码改动。
- Planner 的 JSON 解析对真实 LLM 的实际输出鲁棒（含代码块 / 前言等常见瑕疵）。
"""

from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.skipif(
    not os.environ.get("LONGCAT_API_KEY"),
    reason="LONGCAT_API_KEY 未设置，跳过真实 LLM 集成测试",
)


@pytest.mark.asyncio
async def test_longcat_client_basic_chat() -> None:
    """LongCat client 裸调用能工作。"""
    from packages.core.llm_clients import LongCatClient

    client = LongCatClient()
    try:
        reply = await client.chat(
            [{"role": "user", "content": "用一个字回复：好"}],
            max_tokens=20,
        )
        assert reply
        assert isinstance(reply, str)
    finally:
        await client.aclose()


@pytest.mark.asyncio
async def test_nav_e2e_with_real_llm() -> None:
    """导航场景跑通真实 LLM 规划 + 合成。

    不 hard-code 回复文本 —— 真实 LLM 输出多样；只验证：
    - 调用成功（status=OK）
    - find_poi tool 真的被触发（说明 planner JSON 解析成功 + 分派到 nav agent）
    - 回复里含"天安门"（说明 composer 用上了观测结果）
    """
    from agents.nav_agent.agent import NavAgent
    from agents.system_agent.agent import SystemAgent
    from packages.contracts.agent_protocol import (
        AgentRequest,
        ResponseStatus,
    )
    from packages.contracts.agent_protocol import (
        Budget as MsgBudget,
    )
    from packages.contracts.common import (
        AgentId,
        RequestId,
        SessionId,
        SpanId,
        ToolId,
        TraceId,
        TurnId,
        new_id,
        now_ms,
    )
    from packages.core.agent_base import AgentContext
    from packages.core.inproc_transport import InProcTransport
    from packages.core.llm_clients import LongCatClient
    from packages.core.tool_base import ToolContext
    from sandbox.mock_state import MockStateBackend
    from sandbox.scenario import InitialState
    from sandbox.tool_executor import build_tool_executor
    from tools.nav_tools.find_poi_mock import FindPoiTool

    # 最小初始状态（D 档、速度 30）。
    initial_state = InitialState(
        vehicle={"gear": "D", "location": {"speed_kmh": 30}},
        user={"user_id": "u_test"},
    )
    state = MockStateBackend(initial_state)

    tools = {ToolId("nav.find_poi"): FindPoiTool()}
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    called_tools: list[str] = []
    inner_executor = build_tool_executor(tools, tool_ctx)  # type: ignore[arg-type]

    async def exec_wrap(call):
        called_tools.append(str(call.tool_id))
        return await inner_executor(call)

    agent_registry: dict = {}
    transport = InProcTransport(agent_registry, exec_wrap)  # type: ignore[arg-type]

    llm = LongCatClient()
    try:
        agent_ctx = AgentContext(transport=transport, state=state)
        agent_registry[NavAgent.AGENT_ID] = NavAgent(agent_ctx)
        system_agent = SystemAgent(agent_ctx, llm=llm)

        request = AgentRequest(
            request_id=RequestId(new_id("req")),
            trace_id=TraceId(new_id("tr")),
            parent_span_id=SpanId(new_id("sp")),
            session_id=SessionId(new_id("sess")),
            turn_id=TurnId(new_id("turn")),
            target_agent=AgentId("system"),
            utterance="导航去天安门",
            context_ref="test",
            state_version=1,
            budget=MsgBudget(wall_ms=30000),
            created_at=now_ms(),
        )

        response = await system_agent.plan_and_compose(request)
    finally:
        await llm.aclose()

    assert response.status == ResponseStatus.OK, (
        f"real LLM run failed: {response.error_message}"
    )
    reply = response.result.get("reply", "")

    # Planner 的 JSON 解析成功 → nav 被路由到 → find_poi 被调。
    assert "nav.find_poi" in called_tools, (
        f"planner 没有路由到 nav agent 或 nav agent 没调 tool；called={called_tools}; reply={reply!r}"
    )

    # Composer 有观测结果拿出来用 → 回复里含 POI 名。
    assert "天安门" in reply, f"composer 没有引用观测结果；reply={reply!r}"

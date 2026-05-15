"""MVP end-to-end test. Verifies the full ReAct loop in sandbox mode.

Core flow: user says "导航去天安门" → System Agent plans → Nav Agent resolves POI
via mock tool → System Agent composes reply → reply contains "天安门".
"""

from __future__ import annotations

import pathlib

import pytest
import yaml

from agents.nav_agent.agent import NavAgent
from agents.system_agent.agent import SystemAgent
from packages.contracts.agent_protocol import AgentRequest
from packages.contracts.agent_protocol import Budget as MsgBudget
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
from packages.core.tool_base import ToolContext
from sandbox.mock_llm import MockLLMClient
from sandbox.mock_state import MockStateBackend
from sandbox.scenario import Scenario
from sandbox.tool_executor import build_tool_executor
from tools.nav_tools.find_poi_mock import FindPoiTool


@pytest.fixture
def nav_scenario() -> Scenario:
    """Load the nav_complex_multi_turn scenario."""
    path = pathlib.Path("sandbox/scenarios/nav_complex_multi_turn.yaml")
    data = yaml.safe_load(path.read_text())
    return Scenario.model_validate(data)


@pytest.fixture
def tiananmen_scenario() -> Scenario:
    """Load the simple tiananmen navigation scenario."""
    path = pathlib.Path("sandbox/scenarios/nav_simple_tiananmen.yaml")
    data = yaml.safe_load(path.read_text())
    return Scenario.model_validate(data)


async def _build_runtime(scenario: Scenario):
    """Build the full runtime stack for a scenario."""
    state = MockStateBackend(scenario.initial_state)

    tools = {ToolId("nav.find_poi"): FindPoiTool()}
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    tool_executor = build_tool_executor(tools, tool_ctx)

    agent_registry: dict[AgentId, object] = {}
    transport = InProcTransport(agent_registry, tool_executor)

    llm = MockLLMClient()
    agent_ctx = AgentContext(transport=transport, state=state)
    nav_agent = NavAgent(agent_ctx)
    system_agent = SystemAgent(agent_ctx, llm=llm)

    agent_registry[NavAgent.AGENT_ID] = nav_agent

    return system_agent


def _make_request(utterance: str) -> AgentRequest:
    return AgentRequest(
        request_id=RequestId(new_id("req")),
        trace_id=TraceId(new_id("trace")),
        parent_span_id=SpanId(new_id("span")),
        session_id=SessionId(new_id("sess")),
        turn_id=TurnId(new_id("turn")),
        target_agent=AgentId("system"),
        utterance=utterance,
        context_ref="test_ctx",
        state_version=1,
        budget=MsgBudget(wall_ms=5000),
        created_at=now_ms(),
    )


@pytest.mark.asyncio
async def test_tiananmen_e2e(tiananmen_scenario: Scenario) -> None:
    """Core MVP test: '导航去天安门' → reply contains '天安门'."""
    system_agent = await _build_runtime(tiananmen_scenario)

    request = _make_request("导航去天安门")
    response = await system_agent.plan_and_compose(request)

    reply = response.result.get("reply", "")
    assert "天安门" in reply, f"Expected '天安门' in reply, got: {reply}"
    assert response.status.value == "ok"


@pytest.mark.asyncio
async def test_nav_complex_turn1(nav_scenario: Scenario) -> None:
    """Load nav_complex_multi_turn, run turn 1, verify reply mentions navigation or clarification."""
    system_agent = await _build_runtime(nav_scenario)

    turn = nav_scenario.turns[0]
    request = _make_request(turn.utterance)
    response = await system_agent.plan_and_compose(request)

    reply = response.result.get("reply", "")
    # The response should contain navigation-related content or clarification.
    assert reply, "Reply should not be empty"
    # Turn 1 utterance is about picking up a child + going to airport — agent should respond.
    assert any(
        kw in reply for kw in ("学校", "接", "机场", "哪", "导航", "找到", "请问", "处理")
    ), f"Reply should be navigation-related, got: {reply}"


@pytest.mark.asyncio
async def test_mock_llm_nav_routing() -> None:
    """Test that MockLLMClient correctly routes navigation intent."""
    llm = MockLLMClient()
    import orjson

    resp = await llm.chat([
        {"role": "system", "content": "你是规划器"},
        {"role": "user", "content": "用户刚刚说了：导航去天安门"},
    ])
    data = orjson.loads(resp)
    assert data["actions"][0]["agent"] == "nav"


@pytest.mark.asyncio
async def test_mock_llm_composer_mode() -> None:
    """Test composer mode detection and response."""
    llm = MockLLMClient()

    resp = await llm.chat([
        {"role": "system", "content": "合成最终回复。根据以下观测结果，生成回复。"},
        {"role": "user", "content": "观测结果：已找到天安门"},
    ])
    assert "天安门" in resp

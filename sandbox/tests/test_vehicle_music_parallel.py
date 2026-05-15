"""End-to-end tests for vehicle + music agents and parallel multi-intent dispatch.

Covers:
- VehicleAgent active clarification ("开窗" alone).
- VehicleAgent happy path with specific window ("开前左窗").
- VehicleAgent safety refusal (trunk while moving).
- MusicAgent search-and-play.
- SystemAgent parallel fan-out on a multi-intent utterance.
"""

from __future__ import annotations

import pathlib

import pytest
import yaml

from agents.music_agent.agent import MusicAgent
from agents.nav_agent.agent import NavAgent
from agents.system_agent.agent import SystemAgent
from agents.vehicle_agent.agent import VehicleAgent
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
from packages.core.tool_base import ToolContext
from sandbox.mock_llm import MockLLMClient
from sandbox.mock_state import MockStateBackend
from sandbox.scenario import Scenario
from sandbox.tool_executor import build_tool_executor
from tools.music_tools.player_next_mock import PlayerNextTool
from tools.music_tools.player_pause_mock import PlayerPauseTool
from tools.music_tools.player_play_mock import PlayerPlayTool
from tools.music_tools.search_tracks_mock import SearchTracksTool
from tools.nav_tools.find_poi_mock import FindPoiTool
from tools.vehicle_tools.door_lock_mock import DoorLockTool
from tools.vehicle_tools.hvac_set_mock import HvacSetTool
from tools.vehicle_tools.window_set_mock import WindowSetTool


def _load_scenario(name: str) -> Scenario:
    path = pathlib.Path("sandbox/scenarios") / name
    data = yaml.safe_load(path.read_text())
    return Scenario.model_validate(data)


def _build_full_runtime(scenario: Scenario):
    """Build a full runtime with all agents/tools wired up. Returns (system_agent, trackers)."""
    state = MockStateBackend(scenario.initial_state)

    tools = {
        ToolId("nav.find_poi"): FindPoiTool(),
        ToolId("vehicle.window_set"): WindowSetTool(),
        ToolId("vehicle.hvac_set"): HvacSetTool(),
        ToolId("vehicle.door_lock"): DoorLockTool(),
        ToolId("music.player_play"): PlayerPlayTool(),
        ToolId("music.player_pause"): PlayerPauseTool(),
        ToolId("music.player_next"): PlayerNextTool(),
        ToolId("music.search_tracks"): SearchTracksTool(),
    }
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    inner_executor = build_tool_executor(tools, tool_ctx)

    called: list[str] = []

    async def tracking_executor(call):
        called.append(str(call.tool_id))
        return await inner_executor(call)

    agent_registry: dict[AgentId, object] = {}
    transport = InProcTransport(agent_registry, tracking_executor)  # type: ignore[arg-type]

    llm = MockLLMClient()
    agent_ctx = AgentContext(transport=transport, state=state)
    nav_agent = NavAgent(agent_ctx)
    vehicle_agent = VehicleAgent(agent_ctx)
    music_agent = MusicAgent(agent_ctx)
    system_agent = SystemAgent(agent_ctx, llm=llm)

    agent_registry[NavAgent.AGENT_ID] = nav_agent
    agent_registry[VehicleAgent.AGENT_ID] = vehicle_agent
    agent_registry[MusicAgent.AGENT_ID] = music_agent

    return system_agent, called, state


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


def _minimal_scenario(speed_kmh: float = 0.0) -> Scenario:
    data = {
        "slug": "unit_test_scenario",
        "description": "unit test",
        "seed": 0,
        "initial_state": {
            "vehicle": {
                "gear": "D" if speed_kmh > 0 else "P",
                "location": {
                    "lat": 39.9,
                    "lng": 116.4,
                    "heading_deg": 0,
                    "speed_kmh": speed_kmh,
                },
                "battery_pct": 80,
                "range_km": 400,
            },
            "user": {"user_id": "u_test"},
            "tool_payloads": {},
        },
        "turns": [{"utterance": "placeholder"}],
        "events": [],
        "final_assertions": [],
    }
    return Scenario.model_validate(data)


def _direct_agent_request(utterance: str) -> AgentRequest:
    """Build an AgentRequest targeting the vehicle/music agent directly (not system)."""
    return AgentRequest(
        request_id=RequestId(new_id("req")),
        trace_id=TraceId(new_id("trace")),
        parent_span_id=SpanId(new_id("span")),
        session_id=SessionId(new_id("sess")),
        turn_id=TurnId(new_id("turn")),
        target_agent=AgentId("vehicle"),
        utterance=utterance,
        context_ref="test_ctx",
        state_version=1,
        budget=MsgBudget(wall_ms=2000),
        created_at=now_ms(),
    )


@pytest.mark.asyncio
async def test_vehicle_agent_asks_clarification() -> None:
    """VehicleAgent: '开窗' alone must trigger CLARIFICATION_NEEDED asking which window."""
    scenario = _minimal_scenario(speed_kmh=0)
    _, _, state = _build_full_runtime(scenario)

    # Build an agent directly (no system agent needed).
    tools = {ToolId("vehicle.window_set"): WindowSetTool()}
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    executor = build_tool_executor(tools, tool_ctx)
    agent_registry: dict[AgentId, object] = {}
    transport = InProcTransport(agent_registry, executor)  # type: ignore[arg-type]
    agent_ctx = AgentContext(transport=transport, state=state)
    vehicle_agent = VehicleAgent(agent_ctx)

    request = _direct_agent_request("开窗")
    response = await vehicle_agent.handle_request(request)

    assert response.status == ResponseStatus.CLARIFICATION_NEEDED
    assert response.clarification_question is not None
    assert "哪扇" in response.clarification_question


@pytest.mark.asyncio
async def test_vehicle_agent_handles_specific_window() -> None:
    """VehicleAgent: '开前左窗' resolves to FL and dispatches window_set."""
    scenario = _minimal_scenario(speed_kmh=0)
    state = MockStateBackend(scenario.initial_state)

    tools = {ToolId("vehicle.window_set"): WindowSetTool()}
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    inner_exec = build_tool_executor(tools, tool_ctx)
    called: list[str] = []

    async def tracking_exec(call):
        called.append(str(call.tool_id))
        return await inner_exec(call)

    transport = InProcTransport({}, tracking_exec)  # type: ignore[arg-type]
    agent_ctx = AgentContext(transport=transport, state=state)
    vehicle_agent = VehicleAgent(agent_ctx)

    request = _direct_agent_request("开前左窗")
    response = await vehicle_agent.handle_request(request)

    assert response.status == ResponseStatus.OK
    assert "vehicle.window_set" in called
    assert "前左车窗" in response.result["summary"]


@pytest.mark.asyncio
async def test_music_agent_searches_and_plays() -> None:
    """MusicAgent: '放首轻音乐' runs search_tracks then player_play."""
    scenario = _minimal_scenario()
    state = MockStateBackend(scenario.initial_state)

    tools = {
        ToolId("music.search_tracks"): SearchTracksTool(),
        ToolId("music.player_play"): PlayerPlayTool(),
    }
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    inner_exec = build_tool_executor(tools, tool_ctx)
    called: list[str] = []

    async def tracking_exec(call):
        called.append(str(call.tool_id))
        return await inner_exec(call)

    transport = InProcTransport({}, tracking_exec)  # type: ignore[arg-type]
    agent_ctx = AgentContext(transport=transport, state=state)
    music_agent = MusicAgent(agent_ctx)

    request = AgentRequest(
        request_id=RequestId(new_id("req")),
        trace_id=TraceId(new_id("trace")),
        parent_span_id=SpanId(new_id("span")),
        session_id=SessionId(new_id("sess")),
        turn_id=TurnId(new_id("turn")),
        target_agent=AgentId("music"),
        utterance="放首轻音乐",
        context_ref="test",
        state_version=1,
        budget=MsgBudget(wall_ms=2000),
        created_at=now_ms(),
    )
    response = await music_agent.handle_request(request)

    assert response.status == ResponseStatus.OK
    assert "music.search_tracks" in called
    assert "music.player_play" in called
    assert "正在播放" in response.result["summary"]


@pytest.mark.asyncio
async def test_vehicle_safety_refuses_trunk_while_driving() -> None:
    """VehicleAgent: trunk request while moving fast must be REFUSED."""
    scenario = _minimal_scenario(speed_kmh=60)
    state = MockStateBackend(scenario.initial_state)

    tools = {ToolId("vehicle.door_lock"): DoorLockTool()}
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    inner_exec = build_tool_executor(tools, tool_ctx)
    called: list[str] = []

    async def tracking_exec(call):
        called.append(str(call.tool_id))
        return await inner_exec(call)

    transport = InProcTransport({}, tracking_exec)  # type: ignore[arg-type]
    agent_ctx = AgentContext(transport=transport, state=state)
    vehicle_agent = VehicleAgent(agent_ctx)

    request = _direct_agent_request("打开后备箱")
    response = await vehicle_agent.handle_request(request)

    assert response.status == ResponseStatus.REFUSED
    assert "行驶中" in response.result["summary"]
    assert called == []


@pytest.mark.asyncio
async def test_multi_intent_parallel_e2e() -> None:
    """Load multi_intent_parallel.yaml end-to-end: both tools must be invoked."""
    scenario = _load_scenario("multi_intent_parallel.yaml")
    system_agent, called, _ = _build_full_runtime(scenario)

    turn = scenario.turns[0]
    request = _make_request(turn.utterance)
    response = await system_agent.plan_and_compose(request)

    assert response.status == ResponseStatus.OK
    reply = response.result.get("reply", "")

    # Vehicle side fired.
    assert "vehicle.window_set" in called, f"window_set not called; tools={called}"
    # Music side fired.
    assert "music.search_tracks" in called, f"search_tracks not called; tools={called}"
    assert "music.player_play" in called, f"player_play not called; tools={called}"

    # Composite reply.
    assert "车窗" in reply, f"reply missing 车窗: {reply}"
    assert "播放" in reply, f"reply missing 播放: {reply}"


@pytest.mark.asyncio
async def test_vehicle_clarify_window_scenario_turn1() -> None:
    """Turn 1 of vehicle_clarify_window: must end in clarification, no tool fired."""
    scenario = _load_scenario("vehicle_clarify_window.yaml")
    system_agent, called, _ = _build_full_runtime(scenario)

    turn = scenario.turns[0]
    request = _make_request(turn.utterance)
    response = await system_agent.plan_and_compose(request)

    reply = response.result.get("reply", "")
    assert "哪扇" in reply, f"turn1 must be clarification, got: {reply}"
    assert "vehicle.window_set" not in called


@pytest.mark.asyncio
async def test_mock_llm_multi_intent_emits_two_actions() -> None:
    """MockLLMClient._plan should emit 2 actions for mixed vehicle+music utterance."""
    import orjson

    llm = MockLLMClient()
    raw = await llm.chat(
        [
            {"role": "system", "content": "你是规划器"},
            {"role": "user", "content": "用户刚刚说了：关窗然后放首轻音乐"},
        ]
    )
    plan = orjson.loads(raw)
    agents = [a["agent"] for a in plan["actions"]]
    assert "vehicle" in agents
    assert "music" in agents
    assert len(plan["actions"]) == 2

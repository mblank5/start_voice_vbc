"""Sandbox runtime. Runs a Scenario end-to-end using the InProc transport.

Usage:
    PYTHONPATH=. python3.12 -m sandbox.runtime \
        --scenario sandbox/scenarios/multi_intent_parallel.yaml

Wires:
- MockStateBackend (scenario initial_state)
- MockLLMClient (rule-based; multi-intent parallel plans)
- InProcTransport (in-process agent registry + tool executor)
- SystemAgent (planner + composer)
- NavAgent, VehicleAgent, MusicAgent
- All mock tools (nav + vehicle + music)

The runtime wraps the tool executor so that every ToolCall is recorded. It also records
each Domain Agent's last response status and the total wall-clock latency of each turn.
These signals feed the strengthened assertion engine (`TOOL_CALLED`, `STATUS_EQUALS`,
`LATENCY_BELOW`).
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
import time
from dataclasses import dataclass, field

import orjson
import structlog
import yaml

from agents.music_agent.agent import MusicAgent
from agents.nav_agent.agent import NavAgent
from agents.system_agent.agent import SystemAgent
from agents.vehicle_agent.agent import VehicleAgent
from packages.contracts.agent_protocol import AgentRequest, AgentResponse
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
from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core.agent_base import AgentContext
from packages.core.inproc_transport import InProcTransport
from packages.core.tool_base import BaseTool, ToolContext

from agents.manual_qa_agent.agent import ManualQaAgent
from agents.memory_agent.agent import MemoryAgent
from agents.music_agent.agent import MusicAgent
from agents.nav_agent.agent import NavAgent
from agents.system_agent.agent import SystemAgent
from agents.vehicle_agent.agent import VehicleAgent
from agents.wiki_agent.agent import WikiAgent
from sandbox.llm_factory import LLMKind, build_llm
from sandbox.mock_state import MockStateBackend
from sandbox.scenario import AssertionKind, Scenario, ScenarioAssertion
from sandbox.tool_executor import build_tool_executor
from tools.manual_tools.manual_search_mock import ManualSearchTool
from tools.memory_tools.ltm_query_mock import LtmQueryTool
from tools.memory_tools.ltm_upsert_mock import LtmUpsertTool
from tools.music_tools.player_next_mock import PlayerNextTool
from tools.music_tools.player_pause_mock import PlayerPauseTool
from tools.music_tools.player_play_mock import PlayerPlayTool
from tools.music_tools.search_tracks_mock import SearchTracksTool
from tools.nav_tools.find_poi_mock import FindPoiTool
from tools.vehicle_tools.door_lock_mock import DoorLockTool
from tools.vehicle_tools.hvac_set_mock import HvacSetTool
from tools.vehicle_tools.window_set_mock import WindowSetTool
from tools.wiki_tools.geo_search_mock import GeoSearchTool
from tools.wiki_tools.web_search_mock import WebSearchTool

_log = structlog.get_logger(__name__)


@dataclass(slots=True)
class RunTrackers:
    """Per-run tracking state used by the assertion engine."""

    called_tools: list[str] = field(default_factory=list)
    agent_statuses: dict[str, str] = field(default_factory=dict)
    last_turn_latency_ms: int = 0
    total_latency_ms: int = 0


def load(path: pathlib.Path) -> Scenario:
    data = yaml.safe_load(path.read_text())
    return Scenario.model_validate(data)


def _build_tools() -> dict[ToolId, BaseTool]:
    """Construct the full mock tool registry for sandbox runs."""
    return {
        ToolId("nav.find_poi"): FindPoiTool(),
        ToolId("vehicle.window_set"): WindowSetTool(),
        ToolId("vehicle.hvac_set"): HvacSetTool(),
        ToolId("vehicle.door_lock"): DoorLockTool(),
        ToolId("music.player_play"): PlayerPlayTool(),
        ToolId("music.player_pause"): PlayerPauseTool(),
        ToolId("music.player_next"): PlayerNextTool(),
        ToolId("music.search_tracks"): SearchTracksTool(),
        ToolId("wiki.web_search"): WebSearchTool(),
        ToolId("wiki.geo_search"): GeoSearchTool(),
        ToolId("memory.ltm_query"): LtmQueryTool(),
        ToolId("memory.ltm_upsert"): LtmUpsertTool(),
        ToolId("manual.manual_search"): ManualSearchTool(),
    }


def _wrap_tool_executor(inner, trackers: RunTrackers):
    """Wrap the low-level tool executor so every ToolCall is recorded."""

    async def wrapped(call: ToolCall) -> ToolResult:
        trackers.called_tools.append(str(call.tool_id))
        return await inner(call)

    return wrapped


def _wrap_agent_handler(agent, agent_name: str, trackers: RunTrackers):
    """Monkey-patch an agent's handle_request to record the last response status."""
    original = agent.handle_request

    async def wrapped(request: AgentRequest) -> AgentResponse:
        resp = await original(request)
        trackers.agent_statuses[agent_name] = resp.status.value
        return resp

    agent.handle_request = wrapped  # type: ignore[assignment]
    return agent


async def run(scenario: Scenario, dry_run: bool, llm_kind: LLMKind = "auto") -> int:
    if dry_run:
        print(
            orjson.dumps(
                {
                    "slug": scenario.slug,
                    "turns": len(scenario.turns),
                    "events": len(scenario.events),
                    "final_assertions": len(scenario.final_assertions),
                    "status": "dry_run_ok",
                },
                option=orjson.OPT_INDENT_2,
            ).decode()
        )
        return 0

    trackers = RunTrackers()

    # 1. Build MockStateBackend.
    state = MockStateBackend(scenario.initial_state)

    # 2. Build mock tool instances.
    tools = _build_tools()

    # 3. Build tool context.
    tool_ctx = ToolContext(
        state=state,
        emit_event=lambda **kw: None,
    )

    # 4. Build tool executor + wrap for call tracking.
    inner_executor = build_tool_executor(tools, tool_ctx)
    tool_executor = _wrap_tool_executor(inner_executor, trackers)

    # 5. Build InProcTransport — agents added after construction.
    agent_registry: dict[AgentId, object] = {}
    transport = InProcTransport(agent_registry, tool_executor)  # type: ignore[arg-type]

    # 6. Build LLM client — Mock or 真实 LongCat，取决于 kind + env。
    llm = build_llm(llm_kind)

    # 7. Build agents + wrap handlers for status tracking.
    agent_ctx = AgentContext(transport=transport, state=state)
    nav_agent = _wrap_agent_handler(NavAgent(agent_ctx), "nav", trackers)
    vehicle_agent = _wrap_agent_handler(VehicleAgent(agent_ctx), "vehicle", trackers)
    music_agent = _wrap_agent_handler(MusicAgent(agent_ctx), "music", trackers)
    wiki_agent = _wrap_agent_handler(WikiAgent(agent_ctx), "wiki", trackers)
    memory_agent = _wrap_agent_handler(MemoryAgent(agent_ctx), "memory", trackers)
    manual_qa_agent = _wrap_agent_handler(ManualQaAgent(agent_ctx), "manual_qa", trackers)
    system_agent = SystemAgent(agent_ctx, llm=llm)

    agent_registry[NavAgent.AGENT_ID] = nav_agent  # type: ignore[index]
    agent_registry[VehicleAgent.AGENT_ID] = vehicle_agent  # type: ignore[index]
    agent_registry[MusicAgent.AGENT_ID] = music_agent  # type: ignore[index]
    agent_registry[WikiAgent.AGENT_ID] = wiki_agent  # type: ignore[index]
    agent_registry[MemoryAgent.AGENT_ID] = memory_agent  # type: ignore[index]
    agent_registry[ManualQaAgent.AGENT_ID] = manual_qa_agent  # type: ignore[index]

    # 8. Run turns.
    session_id = SessionId(new_id("sess"))
    trace_id = TraceId(new_id("trace"))
    assertion_failures: list[str] = []

    for i, turn in enumerate(scenario.turns):
        turn_id = TurnId(new_id("turn"))
        print(f"\n{'=' * 60}")
        print(f"Turn {i + 1}: {turn.utterance}")
        print(f"{'=' * 60}")

        # Reset per-turn tracking state.
        trackers.called_tools = []
        trackers.agent_statuses = {}

        request = AgentRequest(
            request_id=RequestId(new_id("req")),
            trace_id=trace_id,
            parent_span_id=SpanId(new_id("span")),
            session_id=session_id,
            turn_id=turn_id,
            target_agent=AgentId("system"),
            utterance=turn.utterance,
            context_ref="sandbox_ctx",
            state_version=1,
            budget=MsgBudget(wall_ms=3000),
            created_at=now_ms(),
        )

        t0 = time.monotonic_ns()
        response = await system_agent.plan_and_compose(request)
        t1 = time.monotonic_ns()
        trackers.last_turn_latency_ms = (t1 - t0) // 1_000_000
        trackers.total_latency_ms += trackers.last_turn_latency_ms

        reply = response.result.get("reply", response.result.get("summary", ""))

        print(f"  Status: {response.status.value}")
        print(f"  Reply: {reply}")
        print(f"  Tools called: {trackers.called_tools}")
        print(f"  Agent statuses: {trackers.agent_statuses}")
        print(f"  Turn latency: {trackers.last_turn_latency_ms} ms")

        for assertion in turn.assertions:
            ok = _check_assertion(assertion, reply, response, trackers)
            if not ok:
                msg = (
                    f"Turn {i + 1} assertion FAILED: {assertion.kind.value} "
                    f"target={assertion.target} value={assertion.value}"
                )
                assertion_failures.append(msg)
                print(f"  FAIL {msg}")
            else:
                print(
                    f"  PASS {assertion.kind.value} "
                    f"(target={assertion.target}, value={assertion.value})"
                )

    # 9. Final assertions.
    print(f"\n{'=' * 60}")
    print("Final assertions:")
    for assertion in scenario.final_assertions:
        ok = _check_final_assertion(assertion, trackers)
        if not ok:
            msg = (
                f"Final assertion FAILED: {assertion.kind.value} "
                f"target={assertion.target} value={assertion.value}"
            )
            assertion_failures.append(msg)
            print(f"  FAIL {msg}")
        else:
            print(f"  PASS {assertion.kind.value}")

    if assertion_failures:
        print(f"\n{'=' * 60}")
        print(f"FAILURES ({len(assertion_failures)}):")
        for f in assertion_failures:
            print(f"  - {f}")
        return 1

    print(f"\n{'=' * 60}")
    print("All assertions passed!")
    return 0


def _check_assertion(
    assertion: ScenarioAssertion,
    reply: str,
    response: AgentResponse,
    trackers: RunTrackers,
) -> bool:
    """Per-turn assertion check."""
    if assertion.kind == AssertionKind.REPLY_CONTAINS:
        return assertion.value in reply if assertion.value else True

    if assertion.kind == AssertionKind.REPLY_REGEX:
        return bool(re.search(assertion.value, reply)) if assertion.value else True

    if assertion.kind == AssertionKind.AGENT_REACHED:
        target = assertion.target or ""
        return target in trackers.agent_statuses

    if assertion.kind == AssertionKind.STATUS_EQUALS:
        target = assertion.target or ""
        # `value` is the expected status string (e.g. 'clarification_needed').
        return trackers.agent_statuses.get(target) == assertion.value

    if assertion.kind == AssertionKind.TOOL_CALLED:
        target = assertion.target or ""
        return target in trackers.called_tools

    if assertion.kind == AssertionKind.TOOL_NOT_CALLED:
        target = assertion.target or ""
        return target not in trackers.called_tools

    if assertion.kind == AssertionKind.LATENCY_BELOW:
        try:
            threshold = int(assertion.value)
        except (TypeError, ValueError):
            return False
        return trackers.last_turn_latency_ms < threshold

    # Unknown kinds default to pass — unblocks forward-compat.
    return True


def _check_final_assertion(assertion: ScenarioAssertion, trackers: RunTrackers) -> bool:
    """Scenario-level final assertion check."""
    if assertion.kind == AssertionKind.LATENCY_BELOW:
        try:
            threshold = int(assertion.value)
        except (TypeError, ValueError):
            return False
        return trackers.total_latency_ms < threshold

    if assertion.kind == AssertionKind.TOOL_CALLED:
        target = assertion.target or ""
        return target in trackers.called_tools

    if assertion.kind == AssertionKind.TOOL_NOT_CALLED:
        target = assertion.target or ""
        return target not in trackers.called_tools

    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a sandbox scenario.")
    parser.add_argument("--scenario", type=pathlib.Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--llm",
        choices=["auto", "mock", "longcat"],
        default="auto",
        help=(
            "LLM 后端选择。auto=按 env 判断（有 LONGCAT_API_KEY 即用 longcat，"
            "否则 mock）；mock=规则驱动零网络；longcat=真实调 LongCat API。"
        ),
    )
    args = parser.parse_args()

    scenario = load(args.scenario)

    import anyio

    return anyio.run(run, scenario, args.dry_run, args.llm)


if __name__ == "__main__":
    sys.exit(main())

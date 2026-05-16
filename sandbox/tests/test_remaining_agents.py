"""端到端测试：wiki / memory / manual_qa 三个新 agent。

每个 agent 一个直接调用测试 + 一个端到端场景测试。
都不需要真实 LLM —— 用 Mock。
"""

from __future__ import annotations

import pathlib

import pytest
import yaml

from packages.contracts.agent_protocol import (
    AgentRequest,
    Budget as MsgBudget,
    ResponseStatus,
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

from agents.manual_qa_agent.agent import ManualQaAgent
from agents.memory_agent.agent import MemoryAgent
from agents.wiki_agent.agent import WikiAgent
from sandbox.mock_state import MockStateBackend
from sandbox.scenario import Scenario
from sandbox.tool_executor import build_tool_executor
from tools.manual_tools.manual_search_mock import ManualSearchTool
from tools.memory_tools import _store
from tools.memory_tools.ltm_query_mock import LtmQueryTool
from tools.memory_tools.ltm_upsert_mock import LtmUpsertTool
from tools.wiki_tools.geo_search_mock import GeoSearchTool
from tools.wiki_tools.web_search_mock import WebSearchTool


def _make_request(utterance: str, *, wall_ms: int = 1000) -> AgentRequest:
    return AgentRequest(
        request_id=RequestId(new_id("req")),
        trace_id=TraceId(new_id("tr")),
        parent_span_id=SpanId(new_id("sp")),
        session_id=SessionId(new_id("sess")),
        turn_id=TurnId(new_id("tn")),
        target_agent=AgentId("test"),
        utterance=utterance,
        context_ref="test",
        state_version=1,
        budget=MsgBudget(wall_ms=wall_ms),
        created_at=now_ms(),
    )


def _build_ctx(*tools_pairs):
    """Helper: 拼一个 AgentContext，绑给定 tools。"""
    state = MockStateBackend(
        Scenario.model_validate({
            "slug": "_test",
            "description": "_",
            "seed": 0,
            "initial_state": {
                "vehicle": {"gear": "P", "location": {"speed_kmh": 0}},
                "user": {"user_id": "u_test"},
            },
            "turns": [{"utterance": "x"}],
        }).initial_state
    )
    tools = {ToolId(tid): tool for tid, tool in tools_pairs}
    tool_ctx = ToolContext(state=state, emit_event=lambda **kw: None)
    inner = build_tool_executor(tools, tool_ctx)  # type: ignore[arg-type]
    transport = InProcTransport({}, inner)  # type: ignore[arg-type]
    return AgentContext(transport=transport, state=state)


# ─────────────── Wiki ───────────────

@pytest.mark.asyncio
async def test_wiki_dynamic_query_calls_web_search():
    ctx = _build_ctx(("wiki.web_search", WebSearchTool()), ("wiki.geo_search", GeoSearchTool()))
    agent = WikiAgent(ctx)
    resp = await agent.handle_request(_make_request("今天天气怎么样"))
    assert resp.status == ResponseStatus.OK, resp.error_message
    assert "北京" in resp.result["summary"]


@pytest.mark.asyncio
async def test_wiki_geo_query_calls_geo_search():
    ctx = _build_ctx(("wiki.web_search", WebSearchTool()), ("wiki.geo_search", GeoSearchTool()))
    agent = WikiAgent(ctx)
    resp = await agent.handle_request(_make_request("附近有咖啡吗"))
    assert resp.status == ResponseStatus.OK
    assert "附近" in resp.result["summary"]


@pytest.mark.asyncio
async def test_wiki_static_fact_no_tool_call():
    """静态事实不应触发任何 tool —— summary 为空，让 composer 走 LLM。"""
    ctx = _build_ctx(("wiki.web_search", WebSearchTool()), ("wiki.geo_search", GeoSearchTool()))
    agent = WikiAgent(ctx)
    resp = await agent.handle_request(_make_request("中国的首都是哪里"))
    assert resp.status == ResponseStatus.OK
    assert resp.result.get("tier") == "static"


# ─────────────── Memory ───────────────

@pytest.mark.asyncio
async def test_memory_save_then_recall():
    """端到端：先记住，再回忆。验证存储真的工作。"""
    _store.clear()
    ctx = _build_ctx(("memory.ltm_upsert", LtmUpsertTool()), ("memory.ltm_query", LtmQueryTool()))
    agent = MemoryAgent(ctx)

    # 写入
    save_resp = await agent.handle_request(_make_request("记住我家在朝阳区芍药居"))
    assert save_resp.status == ResponseStatus.OK
    assert "记住" in save_resp.result["summary"]

    # 召回
    query_resp = await agent.handle_request(_make_request("我家在哪"))
    assert query_resp.status == ResponseStatus.OK
    assert "朝阳" in query_resp.result["summary"]


@pytest.mark.asyncio
async def test_memory_query_empty_store_returns_polite():
    _store.clear()
    ctx = _build_ctx(("memory.ltm_upsert", LtmUpsertTool()), ("memory.ltm_query", LtmQueryTool()))
    agent = MemoryAgent(ctx)
    resp = await agent.handle_request(_make_request("我喜欢什么"))
    assert resp.status == ResponseStatus.OK
    assert resp.result["summary"]  # 非空


@pytest.mark.asyncio
async def test_memory_save_no_content_asks_clarification():
    _store.clear()
    ctx = _build_ctx(("memory.ltm_upsert", LtmUpsertTool()), ("memory.ltm_query", LtmQueryTool()))
    agent = MemoryAgent(ctx)
    resp = await agent.handle_request(_make_request("记住"))
    assert resp.status == ResponseStatus.CLARIFICATION_NEEDED


# ─────────────── Manual QA ───────────────

@pytest.mark.asyncio
async def test_manual_qa_tire_pressure():
    ctx = _build_ctx(("manual.manual_search", ManualSearchTool()))
    agent = ManualQaAgent(ctx)
    resp = await agent.handle_request(_make_request("胎压多少合适"))
    assert resp.status == ResponseStatus.OK
    assert "2.4" in resp.result["summary"]
    assert "P." in resp.result["summary"]  # 有页码引用


@pytest.mark.asyncio
async def test_manual_qa_unknown_question_polite():
    ctx = _build_ctx(("manual.manual_search", ManualSearchTool()))
    agent = ManualQaAgent(ctx)
    resp = await agent.handle_request(_make_request("黑科技是什么"))
    assert resp.status == ResponseStatus.OK
    assert "手册" in resp.result["summary"]


# ─────────────── Scenario smoke ───────────────

@pytest.mark.asyncio
async def test_scenarios_load_and_dry_run():
    """三个新场景的 YAML 都能解析。"""
    base = pathlib.Path("sandbox/scenarios")
    for name in ("wiki_weather.yaml", "memory_save_recall.yaml", "manual_tire_pressure.yaml"):
        path = base / name
        assert path.exists(), f"{name} 应该存在"
        data = yaml.safe_load(path.read_text())
        scenario = Scenario.model_validate(data)
        assert scenario.slug
        assert scenario.turns

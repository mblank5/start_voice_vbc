"""System Agent planner. Wraps LLM client + prompt rendering into a PlannerFn.

规划器在每个 ReAct cycle 调用一次。它接收 cycle index 和历史 step，渲染 prompt，
调 LLM，把 JSON 输出解析成 PlannerOutput。

设计要点：
- Prompt 文本是代码（见 ADR-0004），从 `packages/prompts` registry 解析，不硬编码。
- JSON 解析鲁棒：接受裸 JSON、```json ``` 代码块、以及"前言 + JSON"这三种形式。
  真实 LLM 不总是严格遵守"No preamble"指令；Mock 会严格，但我们不能让生产路径依赖严格性。
- 单 cycle 分派：history 非空时即 stop；真正的 multi-cycle 在后续增量接入。
"""

from __future__ import annotations

import re
from typing import Any

import orjson
import structlog

from packages.contracts.telemetry_schema import ReActStep
from packages.core.llm_client import LLMClient
from packages.prompts import PromptRegistry
from packages.prompts.renderer import render

from harness.react_executor import PlannerAction, PlannerOutput

_log = structlog.get_logger(__name__)

# 从杂音中抽 JSON 对象。优先 fence，再回退到 "最外层平衡大括号"。
_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


class Planner:
    """封装 LLM client + 上下文的 PlannerFn。"""

    __slots__ = (
        "_available_agents",
        "_llm",
        "_persona_style",
        "_prompt_id",
        "_prompt_version",
        "_recent_turns",
        "_registry",
        "_user_utterance",
        "_vehicle_summary",
    )

    def __init__(
        self,
        llm: LLMClient,
        *,
        user_utterance: str,
        vehicle_summary: str = "",
        persona_style: str = "",
        recent_turns: str = "",
        available_agents: str = (
            "nav - 导航Agent\n"
            "vehicle - 车控Agent\n"
            "music - 音乐Agent\n"
            "wiki - 百科Agent（天气/股价/新闻/附近 POI）\n"
            "memory - 记忆Agent（记住/回忆个人信息）\n"
            "manual_qa - 手册Agent（车辆使用手册问答）"
        ),
        registry: PromptRegistry | None = None,
        prompt_id: str = "system_agent.planner",
        prompt_version: str | None = None,
    ) -> None:
        self._llm = llm
        self._user_utterance = user_utterance
        self._vehicle_summary = vehicle_summary
        self._persona_style = persona_style
        self._recent_turns = recent_turns
        self._available_agents = available_agents
        self._registry = registry
        self._prompt_id = prompt_id
        self._prompt_version = prompt_version

    async def __call__(self, cycle_index: int, history: list[ReActStep]) -> PlannerOutput:
        """PlannerFn 签名。ReActExecutor 每 cycle 调一次。"""
        if history:
            # 单 cycle MVP：一轮分派后即停。后续可引入"根据观测再规划"。
            return PlannerOutput(thought="已完成一轮分发，停止循环", actions=[], stop=True)

        messages = self._build_messages()
        # 要求严格 JSON 输出。OpenAI 兼容 API 常识；不支持的后端会忽略。
        raw = await self._llm.chat(
            messages,
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=512,
        )
        return self._parse_response(raw)

    def _build_messages(self) -> list[dict]:
        """优先从 prompt registry 取版本化模板；取不到时 fallback 到内联 prompt。"""
        if self._registry is not None:
            try:
                template = self._registry.get(self._prompt_id, self._prompt_version)
                rendered = render(
                    template,
                    {
                        "user_utterance": self._user_utterance,
                        "vehicle_state_summary": self._vehicle_summary,
                        "persona_style": self._persona_style,
                        "recent_turns": self._recent_turns,
                        "available_agents": self._available_agents,
                    },
                )
                return [
                    {"role": "system", "content": "只输出 JSON 对象，不要任何解释文字。"},
                    {"role": "user", "content": rendered},
                ]
            except Exception as e:  # noqa: BLE001
                # Registry 故障时退到 fallback —— 让系统仍可跑，但要打点告警。
                _log.warning("prompt_registry_failed", error=repr(e))

        # Fallback prompt（与 YAML 等价的最小复述）。
        system_msg = (
            "你是车载语音助手的规划器。\n"
            f"可用Agent:\n{self._available_agents}\n"
            f"车辆状态: {self._vehicle_summary}\n"
            "仅回复 JSON 对象，字段：thought (string)、actions (array of {agent, utterance, slots})。"
            "绝不编造 agent id；列表之外的一律不用。"
        )
        user_msg = f"用户刚刚说了：{self._user_utterance}"
        return [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ]

    def _parse_response(self, raw: str) -> PlannerOutput:
        """解析 LLM 的 JSON 响应。容忍代码块和前后杂音。"""
        payload = _extract_json_object(raw)
        if payload is None:
            _log.warning("planner_json_extract_failed", raw=raw[:300])
            return PlannerOutput(thought="JSON解析失败", actions=[], stop=False)

        try:
            data: dict[str, Any] = orjson.loads(payload)
        except Exception:
            _log.warning("planner_json_parse_failed", raw=payload[:300])
            return PlannerOutput(thought="JSON解析失败", actions=[], stop=False)

        thought = str(data.get("thought", ""))
        actions_raw = data.get("actions", []) or []

        if not isinstance(actions_raw, list) or not actions_raw:
            return PlannerOutput(thought=thought, actions=[], stop=False)

        actions: list[PlannerAction] = []
        for a in actions_raw:
            if not isinstance(a, dict):
                continue
            agent_id = str(a.get("agent", "")).strip()
            if not agent_id:
                continue
            actions.append(
                PlannerAction(
                    agent_id=agent_id,
                    utterance=str(a.get("utterance", self._user_utterance)),
                    slots=a.get("slots", {}) if isinstance(a.get("slots"), dict) else {},
                )
            )

        return PlannerOutput(thought=thought, actions=actions, stop=False)


def _extract_json_object(text: str) -> str | None:
    """抽取文本中的 JSON 对象字符串。

    优先级：
    1. ```json ... ``` fenced block
    2. 最外层平衡大括号 { ... }
    3. 失败返回 None
    """
    if not text:
        return None

    m = _FENCE_RE.search(text)
    if m:
        return m.group(1)

    # 找第一个 `{` 开始，匹配到平衡的 `}` 为止。
    depth = 0
    start = -1
    in_str = False
    esc = False
    for i, ch in enumerate(text):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
            continue
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                return text[start : i + 1]
    return None

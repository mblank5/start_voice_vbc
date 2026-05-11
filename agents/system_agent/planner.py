"""System Agent planner. Wraps LLM client + prompt rendering into a PlannerFn.

The planner is called once per ReAct cycle. It receives the cycle index and prior
steps, renders the prompt with context, calls the LLM, and parses the JSON output
into a PlannerOutput.
"""

from __future__ import annotations

from typing import Any

import orjson
import structlog

from packages.contracts.telemetry_schema import ReActStep
from packages.core.llm_client import LLMClient

from harness.react_executor import PlannerAction, PlannerOutput

_log = structlog.get_logger(__name__)


class Planner:
    """Constructs a PlannerFn closure around an LLM client and context."""

    __slots__ = ("_llm", "_user_utterance", "_vehicle_summary", "_available_agents")

    def __init__(
        self,
        llm: LLMClient,
        *,
        user_utterance: str,
        vehicle_summary: str = "",
        available_agents: str = "nav - 导航Agent\nvehicle - 车控Agent\nmusic - 音乐Agent",
    ) -> None:
        self._llm = llm
        self._user_utterance = user_utterance
        self._vehicle_summary = vehicle_summary
        self._available_agents = available_agents

    async def __call__(self, cycle_index: int, history: list[ReActStep]) -> PlannerOutput:
        """PlannerFn signature. Called by ReActExecutor each cycle."""
        # If we already have observations from a prior cycle, stop (single-cycle for MVP).
        if history:
            return PlannerOutput(thought="已完成一轮分发，停止循环", actions=[], stop=True)

        # Build messages for the LLM.
        system_msg = (
            "你是车载语音助手的规划器。\n"
            f"可用Agent:\n{self._available_agents}\n"
            f"车辆状态: {self._vehicle_summary}\n"
            "仅回复JSON对象。无前言。"
        )
        user_msg = f"用户刚刚说了：{self._user_utterance}"

        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ]

        raw = await self._llm.chat(messages)
        return self._parse_response(raw)

    def _parse_response(self, raw: str) -> PlannerOutput:
        """Parse LLM JSON response into PlannerOutput."""
        try:
            data: dict[str, Any] = orjson.loads(raw)
        except Exception:
            _log.warning("planner_json_parse_failed", raw=raw[:200])
            return PlannerOutput(thought="JSON解析失败", actions=[], stop=False)

        thought = data.get("thought", "")
        actions_raw = data.get("actions", [])

        if not actions_raw:
            return PlannerOutput(thought=thought, actions=[], stop=False)

        actions: list[PlannerAction] = []
        for a in actions_raw:
            actions.append(
                PlannerAction(
                    agent_id=a.get("agent", ""),
                    utterance=a.get("utterance", self._user_utterance),
                    slots=a.get("slots", {}),
                )
            )

        return PlannerOutput(thought=thought, actions=actions, stop=False)

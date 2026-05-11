"""Mock LLM client for sandbox MVP. Rule-based intent routing — no model calls.

Supports two modes:
1. Planner mode: detects intent keywords and returns structured JSON plan.
2. Composer mode: detected by system prompt keywords; returns a natural Chinese summary.
"""

from __future__ import annotations

import orjson
import structlog

from packages.core.llm_client import LLMClient

_log = structlog.get_logger(__name__)

_NAV_KEYWORDS = ("导航", "去", "到", "路线", "接", "机场", "学校", "回家", "出发")
_VEHICLE_KEYWORDS = ("开窗", "关窗", "空调", "温度", "风量", "座椅", "车窗", "锁门", "解锁")
_COMPOSER_MARKERS = ("合成最终回复", "compose", "Compose", "COMPOSE", "合成回复")


class MockLLMClient(LLMClient):
    """Rule-based mock. Deterministic; suitable for end-to-end scaffold tests."""

    async def chat(self, messages: list[dict], **kwargs: object) -> str:
        # Detect composer mode from system prompt.
        system_content = ""
        user_content = ""
        for msg in messages:
            role = msg.get("role", "")
            content = msg.get("content", "")
            if role == "system":
                system_content += content
            elif role == "user":
                user_content += content

        if any(marker in system_content for marker in _COMPOSER_MARKERS):
            return self._compose_reply(user_content)

        return self._plan(user_content)

    def _plan(self, text: str) -> str:
        # Check navigation keywords.
        if any(kw in text for kw in _NAV_KEYWORDS):
            plan = {
                "thought": "用户要导航，分派给导航Agent处理",
                "actions": [
                    {"agent": "nav", "utterance": text, "slots": {}}
                ],
            }
            return orjson.dumps(plan, option=orjson.OPT_NON_STR_KEYS).decode()

        # Check vehicle control keywords.
        if any(kw in text for kw in _VEHICLE_KEYWORDS):
            plan = {
                "thought": "用户要控制车辆，分派给车控Agent处理",
                "actions": [
                    {"agent": "vehicle", "utterance": text, "slots": {}}
                ],
            }
            return orjson.dumps(plan, option=orjson.OPT_NON_STR_KEYS).decode()

        # Unclear intent — no actions.
        plan = {
            "thought": "不确定意图，需要澄清",
            "actions": [],
        }
        return orjson.dumps(plan, option=orjson.OPT_NON_STR_KEYS).decode()

    def _compose_reply(self, observations_text: str) -> str:
        """Generate a natural Chinese reply from observation summaries."""
        # Extract key info from the observations text and compose a friendly reply.
        if "天安门" in observations_text:
            return "好的，已为您找到天安门，正在为您规划导航路线。"
        if "人大附中" in observations_text or "学校" in observations_text:
            return "找到了多个学校，请问您要去哪个学校？人大附中还是人大附小？"
        if "clarification" in observations_text.lower() or "澄清" in observations_text:
            return "请问您能再说具体一点吗？"
        if observations_text.strip():
            return f"好的，我来帮您处理。{observations_text[:50]}"
        return "好的，我来帮您处理。"

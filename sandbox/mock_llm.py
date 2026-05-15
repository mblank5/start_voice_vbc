"""Mock LLM client for sandbox MVP. Rule-based intent routing — no model calls.

Two modes:
1. Planner mode: detects intent keywords and returns a structured JSON plan. Supports
   MULTI-INTENT: if the utterance touches more than one intent (nav + vehicle, vehicle +
   music, etc.), emit one action per intent so the dispatcher fans them out in parallel.
2. Composer mode: activated by system-prompt markers; echoes agent observations back as
   natural Chinese, concatenating with "。" when multiple independent observations arrived.
"""

from __future__ import annotations

import orjson
import structlog

from packages.core.llm_client import LLMClient

_log = structlog.get_logger(__name__)

_NAV_KEYWORDS = ("导航", "去", "到", "路线", "接", "机场", "学校", "回家", "出发")
_VEHICLE_KEYWORDS = (
    "开窗",
    "关窗",
    "空调",
    "温度",
    "风量",
    "座椅",
    "车窗",
    "锁门",
    "锁车",
    "解锁",
    "后备箱",
    "制冷",
    "制热",
)
_MUSIC_KEYWORDS = (
    "听",
    "播放",
    "放首",
    "放一首",
    "来首",
    "来一首",
    "歌",
    "音乐",
    "下一首",
    "上一首",
    "暂停",
    "继续",
)
_WIKI_KEYWORDS = (
    "天气",
    "气温",
    "下雨",
    "股价",
    "新闻",
    "最新",
    "今天发生",
    "油价",
    "汽油",
    "附近",
    "周围",
    "旁边",
)
_MEMORY_KEYWORDS = (
    "记住",
    "记一下",
    "请记得",
    "帮我记",
    "存一下",
    "上次",
    "之前",
    "我家在",
    "我的家",
    "我家",
    "你还记得",
    "我喜欢",
)
_MANUAL_KEYWORDS = (
    "胎压",
    "气压",
    "机油",
    "保养",
    "警告灯",
    "故障灯",
    "感叹号",
    "续航",
    "儿童锁",
    "除霜",
    "除雾",
    "手册",
    "怎么开",
    "怎么用",
    "怎么看",
)

_COMPOSER_MARKERS = ("合成最终回复", "compose", "Compose", "COMPOSE", "合成回复")


def _contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(kw in text for kw in keywords)


def _split_segment_for(text: str, target: str) -> str:
    """Extract a substring of `text` most relevant to the `target` intent.

    Heuristic: split on common connectives ('然后', '再', '顺便', '并', '同时'); pick the
    segment containing a known keyword for that intent. If no split produces a clean match,
    fall back to the original text.
    """
    connectives = ("然后", "顺便", "再顺便", "再", "同时", "并", "还有", "，", ",")
    segments = [text]
    for c in connectives:
        next_segments: list[str] = []
        for s in segments:
            next_segments.extend([p for p in s.split(c) if p])
        segments = next_segments

    keywords_map = {
        "nav": _NAV_KEYWORDS,
        "vehicle": _VEHICLE_KEYWORDS,
        "music": _MUSIC_KEYWORDS,
        "wiki": _WIKI_KEYWORDS,
        "memory": _MEMORY_KEYWORDS,
        "manual_qa": _MANUAL_KEYWORDS,
    }
    target_keywords = keywords_map[target]

    matches = [s for s in segments if _contains_any(s, target_keywords)]
    if matches:
        # Prefer the shortest clean match — multi-intent utterances usually have tight segments.
        return min(matches, key=len).strip()
    return text


class MockLLMClient(LLMClient):
    """Rule-based mock. Deterministic; suitable for end-to-end scaffold tests."""

    async def chat(self, messages: list[dict], **kwargs: object) -> str:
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

        # 只在用户的真实 utterance 上匹配意图，而不是整段模板。
        # 支持"用户刚刚说了：xxx" 和 "用户刚才说：xxx" 两种格式。
        utterance = _extract_utterance(user_content)
        return self._plan(utterance)

    def _plan(self, text: str) -> str:
        """Scan `text` for all matched intents; emit one action per intent."""
        # 顺序很重要：manual_qa / memory 这种"长关键词"先匹配，再 fallback 到通用 nav 等。
        intents: list[tuple[str, tuple[str, ...]]] = [
            ("manual_qa", _MANUAL_KEYWORDS),
            ("memory", _MEMORY_KEYWORDS),
            ("wiki", _WIKI_KEYWORDS),
            ("nav", _NAV_KEYWORDS),
            ("vehicle", _VEHICLE_KEYWORDS),
            ("music", _MUSIC_KEYWORDS),
        ]

        matched: list[str] = []
        for name, keywords in intents:
            if _contains_any(text, keywords):
                matched.append(name)

        if not matched:
            plan = {
                "thought": "不确定意图，需要澄清",
                "actions": [],
            }
            return orjson.dumps(plan, option=orjson.OPT_NON_STR_KEYS).decode()

        # Single intent: keep the whole utterance as the action payload (agents have better
        # context extraction than this rule-based mock).
        if len(matched) == 1:
            agent_name = matched[0]
            plan = {
                "thought": f"用户要{_thought_verb(agent_name)}，分派给{agent_name}Agent处理",
                "actions": [{"agent": agent_name, "utterance": text, "slots": {}}],
            }
            return orjson.dumps(plan, option=orjson.OPT_NON_STR_KEYS).decode()

        # Multi-intent: split the utterance per intent so each agent sees just its segment.
        actions = []
        for agent_name in matched:
            segment = _split_segment_for(text, agent_name)
            actions.append({"agent": agent_name, "utterance": segment, "slots": {}})

        plan = {
            "thought": "用户同时表达多个独立请求，并发分派",
            "actions": actions,
        }
        return orjson.dumps(plan, option=orjson.OPT_NON_STR_KEYS).decode()

    def _compose_reply(self, observations_text: str) -> str:
        """Generate a natural Chinese reply from observation summaries.

        The composer's user prompt looks like:
            用户说：...
            观测结果：sum1；sum2；sum3
        We focus on `观测结果:` and echo each summary cleanly, joined by "。".
        """
        # Extract the 观测结果 segment if present — otherwise fall back to the whole content.
        obs_segment = observations_text
        if "观测结果" in observations_text:
            obs_segment = observations_text.split("观测结果", 1)[1]
            # Strip the leading '：'
            obs_segment = obs_segment.lstrip(":：").strip()

        # The SystemAgent composer joins summaries with "；"; split on that.
        summaries = [s.strip() for s in obs_segment.split("；") if s.strip()]

        # Clean each summary: drop clarification residue we don't want to echo.
        cleaned: list[str] = []
        for s in summaries:
            if not s:
                continue
            # Keep the summary as-is — mock tools and agents already write TTS-friendly text.
            cleaned.append(s)

        if not cleaned:
            # Fall back to heuristic mapping (legacy behavior kept for existing tests).
            if "天安门" in observations_text:
                return "好的，已为您找到天安门，正在为您规划导航路线。"
            if "人大附中" in observations_text or "学校" in observations_text:
                return "找到了多个学校，请问您要去哪个学校？人大附中还是人大附小？"
            if observations_text.strip():
                return f"好的，我来帮您处理。{observations_text[:50]}"
            return "好的，我来帮您处理。"

        # Single summary: echo it directly (no artificial prefix), but suffix with "。"
        if len(cleaned) == 1:
            reply = cleaned[0]
            if not reply.endswith(("。", "！", "!", "？", "?")):
                reply += "。"
            return reply

        # Multiple summaries (multi-intent): join with "。" for clean composition.
        parts: list[str] = []
        for s in cleaned:
            # Trim any existing trailing punctuation so joins are uniform.
            parts.append(s.rstrip("。！!？?、，,；;"))
        return "。".join(parts) + "。"


def _thought_verb(agent_name: str) -> str:
    return {
        "nav": "导航",
        "vehicle": "控制车辆",
        "music": "听音乐",
        "wiki": "查信息",
        "memory": "处理记忆",
        "manual_qa": "查手册",
    }.get(agent_name, agent_name)


_UTTERANCE_MARKERS = ("用户刚刚说了：", "用户刚才说：", "用户说：")


def _extract_utterance(user_content: str) -> str:
    """从 user 消息里抽取真正的用户 utterance。

    Planner prompt 现在包含 Available Agents / 车辆状态等模板字段，这些内容里会出现
    "导航" 这类关键词。我们只在最后一行的用户输入上做意图识别，避免误匹配。
    """
    if not user_content:
        return ""
    # 找最靠后的 marker（Planner 的模板是用户行在最后）。
    best_idx = -1
    best_marker_len = 0
    for marker in _UTTERANCE_MARKERS:
        idx = user_content.rfind(marker)
        if idx > best_idx:
            best_idx = idx
            best_marker_len = len(marker)

    if best_idx < 0:
        return user_content  # 兼容不带 marker 的旧调用

    tail = user_content[best_idx + best_marker_len :].strip()
    # 砍到第一个空行或结尾 —— 避免把后续模板说明（"仅回复 JSON"）一起吞进来。
    first_blank = tail.find("\n\n")
    if first_blank >= 0:
        tail = tail[:first_blank]
    return tail.strip()

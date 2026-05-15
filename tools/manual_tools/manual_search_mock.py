"""Mock manual_search. Hardcoded vehicle owner's manual FAQ."""

from __future__ import annotations

from typing import Any

from packages.contracts.common import now_ms
from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolResultStatus
from packages.core import BaseTool, ToolContext

from tools.manual_tools._shared import MANUAL_SEARCH_SPEC

# 硬编码的车辆手册 FAQ。每条 entry 含 keywords / answer / page。
# answer 写得像车机播报，TTS 直接念就不出戏。
_FAQ: list[dict[str, Any]] = [
    {
        "keywords": ("胎压", "轮胎气压", "气压"),
        "answer": "建议冷车时前后轮胎压均为 2.4 巴。长途高速可适当加 0.1 巴。",
        "page": "P.78",
        "topic": "轮胎气压",
    },
    {
        "keywords": ("机油", "机油规格", "什么机油"),
        "answer": "推荐使用 0W-20 全合成机油，符合 API SP / ILSAC GF-6 标准。",
        "page": "P.92",
        "topic": "机油规格",
    },
    {
        "keywords": ("保养", "保养周期", "多久保养"),
        "answer": "首次保养在 1 万公里或 12 个月，后续每 1 万公里或 12 个月一次。",
        "page": "P.85",
        "topic": "保养周期",
    },
    {
        "keywords": ("黄色感叹号", "胎压报警", "tpms"),
        "answer": "黄色感叹号配括号是胎压报警，请立即靠边检查四个轮胎是否亏气。",
        "page": "P.81",
        "topic": "胎压报警灯",
    },
    {
        "keywords": ("发动机故障", "黄色发动机", "发动机灯"),
        "answer": "黄色发动机图标常亮表示动力系统故障，请尽快前往 4S 店检查。",
        "page": "P.45",
        "topic": "发动机故障灯",
    },
    {
        "keywords": ("续航", "剩余电量", "看电量"),
        "answer": "中控仪表盘左下角的电池图标即为剩余电量百分比，旁边的数字是预估续航公里。",
        "page": "P.34",
        "topic": "续航查询",
    },
    {
        "keywords": ("儿童锁", "锁后门"),
        "answer": "后门内侧把手附近有儿童锁切换钮，向上拨即可启用。",
        "page": "P.62",
        "topic": "儿童锁",
    },
    {
        "keywords": ("除霜", "除雾", "前挡除雾"),
        "answer": "中控空调面板上有前挡除雾键，按下后会自动开启 A/C 并切换到吹风挡。",
        "page": "P.70",
        "topic": "除雾",
    },
]


def _search(query: str) -> dict[str, Any] | None:
    q = query.lower()
    for entry in _FAQ:
        for kw in entry["keywords"]:
            if kw in query or kw in q:
                return entry
    return None


class ManualSearchTool(BaseTool):
    SPEC = MANUAL_SEARCH_SPEC

    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        query = str(call.arguments.get("query", "")).strip()
        if not query:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.VALIDATION_ERROR,
                error_message="query must be non-empty",
                latency_ms=0,
                completed_at=now_ms(),
            )
        hit = _search(query)
        if hit is None:
            return ToolResult(
                call_id=call.call_id,
                trace_id=call.trace_id,
                status=ToolResultStatus.OK,
                output={"results": []},
                latency_ms=2,
                completed_at=now_ms(),
            )
        return ToolResult(
            call_id=call.call_id,
            trace_id=call.trace_id,
            status=ToolResultStatus.OK,
            output={
                "results": [
                    {
                        "topic": hit["topic"],
                        "answer": hit["answer"],
                        "page": hit["page"],
                    }
                ]
            },
            latency_ms=2,
            completed_at=now_ms(),
        )

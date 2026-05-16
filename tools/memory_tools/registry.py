"""Registration hook for all memory tools."""

from __future__ import annotations

from tools.memory_tools.ltm_query import LtmQueryTool
from tools.memory_tools.ltm_upsert import LtmUpsertTool

ALL_TOOLS: list[type] = [LtmQueryTool, LtmUpsertTool]


def register_all(registry) -> None:  # noqa: ANN001
    for cls in ALL_TOOLS:
        registry.register(cls)

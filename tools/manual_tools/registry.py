"""Registration hook for manual tools."""

from __future__ import annotations

from tools.manual_tools.manual_search import ManualSearchTool

ALL_TOOLS: list[type] = [ManualSearchTool]


def register_all(registry) -> None:  # noqa: ANN001
    for cls in ALL_TOOLS:
        registry.register(cls)

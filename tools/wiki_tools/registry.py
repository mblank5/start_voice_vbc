"""Registration hook for all wiki tools."""

from __future__ import annotations

from tools.wiki_tools.geo_search import GeoSearchTool
from tools.wiki_tools.web_search import WebSearchTool

ALL_TOOLS: list[type] = [WebSearchTool, GeoSearchTool]


def register_all(registry) -> None:  # noqa: ANN001
    for cls in ALL_TOOLS:
        registry.register(cls)

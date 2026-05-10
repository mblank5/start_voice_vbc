"""Registration hook for all nav tools. Called by services/tool-registry at boot."""

from __future__ import annotations

from tools.nav_tools.find_poi import FindPoiTool

ALL_TOOLS: list[type] = [
    FindPoiTool,
    # Add route_plan, route_alternatives, eta_calc, etc. in Phase 1.
]


def register_all(registry) -> None:  # noqa: ANN001 — concrete registry type lives in service
    for cls in ALL_TOOLS:
        registry.register(cls)

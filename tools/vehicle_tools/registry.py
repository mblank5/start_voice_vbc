"""Registration hook for all vehicle tools. Called by services/tool-registry at boot."""

from __future__ import annotations

from tools.vehicle_tools.door_lock import DoorLockTool
from tools.vehicle_tools.hvac_set import HvacSetTool
from tools.vehicle_tools.window_set import WindowSetTool

ALL_TOOLS: list[type] = [
    WindowSetTool,
    HvacSetTool,
    DoorLockTool,
]


def register_all(registry) -> None:  # noqa: ANN001 — concrete registry type lives in service
    for cls in ALL_TOOLS:
        registry.register(cls)

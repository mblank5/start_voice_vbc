"""Router for `vehicle.window_set`. Selects real or mock impl at import time based on env."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.vehicle_tools.window_set_mock import WindowSetTool
else:
    from tools.vehicle_tools.window_set_real import WindowSetTool

__all__ = ["WindowSetTool"]

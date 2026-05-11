"""Router for `vehicle.hvac_set`. Selects real or mock impl at import time based on env."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.vehicle_tools.hvac_set_mock import HvacSetTool
else:
    from tools.vehicle_tools.hvac_set_real import HvacSetTool

__all__ = ["HvacSetTool"]

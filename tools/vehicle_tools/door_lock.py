"""Router for `vehicle.door_lock`. Selects real or mock impl at import time based on env."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.vehicle_tools.door_lock_mock import DoorLockTool
else:
    from tools.vehicle_tools.door_lock_real import DoorLockTool

__all__ = ["DoorLockTool"]

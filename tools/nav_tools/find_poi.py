"""Router for `nav.find_poi`. Selects real or mock impl at import time based on env.

Importing this module yields a class `FindPoiTool: BaseTool` whose identity matches either
the real or mock binding. The Tool Registry instantiates it and dispatches `execute` calls.
"""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.nav_tools.find_poi_mock import FindPoiTool
else:
    from tools.nav_tools.find_poi_real import FindPoiTool

__all__ = ["FindPoiTool"]

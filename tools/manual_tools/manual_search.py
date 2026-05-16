"""Router for `manual.manual_search`."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.manual_tools.manual_search_mock import ManualSearchTool
else:
    from tools.manual_tools.manual_search_real import ManualSearchTool

__all__ = ["ManualSearchTool"]

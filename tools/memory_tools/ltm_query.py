"""Router for `memory.ltm_query`."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.memory_tools.ltm_query_mock import LtmQueryTool
else:
    from tools.memory_tools.ltm_query_real import LtmQueryTool

__all__ = ["LtmQueryTool"]

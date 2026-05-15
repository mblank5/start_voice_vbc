"""Router for `memory.ltm_upsert`."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.memory_tools.ltm_upsert_mock import LtmUpsertTool
else:
    from tools.memory_tools.ltm_upsert_real import LtmUpsertTool

__all__ = ["LtmUpsertTool"]

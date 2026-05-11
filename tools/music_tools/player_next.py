"""Router for `music.player_next`."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.music_tools.player_next_mock import PlayerNextTool
else:
    from tools.music_tools.player_next_real import PlayerNextTool

__all__ = ["PlayerNextTool"]

"""Router for `music.player_pause`."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.music_tools.player_pause_mock import PlayerPauseTool
else:
    from tools.music_tools.player_pause_real import PlayerPauseTool

__all__ = ["PlayerPauseTool"]

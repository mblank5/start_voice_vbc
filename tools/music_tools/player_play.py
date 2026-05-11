"""Router for `music.player_play`. Selects real or mock at import time based on env."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.music_tools.player_play_mock import PlayerPlayTool
else:
    from tools.music_tools.player_play_real import PlayerPlayTool

__all__ = ["PlayerPlayTool"]

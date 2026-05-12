"""Router for `music.search_tracks`."""

from __future__ import annotations

import os

_transport = os.getenv("VOICE_VBC_TRANSPORT", "http").lower()

if _transport == "inproc":
    from tools.music_tools.search_tracks_mock import SearchTracksTool
else:
    from tools.music_tools.search_tracks_real import SearchTracksTool

__all__ = ["SearchTracksTool"]

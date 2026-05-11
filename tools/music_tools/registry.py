"""Registration hook for all music tools. Called by services/tool-registry at boot."""

from __future__ import annotations

from tools.music_tools.player_next import PlayerNextTool
from tools.music_tools.player_pause import PlayerPauseTool
from tools.music_tools.player_play import PlayerPlayTool
from tools.music_tools.search_tracks import SearchTracksTool

ALL_TOOLS: list[type] = [
    PlayerPlayTool,
    PlayerPauseTool,
    PlayerNextTool,
    SearchTracksTool,
]


def register_all(registry) -> None:  # noqa: ANN001 — concrete registry type lives in service
    for cls in ALL_TOOLS:
        registry.register(cls)

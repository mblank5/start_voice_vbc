"""Music tools category. Registered as a bundle via `registry.register_all()`."""

from tools.music_tools.player_next import PlayerNextTool
from tools.music_tools.player_pause import PlayerPauseTool
from tools.music_tools.player_play import PlayerPlayTool
from tools.music_tools.search_tracks import SearchTracksTool

__all__ = [
    "PlayerNextTool",
    "PlayerPauseTool",
    "PlayerPlayTool",
    "SearchTracksTool",
]

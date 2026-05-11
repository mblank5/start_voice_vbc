"""Shared specs for music tools. Keeps real + mock impls pinned to one definition each."""

from __future__ import annotations

from packages.contracts.common import ToolId
from packages.contracts.tool_protocol import ToolParamSchema, ToolSpec

PLAYER_PLAY_SPEC: ToolSpec = ToolSpec(
    id=ToolId("music.player_play"),
    name="player_play",
    description="Start playing a track by name. Optional `track_id` for precise selection.",
    params=ToolParamSchema(
        type="object",
        properties={
            "track_name": {"type": "string", "description": "display name of the track"},
            "track_id": {"type": "string", "description": "optional provider-specific id"},
        },
        required=["track_name"],
        additional_properties=False,
    ),
    latency_budget_ms=150,
    idempotent=True,
    requires_state=[],
    owner_team="music",
)


PLAYER_PAUSE_SPEC: ToolSpec = ToolSpec(
    id=ToolId("music.player_pause"),
    name="player_pause",
    description="Pause the currently playing track.",
    params=ToolParamSchema(
        type="object",
        properties={},
        required=[],
        additional_properties=False,
    ),
    latency_budget_ms=100,
    idempotent=True,
    requires_state=[],
    owner_team="music",
)


PLAYER_NEXT_SPEC: ToolSpec = ToolSpec(
    id=ToolId("music.player_next"),
    name="player_next",
    description="Skip to the next track in the current queue/playlist.",
    params=ToolParamSchema(
        type="object",
        properties={},
        required=[],
        additional_properties=False,
    ),
    latency_budget_ms=100,
    idempotent=False,
    requires_state=[],
    owner_team="music",
)


SEARCH_TRACKS_SPEC: ToolSpec = ToolSpec(
    id=ToolId("music.search_tracks"),
    name="search_tracks",
    description=(
        "Search the music library by keyword, genre, artist, or mood. Returns a ranked list "
        "of candidate tracks. Pair with `player_play` to start playback."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "query": {"type": "string", "description": "keyword / genre / artist / mood"},
            "limit": {"type": "integer", "description": "max results, default 5", "default": 5},
        },
        required=["query"],
        additional_properties=False,
    ),
    latency_budget_ms=300,
    idempotent=True,
    requires_state=[],
    owner_team="music",
)

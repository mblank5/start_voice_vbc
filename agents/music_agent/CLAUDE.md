# agents/music-agent — scope guide

## Responsibility

Music playback + content search. Consults user long-term memory for taste
("我想听点轻松的" → look up favorite_genre, filter accordingly).

## Latency budget

- Playback control ("下一首", "暂停"): ≤ 150 ms
- Content search + preference resolution: ≤ 500 ms

## Tool subscriptions (initial)

See `tools_menu.py`. Candidates: `player_play`, `player_pause`, `player_next`,
`search_tracks`, `search_albums`, `playlist_create`.

## Forbidden

- Hardcoding taste assumptions. Always consult memory-agent's LongTermMemory before inferring.
- Playing content without confirming source legality (tool layer enforces).

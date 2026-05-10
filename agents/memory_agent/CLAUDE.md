# agents/memory-agent — scope guide

## Responsibility

Long-term memory (stable user facts) + episodic memory (events). Retrieval at turn start
populates `ContextSnapshot.memories`; write-back happens post-turn from trace analysis.

## Latency budget

- Retrieval (top-k salience): ≤ 40 ms (called at turn start; must be fast)
- Write-back: async; not on hot path

## Tool subscriptions (initial)

See `tools_menu.py`. Candidates: `ltm_query`, `ltm_upsert`, `episode_query`, `episode_append`.

## Forbidden

- Blocking the turn start on memory retrieval. Use the hard 40 ms budget; return empty on timeout.
- Writing memories inline during a turn. Buffer + flush post-turn.
- Guessing memories the user didn't state. Facts need a source trace_id.

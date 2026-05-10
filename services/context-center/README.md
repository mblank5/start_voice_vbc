# context-center

Per-turn context snapshots. Serves `ContextSnapshot` objects to the System Agent and domain
agents at turn start.

## Responsibilities

- Maintain rolling conversation window per session (default last 6 turns)
- At turn start, assemble a `ContextSnapshot` with:
  - Persona (from `user-profile`)
  - Recent turns
  - Memory refs retrieved by memory-agent (top-k)
- Pin snapshots under `context_ref` for the duration of a turn (immutable view)
- Emit `CONTEXT_FETCH` spans

## Interface

HTTP:
- `POST /v1/context/open` → new `context_ref` + snapshot
- `GET  /v1/context/{context_ref}` → snapshot
- `POST /v1/context/{context_ref}/append_turn` → appends the finalized turn to the rolling window

## SLO

- Open + snapshot assembly p95 ≤ 30 ms (before memory retrieval)
- Memory retrieval adds p95 ≤ 50 ms (separate subspan)

## Key env

`CONTEXT_CENTER_URL`

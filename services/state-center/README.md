# state-center

Vehicle + user + session state. Edge/cloud sync. See ADR-0005.

## Responsibilities

- Hold authoritative cloud snapshots
- Receive versioned deltas from edge over WebSocket
- Fan out deltas to subscribers (domain agents, eval runner, dashboards)
- Serve `get_*` point-reads with version semantics
- Emit `STATE_FETCH` spans

## Interface

HTTP:
- `GET /v1/state/vehicle?min_version=N`
- `GET /v1/state/user/{user_id}`
- `GET /v1/state/session/{session_id}`

WebSocket `/v1/state/stream`:
- Inbound: `StateEvent` (from edge or admin)
- Outbound: `StateEvent` fan-out filtered by kinds

## SLO

- Point read p95 ≤ 20 ms
- Delta fan-out latency p95 ≤ 30 ms
- Event delivery: at-least-once, with `version` for dedup

## Rust candidacy

Hot-path fan-out is a good fit for Rust (see `CLAUDE.md` §3). Start in Python; port if sustained
fan-out QPS > 5k/s.

## Key env

`STATE_CENTER_URL`, `STATE_CENTER_WS`

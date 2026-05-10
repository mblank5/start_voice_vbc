# ADR 0005: Edge/cloud state sync via WebSocket + versioned events

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## Context

Vehicle state (gear, speed, HVAC, battery) changes frequently and must be reflected
cloud-side within tens of milliseconds for state-aware agent behavior (vehicle-agent
clarifying requests, nav-agent considering speed). The link is mobile/cellular — lossy
and variable.

## Options considered

### Option A — WebSocket, edge-owned state, cloud as replica, versioned events
- Pros: Low latency, supports offline buffer + replay on reconnect. `version` gives
  idempotent fan-out, avoids double-apply.
- Cons: Need to handle reconnect and drift detection.

### Option B — CRDT (e.g. Automerge)
- Pros: Automatic convergence.
- Cons: Overkill for our shape (edge is single writer for vehicle state; cloud is single
  writer for user profile). Latency overhead.

### Option C — Polling
- Pros: Trivial.
- Cons: Either too slow or too expensive. Fails the latency budget.

## Decision

**Option A.** `StateEvent` carries `version` (monotonic per entity), `source` (edge /
cloud / sandbox), `changes` (dotted-path delta), `emitted_at`, and optional `trace_id`
for correlation. Edge publishes vehicle deltas; cloud publishes user profile deltas.
Both sides maintain last-seen-version per entity for dedup.

Session events (session start/end, turn start/end) are cloud-emitted.

Gap detection: on reconnect, the edge sends `last_ack_version`; cloud replays missing
deltas or falls back to a snapshot.

## Consequences

- state-center service owns WebSocket termination, dedup, and fan-out.
- All state reads can specify `min_version=N` — callers who just emitted a write can
  immediately read their own writes.
- Sandbox events are tagged `source=sandbox` so prod dashboards can filter them out.

## References

- `packages/contracts/state_schema/events.py`
- `services/state-center/README.md`

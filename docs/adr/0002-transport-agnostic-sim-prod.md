# ADR 0002: Transport-agnostic interface for sim/prod parity

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## Context

We want sandbox runs and production runs to execute **the same agent code**. Differences
must be limited to configuration — never to behavior. Without this invariant, sandbox
becomes a liar: passing cases don't imply prod passes.

## Options considered

### Option A — Transport-agnostic `Transport` + `StateBackend` abstractions, dual bindings
- Pros: Agent code imports only abstract interfaces. Swap is a single line in bootstrap.
  Mocks can be sophisticated (scenario-driven) without leaking into agent code.
- Cons: Every new integration point needs a mock binding. Initial overhead.

### Option B — Stub external services with local HTTP servers in sandbox
- Pros: Exact network fidelity.
- Cons: Slower sandbox runs, harder determinism, harder debugging.

### Option C — Feature flags per behavior
- Pros: Fine-grained.
- Cons: Spreads conditionals across the codebase. Violates "one code path".

## Decision

**Option A.** Agents take a `Transport` and `StateBackend` via `AgentContext`. Production
boots `HttpTransport` + `CloudStateBackend`. Sandbox boots `InProcTransport` +
`SandboxStateBackend`. Agent code never branches on env.

Tool implementations follow the same pattern: one `BaseTool` interface, two impls
(`*_real.py` and `*_mock.py`), routed at import time via `VOICE_VBC_TRANSPORT`.

## Consequences

- Every new external dependency MUST ship a mock binding in the same PR.
- Sandbox runs are fast (no network) and deterministic (mocks consume scenario data).
- Replay (re-running a production trace through sandbox) becomes straightforward: the
  mock transport pulls recorded tool responses from the trace.

## References

- `packages/core/transport.py`
- `packages/core/state_backend.py`
- `tools/nav_tools/find_poi.py` (canonical pattern)

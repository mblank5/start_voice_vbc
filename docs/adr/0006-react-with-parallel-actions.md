# ADR 0006: ReAct with parallel actions + bounded budgets

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## Context

The System Agent's planner paradigm must be:
- **Expressive** enough to handle requests like "关窗再放首歌" (two unrelated intents) or
  "先接娃再去机场避开收费" (multi-step with constraints).
- **Bounded** — we have a hard 1500 ms end-to-end budget (ADR-0007). Unbounded ReAct loops
  are unacceptable.
- **Observable** — we need to see Thought/Action/Observation cycles in traces for debugging.

The team decided early that the paradigm must be ReAct. This ADR captures how we tame it
for car latency.

## Options considered

### Option A — Strict DAG planning (plan once, execute)
- Pros: Most predictable.
- Cons: Can't handle tool results that should influence the next step; loses ReAct's
  adaptive power.

### Option B — Unbounded ReAct
- Pros: Classic implementation.
- Cons: Violates latency budget in the long tail. Not shippable in a car.

### Option C — Bounded Parallel ReAct (our choice)
- Pros: Keeps adaptive reasoning. Parallel fan-out for independent sub-requests. Hard
  turn cap + wall-clock cap prevent runaway.
- Cons: Slightly more complex executor. We accept this cost.

## Decision

The harness runs a ReAct loop with these guardrails:
- **Turn budget**: default 3 ReAct cycles per turn, configurable per scenario, never
  unbounded.
- **Wall-clock budget**: on expiry, the loop early-stops and returns the best result so far.
- **Parallel actions**: each Thought may emit multiple Actions, dispatched concurrently.
  The dispatcher gathers all Observations before feeding back.
- **Streaming**: Observations can stream; the composer may start drafting TTS text
  before the last Observation arrives, subject to intent.

## Consequences

- Simple requests resolve in 1 cycle.
- Composite requests ("A then B") resolve in 1 cycle with 2 parallel actions when
  independent, or 2 cycles when A conditions B.
- Early stop always returns *something* (the composer has a partial-reply path).
- No framework dependency (LangGraph, AutoGen) — a ~200-line executor is enough.

## References

- `harness/react_executor.py`
- `agents/system-agent/CLAUDE.md`
- `CLAUDE.md` §4

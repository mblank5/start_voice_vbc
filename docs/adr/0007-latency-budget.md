# ADR 0007: End-to-end latency budget 1500 ms (p95)

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## Context

Voice UX in the car is unforgiving. Users perceive any reply >~1.5 s as sluggish;
>~2.5 s feels broken. We must set a budget now, before architectural choices make it
unrecoverable, and hold services to it individually.

## Decision

**End-to-end p95 ≤ 1500 ms** measured from end-of-user-speech (VAD final) to first
TTS audio frame reaching the speaker.

Per-stage budgets:

| Stage | Budget (ms) | Owner |
|---|---|---|
| VAD end-of-speech | 200 | vad-service |
| ASR partial→final | 300 | asr-service |
| Context + State fetch (parallel) | 50 | context-center, state-center |
| System planner (LLM first token + decode) | 350 | llm-inference + System Agent |
| Domain agent + tools (parallel, first useful result) | 400 | agents + tool-registry |
| System composer + TTS first chunk | 350 | llm-inference + tts-service |
| Network + buffers | 150 | gateway, edge |
| **Total** | **1500** | |

Sum is 1800. We overbook 20% because stages overlap (streaming overlaps compose/TTS,
parallel state fetch, etc.). Actual worst case without overlap would be 1800; with the
overlap we realistically hold 1500.

## Consequences

- Each service tracks its stage latency with p95/p99 dashboards.
- Breach by any service triggers alerts and is required to be mentioned in the next
  week's status.
- The ReAct executor's default wall-clock budget is 1000 ms (leaving 500 ms for IO stages).
- If adding a new agent would breach this, the ADR to add that agent must explicitly
  renegotiate the budget.

## References

- `services/README.md` latency budget table
- ADR-0006 (ReAct bounds derive from this budget)

# {{MODULE}} — Requirements

> Fill this first. The `design.md` and `tasks.md` are derived from this document.
> Keep it short. If it's longer than two pages, you're over-specifying.

## Purpose

TODO: one sentence. What does this module do, and why does it exist?

## Users

TODO: who relies on this module?
- End users (car drivers)? What scenarios?
- Other agents / services? Which ones?
- Ops / eval engineers?

## Primary scenarios

TODO: list 3–5 bullet points of the canonical scenarios this module must handle.

- Example: "User says '导航去天安门' while driving. Agent confirms destination, plans route,
  returns ETA + summary."

## Success metric

TODO: one measurable metric that tells us this module works. Must be scorable in the
sandbox or from production traces.

- Example: "For 100 representative navigation utterances, top-1 destination resolution
  correct in ≥95% and p95 end-to-end ≤1.5 s."

## Hard constraints

| Constraint | Value | Source |
|---|---|---|
| Latency budget | TODO ms | ADR-0007 |
| Memory | TODO | |
| Concurrency | TODO | |
| Determinism | TODO | |
| Dependencies | TODO | |

## Non-goals

TODO: explicit out-of-scope list. Things readers might *think* this module does.

## Risks

TODO: top 3 risks and their mitigations.

## References

- Related ADRs: TODO
- Related specs: TODO
- Upstream contracts: TODO

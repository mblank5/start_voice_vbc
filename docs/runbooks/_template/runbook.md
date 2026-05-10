# Runbook: {{SERVICE}}

> Use `/runbook {{SERVICE}}` to auto-fill what's derivable from code.
> Fill the TODO sections yourself.

## Purpose

What does this service do? One paragraph.

## Ownership

- On-call rotation: TODO
- Primary owners: TODO
- Slack / IM channel: TODO

## SLO

| Metric | Target |
|---|---|
| Availability | TODO |
| Latency p95 | TODO |
| Error rate | TODO |

## How to run locally

```bash
# TODO: exact command
uv run python -m services.{{SERVICE}}.main
```

## How to deploy

- CI pipeline: TODO
- Deploy command: TODO
- Rollback command: TODO

## Dependencies

- Upstream (things this service calls): TODO
- Downstream (things that call this service): TODO
- Data stores: TODO

## Key env vars

| Var | Purpose | Default |
|---|---|---|
| TODO | | |

## Ports

| Port | Protocol | Purpose |
|---|---|---|
| TODO | | |

## Observability

- Dashboard: TODO
- Main metrics: TODO
- Trace span kinds emitted: TODO

## Alerts

| Alert | Threshold | Runbook section |
|---|---|---|
| TODO | | |

## Common failures

### Symptom: TODO
**Likely cause:** TODO
**Diagnosis:** commands to run, logs to check
**Mitigation:** TODO
**Root fix:** TODO

(repeat per known failure mode)

## Recovery procedures

### Complete service down
TODO step-by-step

### Partial degradation (high latency)
TODO step-by-step

### Data corruption
TODO step-by-step

## Post-incident

- Write up within 48h: TODO template link
- Link findings to tasks in `docs/specs/{{SERVICE}}/tasks.md` if fixes needed.

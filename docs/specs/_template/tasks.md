# {{MODULE}} — Tasks

> Fill this after `design.md` is reviewed. Each task should be small enough that a single
> Claude Code session can complete it with a tight prompt.

## Milestones

### M1 — Skeleton wired
- [ ] Contracts extended if needed (`packages/contracts/`)
- [ ] Agent / service class exists with correct base class + CLAUDE.md
- [ ] Contract tests pass (class satisfies base)
- [ ] Registered in the relevant bootstrap (`services/tool-registry/registry_config.yaml`,
  agent harness, etc.)

### M2 — Happy path in sandbox
- [ ] Mock tools implemented
- [ ] Scenario `happy_path/{{MODULE}}.yaml` passes
- [ ] Prompt (if any) has ≥1 eval passing
- [ ] Latency microbench added

### M3 — Edge cases + integration
- [ ] Real tool impls wired (or marked NotImplemented with rationale)
- [ ] Clarification / error paths covered with scenarios
- [ ] Integration test against dev cluster

### M4 — Hardening
- [ ] Badcase scenarios from mining (if any)
- [ ] Runbook in `docs/runbooks/{{MODULE}}.md`
- [ ] Dashboard panels added to `observability/dashboards/`

## Backlog

(move items into milestones as they become ready)

- TODO

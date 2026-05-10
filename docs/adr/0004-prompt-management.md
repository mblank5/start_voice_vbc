# ADR 0004: Prompt management — git source of truth + runtime registry + CI eval gate

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## Context

Prompts are a first-class engineering artifact. They must be reviewable, versioned,
diff-able, testable, and swappable at runtime without deploy. The failure mode we want
to prevent: an engineer edits a prompt, it "seems fine" in manual testing, quality
regresses silently in prod.

## Options considered

### Option A — Git templates + in-memory registry + mandatory eval gate
- Pros: PR-reviewable, hashable, versioned. Eval gate blocks regressions. Hot reload
  via prompt-center service.
- Cons: Need to build the registry and runner. Discipline: every prompt must have an
  eval dataset.

### Option B — Langfuse-hosted prompts
- Pros: UI-editable. Good for non-engineers.
- Cons: Splits source of truth. PRs no longer capture prompt changes. Review is harder.

### Option C — Prompts in Python string literals
- Pros: Zero tooling.
- Cons: Can't A/B without a deploy. Hard to diff + review when mixed with code.

## Decision

**Option A.** Prompts live in `packages/prompts/templates/<area>/<id>.v<ver>.yaml`.
Each template declares inputs, model, content, and ≥1 eval entry. CI runs
`packages.prompts.eval_runner` on every changed prompt and blocks on threshold failure.
At runtime, `services/prompt-center` serves resolved prompts; in-memory lookup is
microseconds.

No prompt ships without an eval. A prompt with no eval is a prompt the team doesn't trust.

## Consequences

- Every team member can run `uv run python -m packages.prompts.eval_runner <id>` locally
  to check their changes.
- Adding a new prompt = new YAML + new jsonl dataset. Always both.
- Hot-reload allows emergency prompt fixes without redeploy (still goes through PR + CI).

## References

- `packages/prompts/README.md`
- `packages/prompts/templates/system_agent/planner.v1.yaml`
- `services/prompt-center/README.md`

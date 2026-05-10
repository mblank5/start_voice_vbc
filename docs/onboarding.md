# Onboarding — 30 minutes to a green run

Welcome. This document is the contract: **if you follow these steps and something fails, it's
a bug in the repo, not in you. Report it.**

## 0. Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (package manager)
- Docker (for local platform services later)
- Access to the internal cluster (for LLM / ASR / TTS services — not needed for sandbox)
- Claude Code configured with GLM-4.5 as the model

## 1. Clone and install (5 min)

```bash
git clone git@github.com:<org>/voice-vbc.git
cd voice-vbc
uv sync
```

## 2. Read these, in this order (10 min)

1. Root `README.md` — what we're building, at a glance.
2. Root `CLAUDE.md` — **team rules**. Loaded by Claude Code every session.
3. `docs/adr/README.md` — the seven architectural decisions that shape everything.
4. `services/README.md` — the 10 services and their latency budgets.

Don't try to read the code yet. Read the docs first.

## 3. Run the sandbox dry-run (2 min)

```bash
uv run python -m sandbox.runtime \
    --scenario sandbox/scenarios/nav_complex_multi_turn.yaml \
    --dry-run
```

Expected: JSON summary of the scenario. If this fails, stop and ping #voice-vbc-dev.

## 4. Run the tests (3 min)

```bash
uv run pytest -q
```

All green? You're fully set up.

## 5. Pick your first task (10 min)

Open a spec in `docs/specs/<your-module>/tasks.md`. Find a task tagged `M1` (skeleton
milestone). Claim it in your team's channel.

Before writing any code, open the module's `CLAUDE.md`. It tells you what this module
does, its latency budget, and what's forbidden.

## 6. Make a change

The vibe-coding loop:

```
┌─ (1) read relevant files — use `/read` or `grep` ──┐
│                                                    │
│   (2) if the task is >1 day → `/new-spec` first    │
│                                                    │
│   (3) small diff (<200 lines) via Claude Code      │
│                                                    │
│   (4) `/review-pr` — self-review against standards │
│                                                    │
│   (5) `uv run pytest -q` — tests pass              │
│                                                    │
│   (6) open PR; description links ADRs + prompts    │
└────────────────────────────────────────────────────┘
```

## 7. Your first PR

Your first PR should be boring: pick one TODO in a CLAUDE.md or README, fix it, open a
PR. This exercises the full flow with low stakes.

## Where things live

| Want to... | Go to... |
|---|---|
| Add a new agent | `/new-agent <name>`, then fill `docs/specs/<name>-agent/` |
| Add a new tool | `/new-tool <category> <name>`, then edit the two impls |
| Add a sandbox scenario | `/new-scenario <slug>` |
| Change a prompt | `packages/prompts/templates/<area>/<id>.v<ver>.yaml`, bump `version` |
| Decide something architectural | `/write-adr <title>` |
| Investigate a prod badcase | `/mine-badcase <trace-id>` |
| Write a runbook | `/runbook <service>` |

## Glossary

See root `CLAUDE.md` §9. If a term is missing, add it in your next PR.

## Help

- Team channel: #voice-vbc-dev
- Architecture questions: tag the ADR authors listed in the relevant `docs/adr/*.md`
- "I'm blocked on access to X": post in channel, mention on-call

## Before you leave (hand-off checklist)

Any time you plan to be away >3 days:

- [ ] Assigned tasks have a status comment or are reassigned.
- [ ] Your in-flight PRs have enough description that a teammate can pick them up.
- [ ] Your interesting prompts are in `docs/prompts_archive/`.
- [ ] Any prod findings you haven't yet converted to badcases — at least filed as issues.

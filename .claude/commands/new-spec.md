---
description: Generate a new module spec (requirements / design / tasks) under docs/specs/<module>/
argument-hint: <module-name>
---

Create a new spec for module `$ARGUMENTS` under `docs/specs/$ARGUMENTS/`.

Steps:
1. First check whether `docs/specs/$ARGUMENTS/` already exists. If yes, stop and tell the user.
2. Copy the three files from `docs/specs/_template/` into `docs/specs/$ARGUMENTS/`:
   - `requirements.md`
   - `design.md`
   - `tasks.md`
3. Replace `{{MODULE}}` with `$ARGUMENTS` in all three files.
4. In `requirements.md`, ask me interactively for:
   - One-sentence purpose
   - Primary user scenario (1-3 bullets)
   - Success metric (measurable)
   - Hard constraints (latency, memory, dependencies)
5. Fill in what you learn from me, leave the rest as `TODO:` markers.
6. Do NOT fill `design.md` or `tasks.md` yet — those are for the next iteration after requirements are reviewed.
7. Show me the final `requirements.md` and remind me to open a PR tagged `spec:$ARGUMENTS`.

Rules:
- Do not write any implementation code. This command is docs-only.
- Do not invent requirements I didn't state. If something is unclear, ask.

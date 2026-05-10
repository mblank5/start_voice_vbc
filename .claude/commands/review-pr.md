---
description: Self-review the current branch against team standards before requesting human review
---

Self-review the current branch. Run against the uncommitted + committed changes on this branch vs `main`.

Produce a report with the following sections. Do not skip any — mark N/A if truly not applicable.

### 1. Scope check
- List every file changed. For each, in one line, say why it changed.
- Flag files that look unrelated to the stated PR purpose.

### 2. Contract compliance
- Are all new/changed `packages/contracts/` schemas accompanied by impl updates?
- Are any impls referencing contract fields that don't exist?
- Any agent-to-agent message that bypasses the contracts layer?

### 3. Performance rules (see root `CLAUDE.md` §3)
- Any sync IO on hot path?
- Any stdlib `json` in hot path?
- Any new `httpx.Client` per call?
- Any non-streaming LLM call?
- Any pickle?
- Any `print` or unstructured log?
- If this change touches the hot path, is there a microbench?

### 4. ReAct constraints (§4)
- Any unbounded loops in the planner?
- Any blocking tool call without timeout?

### 5. Prompt changes
- List any `packages/prompts/templates/*.yaml` changed.
- For each: is the `version` bumped? Does its eval still pass? (Run `uv run python -m packages.prompts.eval <id>` for each.)

### 6. Tests
- What tests were added / changed?
- Run `uv run pytest -q`. Report failures.
- Run `uv run ruff check .` and `uv run mypy packages agents harness`. Report failures.

### 7. Docs
- New module → does `docs/specs/<module>/` exist and match the code?
- New decision → does a `docs/adr/*.md` exist?
- Glossary terms introduced? Added to root `CLAUDE.md` §9?

### 8. Forbidden patterns (§8)
- Any violation? List them.

### 9. Final verdict
- `READY` / `NEEDS_WORK` with numbered list of required fixes.

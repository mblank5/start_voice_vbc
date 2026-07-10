# 2026-05-14 Project Review

Reviewer: Codex
Branch reviewed: `phase-0-skeleton` at `5592272`
Scope: full repository review across architecture rules, local verification, CI posture, packaging, core runtime, tests, docs, and web demo.

## Executive Summary

The Phase 0 skeleton has a coherent contract-first shape and the sandbox regression suite is green through the CI-style path. The main blocker is release hygiene: the documented `uv run ...` developer path failed before test collection because the root uv workspace matched directories that are not workspace packages. This PR fixes that workspace member list and records the broader review findings.

The project should not be treated as ready for strict CI gating yet. `ruff check .` and strict `mypy packages agents harness` still fail on pre-existing style and typing debt, and CI currently marks both as warn-only. Those are acceptable for a skeleton branch only if tracked as explicit cleanup work before production milestones.

## Validation Performed

| Command | Result | Notes |
|---|---:|---|
| `uv run pytest -q` | Passed after this PR | Initially failed on uv workspace parsing; after workspace/source fix: `37 passed, 2 skipped in 0.31s`. |
| CI-style venv setup with direct `uv pip install ...` | Passed | First attempt hit a transient TLS EOF while downloading `pydantic-core`; retry succeeded. |
| `PYTHONPATH=. pytest -q` | Passed | `37 passed, 2 skipped in 0.61s`. |
| `ruff check .` | Failed | 48 findings, mostly import sorting and autofixable hygiene; also unused imports and one `B027`. |
| `mypy packages agents harness` | Failed | 22 strict typing errors across 14 files. |
| `/review-pr` checklist | Completed manually | This file follows `.claude/commands/review-pr.md` sections for repository-level review. |

## Findings

### P0 - Documented uv workflow was unusable

The root `pyproject.toml` declared `members = ["packages/*", "agents/*", "services/*"]`, but most `agents/*` and all `services/*` directories are Phase 0 skeleton folders without `pyproject.toml`. As a result, `uv run pytest -q` failed during workspace discovery before tests ran.

Impact: the README and Makefile validation path was broken for new contributors and local agents.

Resolution in this PR: narrow `[tool.uv.workspace].members` to directories that currently contain `pyproject.toml`, and add matching `tool.uv.sources` entries for internal workspace packages.

### P1 - CI is green only because lint and type checks are warn-only

`.github/workflows/ci.yml` runs tests as required, but `ruff check` and `mypy` both use `continue-on-error: true`. Local validation shows those checks still fail.

Impact: regressions in import hygiene, unused code, and strict typing can continue landing without blocking PRs.

Recommended next step: create a dedicated cleanup PR that first runs `ruff check . --fix`, then fixes the remaining manual lint and mypy issues, then removes warn-only mode in CI.

### P1 - Strict mypy baseline is not credible yet

Representative failures:

- `packages/prompts/eval_runner.py` and `harness/tracing.py` use `callable` as a type instead of `typing.Callable`.
- Several metrics and agent files use bare `dict` under `strict = true`.
- `packages/prompts/registry.py` lacks `types-PyYAML`.
- `harness/react_executor.py` and `harness/tests/test_react_executor.py` have unused or incomplete `type: ignore` comments.

Impact: the repository advertises strict typing, but the checked source set is not type-clean.

### P1 - Ruff baseline contains both mechanical and semantic hygiene debt

Most ruff findings are import sorting and modern typing autofixes. A few are more meaningful:

- `agents/system_agent/agent.py` imports unused `TraceId`.
- `packages/core/inproc_transport.py` imports unused `ToolNotFound`.
- `eval/metrics/plan_metrics.py` imports unused `orjson`.
- `packages/core/llm_client.py` triggers `B027` for an empty method on an ABC without `@abstractmethod`.
- `sandbox/mock_llm.py` has a `PERF401` hot-path-adjacent list building warning.

Impact: lint signal is currently noisy, which weakens review confidence on future PRs.

### P2 - Packaging metadata is still Phase 0-level

The subproject `pyproject.toml` files declare distribution names such as `voice-vbc-contracts`, but the import layout is still repository-relative (`packages.contracts`, `packages.core`, etc.). Current tests rely on `PYTHONPATH=.` rather than installed distributions.

Impact: editable installs and future publishing may expose packaging mismatches once the workspace issue is resolved.

Recommended next step: decide whether the package namespace is `packages.*` for monorepo-only use or `voice_vbc_*` for installable distributions, then align build metadata and imports.

### P2 - Contract and trace principles are present but not fully enforced

The codebase has good contract placement under `packages/contracts/`, structured trace models, ReAct step records, and sandbox assertions. However, enforcement is still mostly social:

- No CI job checks that contract changes update implementations.
- Prompt eval requirements are documented, but no prompt eval gate is wired into CI.
- Trace completeness is not audited across every turn path.

Impact: the architecture principles in `CLAUDE.md` are correct, but future changes can bypass them without a machine-checkable failure.

## Positive Observations

- The main ReAct loop is bounded by `max_cycles`, matching ADR-0006.
- Dispatcher fan-out uses structured concurrency through `anyio.create_task_group`.
- Sandbox tests cover MVP end-to-end, scenario schema validation, and parallel vehicle/music behavior.
- PR template and CODEOWNERS encode much of the intended review discipline.
- The web demo is isolated under `web/` and does not require secrets in the repository.

## Review Conclusion

Status: `NEEDS_WORK` for production readiness, but this review PR is safe to merge as a project-health baseline plus a local workflow fix.

Recommended follow-up order:

1. Make `ruff check .` blocking after a cleanup PR.
2. Make `mypy packages agents harness` blocking after strict typing cleanup.
3. Align packaging/import strategy for workspace members.
4. Add CI checks for prompt evals and contract-change coverage.
5. Add a lightweight trace audit over sandbox scenarios.

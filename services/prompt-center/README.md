# prompt-center

Runtime prompt resolution. Source-of-truth is git (`packages/prompts/templates/*.yaml`).
This service serves resolved prompts to agents at runtime.

## Responsibilities

- Load git-sourced `PromptTemplate`s at boot (via `packages.prompts.load_default_registry`)
- Serve `GET /v1/prompts/{id}?version=X.Y.Z`
- Support hot reload via `POST /v1/prompts/reload` (rolling, no downtime)
- Support A/B by returning a version chosen per-session (hash-based)

## Interface

HTTP:
- `GET  /v1/prompts/{id}` → latest
- `GET  /v1/prompts/{id}?version=X.Y.Z` → pinned
- `POST /v1/prompts/reload`
- `GET  /v1/prompts` → manifest (id → versions)

## SLO

- Lookup p95 ≤ 2 ms (in-memory)
- Reload: non-blocking; old dict served until new dict is ready

## Key env

`PROMPT_CENTER_URL`

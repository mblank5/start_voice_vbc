# voice-vbc — Team Rules for Claude Code + GLM-4.5

> This file is **always loaded** by Claude Code in every session. Every engineer, every agent, every PR must follow it.
> If a rule here conflicts with something you want to do, **stop and open an ADR instead**.

---

## 1. What we are building

A production-grade in-vehicle voice assistant:

- **1 System Agent** plans + composes final TTS reply
- **6 domain agents**: `nav` / `vehicle` / `music` / `wiki` / `memory` / `manual-qa`
- **Planning paradigm**: ReAct with **bounded turns** + **parallel actions** + **wall-clock budget**
- **Models** (self-hosted on 10×H200): Qwen3-ASR, Qwen3-TTS, Qwen3-35B-A3B
- **Deployment**: cloud services + 2 bench head-units (car HMI)

Non-goals right now: mobile app, voice cloning, offline-only mode.

---

## 2. Four architectural principles (do not violate)

1. **Contract-first** — Agent↔Agent, Agent↔Tool, Agent↔State, Edge↔Cloud: schema before code. All schemas live in `packages/contracts/`.
2. **Everything is a Trace** — Every interaction emits one structured trace (input, plan, tool calls, state snapshots, output, scores). The same trace powers debugging, eval, replay, labeling, regression.
3. **Prompts are code** — Each prompt has `id`, `semver`, `hash`, and its own eval set. Changing a prompt requires its eval to pass in CI.
4. **Sandbox-first** — A new agent or tool must run green in `sandbox/` before it touches the real pipeline.

---

## 3. Performance rules (mandatory, repo is perf-sensitive)

- **Async everywhere on hot path.** `asyncio` + `uvloop`. No sync HTTP, no sync file IO, no `time.sleep` in request path.
- **Pydantic v2 only.** Use `model_validate` / `model_dump`, not v1 APIs.
- **JSON → `orjson`.** Never use stdlib `json` on hot path.
- **HTTP → `httpx.AsyncClient` with connection pool.** Never create a client per request.
- **LLM calls are streamed by default.** Unless explicitly batched for offline use.
- **No pickle on the wire.** Ever.
- **Logging is structured.** Use `structlog`. No `print`, no f-string logs without fields.
- **Hot-path data structures**: prefer `dict` lookup over list scan. Prefer tuple over dict for fixed-shape records.
- **Rust is allowed** for gateway / state-center / telemetry-collector / audio forwarders. Everything else is Python unless there is an ADR.

If a code change adds latency on the hot path, the PR must include a before/after microbench.

---

## 4. ReAct planning — hard constraints

The System Agent uses ReAct, but with these non-negotiable guardrails:

- **Turn budget**: default 3 Thought-Action-Observation cycles. Configurable per scenario, never unbounded.
- **Wall-clock budget**: soft-timeout triggers `early_stop` and returns the best partial answer. Never block on a tool beyond budget.
- **Parallel actions**: one Thought may produce multiple Actions that run concurrently. Harness fans out, fans in, and feeds all observations back in one turn.
- **Streaming**: the composer may start emitting TTS text while the last observation is still arriving, if the plan permits.

See `docs/adr/0006-react-with-parallel-actions.md`.

---

## 5. Directory map (where things live)

```
packages/contracts/     all schemas (pydantic v2)
packages/core/          base classes + transport abstraction
packages/prompts/       prompt templates + registry + evals
harness/                ReAct executor, dispatcher, session
services/               independently deployable services
agents/                 system-agent + 6 domain agents
tools/                  tool implementations (real + mock)
sandbox/                scenarios, replay, batch runner
eval/                   datasets, metrics, badcase miner, auto-labeler
edge/                   bench head-unit bridge, audio IO, state sync client
observability/          dashboards, alerts, tracing conventions
infra/                  k8s, CI, scripts
docs/adr/               architecture decision records
docs/specs/             per-module requirements/design/tasks
docs/runbooks/          ops runbooks
```

---

## 6. How we vibe-code (Claude Code + GLM-4.5)

### Before you start any task

1. **Read first, write second.** Use `read` / `grep`. Do not generate from memory.
2. **Check the relevant `CLAUDE.md`.** Each module has one. It overrides nothing but narrows context.
3. **If the task spans >1 day or >1 module → write a spec first** in `docs/specs/<module>/`.
4. **If the task introduces a cross-cutting decision → write an ADR first** in `docs/adr/`.

### While coding

- Keep each turn's diff **< ~200 lines**. Split otherwise.
- Update `contracts/` **before** updating implementations.
- New dependency? Discuss in PR before adding.
- Reference the ADR id in code comments when implementing an architectural decision.

### On PR

- PR description must include:
  1. What changed (bullet)
  2. Which ADR(s) / spec(s) it implements
  3. Key prompt(s) used if the change was vibe-coded (paste or link to `docs/prompts_archive/`)
  4. Latency impact on hot path (if any)
- Run `/review-pr` before asking humans to review.

---

## 7. GLM-4.5 specific notes

- GLM tends to degrade on very long context. Keep module `CLAUDE.md`s tight; they stack.
- GLM occasionally invents function signatures. After any generated code, **always run the file through `grep` to verify imported names actually exist.**
- Tool calling stability is fine for ≤5 tools in a prompt. For bigger menus, summarize first.
- When GLM is asked to refactor, it likes to rewrite the world. Constrain scope explicitly: "only touch file X, only function Y".

---

## 8. Forbidden (until an ADR says otherwise)

- LangChain / LangGraph / any heavyweight agent framework in the hot path
- Global mutable state across modules
- Writing to `contracts/` without updating all implementations in the same PR
- Silent exceptions (`except:` / bare `except Exception: pass`)
- Committing secrets, `.env`, trace dumps, audio samples > 1MB
- Editing another team's agent without their review

---

## 9. Glossary (single source of truth)

- **System Agent** — the single main agent that plans and composes. Not "main agent" / "master agent".
- **Domain Agent** — specialized agent (nav / vehicle / music / wiki / memory / manual-qa).
- **Tool** — an atomic capability callable by an agent. Registered in `tool-registry`.
- **Session** — one user interaction; may contain multiple turns.
- **Turn** — one (user utterance → assistant reply) cycle.
- **ReAct cycle** — one Thought → Action(s) → Observation step inside a turn.
- **Persona** — user-configurable personality profile of the assistant.
- **Long-term memory** — user attributes, relationships, preferences.
- **Episodic memory** — things that happened before (events, locations, times).
- **Scenario** — a YAML script driving the sandbox (mock state + scripted events + expected behavior).
- **Trace** — one structured record of a full turn; primary artifact of observability.

If a term is missing, add it here in the same PR that introduces it.

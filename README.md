# voice-vbc

In-vehicle voice assistant. Multi-agent. ReAct-based. Self-hosted on 10×H200.

> **New to the repo?** Start with [`docs/onboarding.md`](docs/onboarding.md) — 30 minutes to your first green run.
>
> **Using Claude Code?** Read [`CLAUDE.md`](CLAUDE.md) — team rules, loaded automatically every session.

---

## Architecture at a glance

```
    mic ──► VAD ──► ASR ──► ┌─────────────────────────────┐ ──► TTS ──► speaker
                            │        System Agent         │
                            │   (ReAct: plan + compose)   │
                            └────────────┬────────────────┘
                                         │ parallel fan-out
        ┌──────────┬──────────┬──────────┼──────────┬──────────┬──────────┐
        ▼          ▼          ▼          ▼          ▼          ▼          ▼
       nav      vehicle     music       wiki      memory    manual-qa   ...
        │          │          │          │          │          │
        └──────────┴──────────┴──────────┴──────────┴──────────┘
                                │  (tools via Tool Registry / MCP Hub)
                                ▼
                   ┌─────────────────────────────┐
                   │  State Center   Context C.  │
                   │  Prompt Center  Telemetry   │
                   └─────────────────────────────┘
```

## Repo layout

See [`CLAUDE.md` §5](CLAUDE.md).

## Core design choices

| Topic | Decision | ADR |
|---|---|---|
| Agent protocol | MCP with local extensions | [0001](docs/adr/0001-mcp-as-agent-protocol.md) |
| Sim/Prod parity | Transport-agnostic interfaces + dual bindings | [0002](docs/adr/0002-transport-agnostic-sim-prod.md) |
| Trace backend | Langfuse (self-hosted) | [0003](docs/adr/0003-langfuse-as-trace-backend.md) |
| Prompt mgmt | Git-source + runtime center + CI eval gate | [0004](docs/adr/0004-prompt-management.md) |
| Edge/cloud state | WebSocket + versioned events + snapshot | [0005](docs/adr/0005-edge-cloud-state-sync.md) |
| Planning | ReAct with parallel actions + budgets | [0006](docs/adr/0006-react-with-parallel-actions.md) |
| Latency budget | 1500 ms end-to-end | [0007](docs/adr/0007-latency-budget.md) |

## Quickstart

```bash
# 1. install
uv sync

# 2. bring up local dependencies (tool-registry, state-center, prompt-center, langfuse)
make dev-up

# 3. run sandbox with an example scenario
python -m sandbox.runtime --scenario sandbox/scenarios/nav_complex_multi_turn.yaml
```

## Status

Phase 0 — skeleton only. No agent has real logic yet. See `docs/specs/` for per-module plans.

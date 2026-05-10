# ADR — Architecture Decision Records

One file per decision. Numbered zero-padded to 4 digits. Status: `Proposed` → `Accepted`
→ (`Superseded` by another ADR). Never delete or edit an accepted ADR in-place; supersede.

## Index

| # | Title | Status |
|---|---|---|
| [0001](0001-mcp-as-agent-protocol.md) | MCP with local extensions as the agent/tool protocol | Accepted |
| [0002](0002-transport-agnostic-sim-prod.md) | Transport-agnostic interface for sim/prod parity | Accepted |
| [0003](0003-langfuse-as-trace-backend.md) | Langfuse as the LLM trace backend | Accepted |
| [0004](0004-prompt-management.md) | Prompt management — git + registry + CI eval gate | Accepted |
| [0005](0005-edge-cloud-state-sync.md) | Edge/cloud state sync via WebSocket + versioned events | Accepted |
| [0006](0006-react-with-parallel-actions.md) | ReAct with parallel actions + bounded budgets | Accepted |
| [0007](0007-latency-budget.md) | End-to-end latency budget 1500 ms (p95) | Accepted |

## How to add one

Use `/write-adr <title>`. The command drafts the file with the next number and the
standard sections (Context, Options, Decision, Consequences, References). Fill it in
interactively; leave Status as Proposed until team review in PR.

## What counts as "needing an ADR"

- A choice of protocol, framework, datastore, or vendor that other modules must know
  about.
- A choice that eliminates an option (e.g., "we won't use LangGraph").
- A change to an existing ADR's constraints (supersedes).
- A new cross-module convention.

Small, local decisions don't need ADRs. Spec documents in `docs/specs/` cover those.

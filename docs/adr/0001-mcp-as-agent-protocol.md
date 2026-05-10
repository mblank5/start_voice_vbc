# ADR 0001: MCP with local extensions as the agent/tool protocol

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## Context

We need one protocol for three kinds of traffic:
1. System Agent ↔ Domain Agents (per-turn dispatch, sometimes streaming).
2. Agents ↔ Tool Registry (discover + call tools).
3. (Implicitly) a registry where new tools can be added without touching the planner.

The protocol must be simple, language-agnostic, and not tie us to any agent framework.

## Options considered

### Option A — MCP (Model Context Protocol) with voice-vbc extensions
- Pros: Well-specified tool discovery + call shape. LLM tool-calling integrations exist.
  Easy to expose tools to other teams later.
- Cons: MCP doesn't cover Agent-to-Agent dispatch shape directly; we need a thin wrapper.

### Option B — OpenAI-style function calling baked into the planner
- Pros: Simplest possible. LLM already knows the shape.
- Cons: Couples the planner tightly to tool surface. Streaming, parallel calls, and
  budget fields all require one-off extensions anyway.

### Option C — Custom JSON-RPC
- Pros: Total freedom.
- Cons: We'd reinvent the discovery + spec format that MCP already provides.

## Decision

**MCP is the wire shape for tool traffic.** We extend `ToolSpec` with voice-vbc-specific
fields (`idempotent`, `requires_state`, `latency_budget_ms`, `owner_team`) but keep the
call/result envelopes compatible.

**Agent-to-agent traffic uses our own `AgentRequest` / `AgentResponse` / `AgentStreamChunk`
/ `AgentCancel`** defined in `packages/contracts/agent_protocol/`. This carries budgets,
context refs, and intent hints that MCP doesn't model.

Both live in `packages/contracts/` and are versioned together.

## Consequences

- New tools register a ToolSpec with the Tool Registry; agents declare subscriptions in
  `tools_menu.py`.
- Prompt templates render the MCP-style tool schema for LLM consumption directly from
  `ToolSpec` — no duplicated docs.
- If we ever want to expose tools to external teams, MCP gives us that for free.

## References

- `packages/contracts/tool_protocol/spec.py`
- `packages/contracts/agent_protocol/messages.py`
- `services/tool-registry/README.md`

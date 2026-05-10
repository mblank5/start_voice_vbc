# harness/

Agent runtime. Glues System Agent's planner/composer to Domain Agents via the Transport seam.

## Responsibilities

1. **Session lifecycle** — create on VAD wake, tear down on end-of-conversation or timeout.
2. **Turn orchestration** — per utterance, open a root TURN span, invoke the System Agent, close the span.
3. **ReAct execution** — bounded Thought→Actions→Observations cycles with per-cycle budget checks.
4. **Parallel dispatch** — one Thought may produce N Actions; dispatcher fans out, fans in, preserves order.
5. **Barge-in / cancellation** — session-level cancel scope propagates to all in-flight tasks.
6. **Tracing** — emit spans for TURN / SYSTEM_PLAN / SYSTEM_COMPOSE / REACT_CYCLE / AGENT_CALL.

## What harness is NOT

- Not an LLM client. LLM calls live in `services/llm-inference` and are used by the System
  Agent's planner.
- Not a tool runner. Tools live in `tools/` and execute inside the tool-registry service.
- Not a framework. If you find yourself writing general-purpose middleware here, push it to
  `packages/core` or pull it into the System Agent.

## Why not LangGraph / LangChain

See ADR-0006. Short version: our planner logic is small (~200 LOC), our non-functional
requirements (budgets, cancellation, streaming, parallel fan-out) are strict, and we can't
afford hidden latency or opaque behavior on the hot path.

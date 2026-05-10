# agents/system-agent — scope guide

Scope only this agent. Root `CLAUDE.md` still applies.

## Single responsibility

Plan → dispatch → compose. Never talks to tools directly; routes through Domain Agents.

## Latency budget

- Planner LLM call: ≤ 250 ms (first token)
- Per ReAct cycle: ≤ 450 ms including fan-out
- Composer first TTS text chunk: ≤ 150 ms after last observation

## Sub-structure

```
system-agent/
├── agent.py            # SystemAgent class; wires planner + executor + composer
├── planner/            # Thought+Actions generation (uses `system_agent.planner` prompt)
├── composer/           # Final TTS reply generation (persona-aware)
├── persona/            # Persona definitions + resolution
└── prompts/            # Agent-private prompt snippets (not the planner prompt itself —
                        #   that lives in packages/prompts/templates/system_agent/)
```

## Forbidden

- Blocking on a single Domain Agent if others have useful partial results (use `anyio.race`).
- Adding retries in the planner. Retries, if any, live in Domain Agents.
- Calling `llm-inference` outside the planner/composer modules.

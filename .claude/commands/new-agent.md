---
description: Scaffold a new domain agent under agents/<name>/
argument-hint: <agent-name>
---

Scaffold a new domain agent named `$ARGUMENTS` under `agents/$ARGUMENTS-agent/`.

Prerequisites to verify before generating:
1. `agents/$ARGUMENTS-agent/` does not already exist.
2. `docs/specs/$ARGUMENTS-agent/requirements.md` exists and is not empty (agent must have a spec first — if missing, stop and tell me to run `/new-spec $ARGUMENTS-agent` first).
3. `packages/contracts/` defines any new message types this agent needs (ask me if unsure, do not invent).

Generate the following files (all as minimal skeletons, no business logic):

```
agents/$ARGUMENTS-agent/
├── CLAUDE.md              # scope: only this agent; references root CLAUDE.md
├── README.md              # one paragraph + how to run in sandbox
├── pyproject.toml         # depends on packages/core and packages/contracts
├── __init__.py
├── agent.py               # class {Name}Agent(BaseAgent), no-op handle()
├── tools_menu.py          # list of tool ids this agent subscribes to (initially empty)
├── prompts/               # agent-specific prompts (empty)
└── tests/
    └── test_contract.py   # verifies the agent implements BaseAgent correctly
```

Content rules:
- `agent.py` must import `BaseAgent` from `packages.core.agent_base` and only implement the minimal abstract methods. No logic.
- `tools_menu.py` must have a typed list: `TOOLS: list[str] = []`.
- `CLAUDE.md` must include: agent's single responsibility, its tool subscriptions, its latency budget, and forbidden behaviors.
- `tests/test_contract.py` must pass against the current `BaseAgent`.

After generation:
- Run `uv run pytest agents/$ARGUMENTS-agent -q` to confirm tests pass.
- Show me the tree and ask me to create a spec task list (`/new-spec $ARGUMENTS-agent` if not already done, else update the existing `tasks.md`).

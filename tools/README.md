# tools/

Tool implementations. Every tool has two bindings:
- **real** — production (talks to actual APIs, CAN bus, etc.)
- **mock** — sandbox (deterministic, scenario-driven)

Both implement the same `BaseTool` interface. Which one the Tool Registry loads is decided
at boot from `VOICE_VBC_TRANSPORT` / env. Agent code never sees the difference.

## Layout

```
tools/
├── <category>/                    # e.g. nav_tools, vehicle_tools
│   ├── __init__.py                # category package + registry hook
│   ├── registry.py                # `register(registry)` — all tools in this category
│   ├── <tool_name>.py             # router — selects real or mock at import time
│   ├── <tool_name>_real.py        # real impl (skeleton in Phase 0)
│   ├── <tool_name>_mock.py        # mock impl (skeleton in Phase 0)
│   └── tests/
│       └── test_<tool_name>.py    # contract tests covering both impls
```

## Naming

- Tool ids are `<category>.<name>`, e.g. `nav.find_poi`, `vehicle.window_set`.
- Python module names are snake_case matching the tool name.
- Categories match agent scope: `nav_tools`, `vehicle_tools`, `music_tools`, `wiki_tools`,
  `memory_tools`, `manual_tools`.

## Rules

1. Tools are **stateless**. State comes in via `ToolContext.state` or `ToolCall.arguments`.
2. Tools **never raise** for tool-level failures — return `ToolResult` with a non-OK status.
   Only infrastructure failures (malformed call, unreachable dependency) may bubble up.
3. Mock impls must be **deterministic**. No `random` without seed, no `time.now()`.
4. Tool-level `latency_budget_ms` is informational for the planner; the registry enforces
   a hard cutoff at `call.wall_ms`.
5. Real and mock must have the **same ToolSpec**. Diffs in behavior belong in scenario
   payloads, not in the spec.

See `nav_tools/find_poi.py` for the canonical template.

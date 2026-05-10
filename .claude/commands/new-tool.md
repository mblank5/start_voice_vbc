---
description: Scaffold a new tool with real + mock implementations under tools/<category>/
argument-hint: <category> <tool_name>
---

Arguments: `$ARGUMENTS` should be two tokens: `<category> <tool_name>` (e.g. `nav_tools find_poi`).

Scaffold a tool `<tool_name>` under `tools/<category>/` with both real and mock implementations.

Steps:
1. Parse `$ARGUMENTS` into `category` and `tool_name`. If two tokens not provided, stop and ask.
2. If `tools/<category>/` does not exist, create it with an `__init__.py` and a `registry.py` that registers all tools in this category with the Tool Registry.
3. Generate:
   ```
   tools/<category>/
   ├── __init__.py
   ├── <tool_name>.py       # imports from .real or .mock based on VOICE_VBC_TRANSPORT
   ├── <tool_name>_real.py  # real impl skeleton
   ├── <tool_name>_mock.py  # mock impl skeleton (deterministic, scenario-driven)
   └── tests/test_<tool_name>.py
   ```
4. Both impls must implement the same `BaseTool` interface from `packages.core.tool_base`.
5. Define the tool's input/output schema in `packages/contracts/tool_protocol/<category>/` using pydantic.
6. Ensure the tool declares: `name`, `description`, `latency_budget_ms`, `idempotent: bool`, `requires_state: list[str]`.

Do NOT implement the real logic. Leave a `NotImplementedError` with a TODO referencing the relevant spec.

Remind me:
- The tool must be registered in the Tool Registry at boot (edit `services/tool-registry/registry_config.yaml`).
- The agent that uses it must add its id to its `tools_menu.py`.

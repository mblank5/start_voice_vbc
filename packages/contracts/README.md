# contracts/

**The single source of truth for every boundary in the system.**

Any message that crosses a boundary — Agent↔Agent, Agent↔Tool, Agent↔State, Edge↔Cloud,
code↔trace — is defined here as a Pydantic v2 model. Nothing else.

If you need to send a new kind of message, **add the schema here first**, in the same PR as the
code that uses it. No "temporary dict" allowed.

## Layout

```
packages/contracts/
├── agent_protocol/      # messages between System Agent and Domain Agents
├── tool_protocol/       # tool call / response envelopes (MCP-compatible)
├── state_schema/        # vehicle + user + session state
├── context_schema/      # conversation context, persona, memories
├── telemetry_schema/    # trace / span / metric records
└── common/              # shared primitives (IDs, timestamps, enums)
```

## Rules

1. **Pydantic v2.** Use `model_config = ConfigDict(frozen=True, extra="forbid")` on everything.
2. **Forward-compat first.** Adding optional fields is allowed; removing or renaming requires a versioned schema + migration ADR.
3. **No behavior.** Contracts are data, not logic. No `@validator` with side effects, no network calls.
4. **ID types are `NewType`.** Never pass bare `str` for things like `TraceId`, `SessionId`.
5. **Timestamps are UTC integer milliseconds** (`int`, not `datetime`) on the wire — cheaper to serialize, unambiguous across edge+cloud.
6. **Enums are string-valued** for readability in traces.

## Versioning

Each subpackage has a `_version.py` exporting `SCHEMA_VERSION = "x.y.z"`. Bump per semver:
- **patch** — new optional field
- **minor** — new model / new enum variant
- **major** — breaking (requires ADR + migration plan)

The top-level `packages/contracts/_version.py` is the aggregate version consumers pin against.

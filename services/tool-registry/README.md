# tool-registry

MCP Hub. The only place tools are called from. Agents never invoke tool implementations
directly — they send `ToolCall` envelopes through the registry.

## Responsibilities

1. Load `ToolSpec` definitions at boot from `registry_config.yaml` + plugin discovery.
2. Validate `ToolCall.arguments` against `ToolSpec.params`.
3. Enforce per-tool wall-clock budget (`ToolCall.wall_ms`).
4. Authorize: caller agent ↔ tool permission matrix.
5. Route to the real or mock impl per `VOICE_VBC_TRANSPORT`.
6. Emit `TOOL_CALL` spans.

## Interface

HTTP:
- `POST /v1/tools/call` → `ToolResult`
- `GET  /v1/tools` → list of `ToolSpec`
- `POST /v1/tools/batch` → parallel dispatch (used by composer-time tool calls)

## SLO

- Registry overhead per call (validation + routing): p95 ≤ 5 ms
- Availability: 99.9%

## Key env

`TOOL_REGISTRY_URL`

## TODO in Phase 1

- Permission matrix format
- Per-tool circuit breaker
- Result caching for idempotent tools with low change rate

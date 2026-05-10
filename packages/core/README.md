# core/

Abstract base classes and the transport seam. **No network calls. No dependencies on concrete
services.** Everything here is importable in a sandbox with zero external infrastructure.

## What lives here

| Module | Purpose |
|---|---|
| `agent_base` | `BaseAgent` — the contract every agent (System + Domain) must satisfy. |
| `tool_base` | `BaseTool` — the contract every tool impl (real or mock) must satisfy. |
| `state_backend` | `StateBackend` — state read/subscribe interface. Real & mock implementations live elsewhere. |
| `transport` | `Transport` — HTTP (prod) and in-process (sandbox) implementations bind to the same interface. |
| `budget` | Wall-clock budget helper used by harness and agents for early-stop logic. |
| `errors` | Typed exceptions used across the stack. |

## The transport seam

This is the single mechanism that guarantees **sandbox parity with production**:

```
Agent code ──► Transport (abstract)
                ├─ HttpTransport        (prod: real HTTP to other services)
                └─ InProcTransport      (sandbox: direct coroutine calls, same process)
```

Agents never import `httpx` directly. They never import another agent directly. They get a
`Transport` from their harness and use it. Swapping transports is a single line in the bootstrap.

See `docs/adr/0002-transport-agnostic-sim-prod.md`.

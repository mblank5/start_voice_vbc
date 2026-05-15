"""Transport abstraction.

Two concrete implementations bind to this interface:
- `HttpTransport` — production; uses `httpx.AsyncClient` with connection pool.
- `InProcTransport` — sandbox; routes calls to in-process agent/tool instances via coroutine.

Agents and harness code take a `Transport` as a constructor dependency and never touch
concrete implementations directly. See ADR-0002.

Two call surfaces:
1. `call_agent(request)` — dispatches an `AgentRequest` to the named agent; awaits `AgentResponse`.
2. `call_tool(call)` — dispatches a `ToolCall` to the tool registry; awaits `ToolResult`.

Streaming variants return `AsyncIterator` of chunks.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, AgentStreamChunk
from packages.contracts.tool_protocol import ToolCall, ToolResult


class Transport(ABC):
    """Abstract transport. All methods are async and must be cancellation-aware."""

    @abstractmethod
    async def call_agent(self, request: AgentRequest) -> AgentResponse:
        """Unary agent call. Raises `TransportError` on infrastructure failures only;
        agent-level failures come back as `AgentResponse` with a non-OK status."""

    @abstractmethod
    def stream_agent(
        self, request: AgentRequest
    ) -> AsyncIterator[AgentStreamChunk | AgentResponse]:
        """Streaming agent call. The stream ends with exactly one `AgentResponse` (final=True)."""

    @abstractmethod
    async def call_tool(self, call: ToolCall) -> ToolResult:
        """Dispatch a tool call via the registry. Always returns a ToolResult (never raises on
        tool-level failures). Raises `TransportError` only for infrastructure failures."""

    @abstractmethod
    async def aclose(self) -> None:
        """Release resources (connection pools, background tasks)."""

"""In-process transport for sandbox runs. No network — direct coroutine dispatch.

See ADR-0002 for design rationale. The InProcTransport is wired identically to HttpTransport
but routes calls to co-located agent/tool instances via dict lookup.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import AsyncIterator

import structlog

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, AgentStreamChunk
from packages.contracts.common import AgentId
from packages.contracts.tool_protocol import ToolCall, ToolResult
from packages.core.agent_base import BaseAgent
from packages.core.errors import ToolNotFound, TransportError
from packages.core.transport import Transport

_log = structlog.get_logger(__name__)

# Tool executor signature: takes a ToolCall + returns ToolResult.
ToolExecutorFn = Callable[[ToolCall], Awaitable[ToolResult]]


class InProcTransport(Transport):
    """Single-process transport. Looks up agents and tools in-memory."""

    __slots__ = ("_agents", "_tool_executor")

    def __init__(
        self,
        agents: dict[AgentId, BaseAgent],
        tool_executor: ToolExecutorFn,
    ) -> None:
        self._agents = agents
        self._tool_executor = tool_executor

    async def call_agent(self, request: AgentRequest) -> AgentResponse:
        agent = self._agents.get(request.target_agent)
        if agent is None:
            raise TransportError(
                f"agent '{request.target_agent}' not found in InProcTransport registry"
            )
        return await agent.handle_request(request)

    def stream_agent(
        self, request: AgentRequest
    ) -> AsyncIterator[AgentStreamChunk | AgentResponse]:
        raise NotImplementedError("InProcTransport does not support streaming in MVP")

    async def call_tool(self, call: ToolCall) -> ToolResult:
        return await self._tool_executor(call)

    async def aclose(self) -> None:
        for agent in self._agents.values():
            await agent.aclose()

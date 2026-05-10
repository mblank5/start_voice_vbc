"""`BaseAgent` — every agent inherits from this.

Domain Agents override `handle_request`. The System Agent additionally implements a
planner/composer loop — it does not override `handle_request` at the bottom layer; instead
the harness invokes its planner directly. See `agents/system-agent/`.

Agents are **constructed with dependencies** (`Transport`, `StateBackend`, prompt registry,
etc.) at boot and reused across requests. They must be async-safe: multiple concurrent
`handle_request` calls may be in flight for different sessions.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from packages.contracts.agent_protocol import AgentRequest, AgentResponse
from packages.contracts.common import AgentId
from packages.core.state_backend import StateBackend
from packages.core.transport import Transport


@dataclass(slots=True)
class AgentContext:
    """Runtime dependencies handed to every agent instance at boot.

    If an agent needs something not listed here (e.g. a search client), wrap it as a Tool
    and add the tool to the agent's menu. Do not pass new clients in via the ctor.
    """

    transport: Transport
    state: StateBackend


class BaseAgent(ABC):
    """Base for System Agent + Domain Agents.

    Subclasses set `AGENT_ID` (class var) and implement `handle_request`. The harness
    enforces `request.budget.wall_ms` around the call; agents should additionally self-check
    via the budget helper when running tool-heavy loops.
    """

    AGENT_ID: ClassVar[AgentId]

    def __init__(self, ctx: AgentContext) -> None:
        self.ctx = ctx

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if not getattr(cls, "__abstractmethods__", None):
            if not hasattr(cls, "AGENT_ID"):
                msg = f"{cls.__name__} must declare a class-level AGENT_ID: AgentId"
                raise TypeError(msg)

    @abstractmethod
    async def handle_request(self, request: AgentRequest) -> AgentResponse:
        """Handle one request. Must return within `request.budget.wall_ms` or with status=TIMEOUT."""

    async def aclose(self) -> None:
        """Override to release per-agent resources. Default is no-op."""
        return None

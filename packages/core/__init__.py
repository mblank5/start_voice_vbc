"""Core abstractions for voice-vbc. Zero concrete infrastructure dependencies."""

from packages.core.agent_base import AgentContext, BaseAgent
from packages.core.budget import Budget, Deadline
from packages.core.errors import (
    BudgetExceeded,
    ToolCallError,
    ToolNotFound,
    TransportError,
    VoiceVbcError,
)
from packages.core.llm_client import LLMClient
from packages.core.state_backend import StateBackend, StateSubscription
from packages.core.tool_base import BaseTool, ToolContext
from packages.core.transport import Transport

__all__ = [
    "AgentContext",
    "BaseAgent",
    "BaseTool",
    "Budget",
    "BudgetExceeded",
    "Deadline",
    "LLMClient",
    "StateBackend",
    "StateSubscription",
    "ToolCallError",
    "ToolContext",
    "ToolNotFound",
    "Transport",
    "TransportError",
    "VoiceVbcError",
]

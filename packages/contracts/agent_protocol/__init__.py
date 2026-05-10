"""Agent↔Agent protocol. System Agent dispatches requests to Domain Agents; they reply.

Design notes:
- One request/response pair per Domain Agent invocation.
- Streaming is modeled as a sequence of `AgentStreamChunk`s followed by a final `AgentResponse`.
- Cancellation is explicit (`AgentCancel`) — never rely on socket close.
"""

from packages.contracts.agent_protocol.messages import (
    AgentCancel,
    AgentRequest,
    AgentResponse,
    AgentStreamChunk,
    Budget,
    ResponseStatus,
)

__all__ = [
    "AgentCancel",
    "AgentRequest",
    "AgentResponse",
    "AgentStreamChunk",
    "Budget",
    "ResponseStatus",
]

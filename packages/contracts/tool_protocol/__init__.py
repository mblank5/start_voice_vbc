"""Tool protocol. MCP-compatible at the boundary, extended with voice-vbc fields.

A `ToolCall` is what an agent emits. A `ToolResult` is what the Tool Registry returns.
Tool implementations are discovered via `ToolSpec` records registered at boot.
"""

from packages.contracts.tool_protocol.envelope import (
    ToolCall,
    ToolResult,
    ToolResultStatus,
)
from packages.contracts.tool_protocol.spec import ToolParamSchema, ToolSpec

__all__ = [
    "ToolCall",
    "ToolParamSchema",
    "ToolResult",
    "ToolResultStatus",
    "ToolSpec",
]

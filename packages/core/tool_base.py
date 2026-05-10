"""`BaseTool` — every tool implementation inherits from this.

A tool class is a factory for one logical capability with two bindings:
- Real impl (`tools/<cat>/<name>_real.py`)
- Mock impl (`tools/<cat>/<name>_mock.py`)

Both inherit `BaseTool` and are selected at boot based on `VOICE_VBC_TRANSPORT` / env.

Tools are **stateless**. Any state they need lives in `StateBackend` or is passed via `call.arguments`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

import structlog

from packages.contracts.tool_protocol import ToolCall, ToolResult, ToolSpec
from packages.core.state_backend import StateBackend

_log = structlog.get_logger(__name__)


@dataclass(slots=True)
class ToolContext:
    """Per-call context. Built by the registry; tools read but don't mutate."""

    state: StateBackend
    # Emit a structured event for observability. Wired by the registry to the telemetry collector.
    # Keep payloads small; use `payload_ref` patterns for large blobs.
    emit_event: "callable"


class BaseTool(ABC):
    """Every tool declares its `SPEC` as a class variable and implements `execute`.

    Subclasses must NOT override `__init__` to take runtime deps; deps come in via `ToolContext`
    on each call. This keeps tools trivially constructible for registration.
    """

    SPEC: ClassVar[ToolSpec]  # set by concrete subclass

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if not getattr(cls, "__abstractmethods__", None):
            if not hasattr(cls, "SPEC"):
                msg = f"{cls.__name__} must declare a class-level SPEC: ToolSpec"
                raise TypeError(msg)

    @abstractmethod
    async def execute(self, call: ToolCall, ctx: ToolContext) -> ToolResult:
        """Run the tool.

        Must:
        - Respect `call.wall_ms` and return a TIMEOUT ToolResult if exceeded (never raise).
        - Validate arguments against `self.SPEC.params` (do this once at registry boot too).
        - Never mutate shared state directly; use tools designed for mutation, which emit events.
        """

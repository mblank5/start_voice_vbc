"""Typed exceptions. Catch narrowly, raise specifically.

Forbidden: bare `except:` or `except Exception: pass`. If you don't know what to do with an
error, let it propagate. The harness has a single structured catch at the top.
"""

from __future__ import annotations


class VoiceVbcError(Exception):
    """Root of our exception hierarchy."""


class TransportError(VoiceVbcError):
    """Failure in a Transport call (network, serialization, remote 5xx)."""


class ToolNotFound(VoiceVbcError):
    """Tool id not registered in Tool Registry."""


class ToolCallError(VoiceVbcError):
    """Tool execution failed. Wraps upstream error with the ToolCallId for trace correlation."""

    def __init__(self, call_id: str, message: str, *, cause: BaseException | None = None) -> None:
        super().__init__(f"tool_call {call_id} failed: {message}")
        self.call_id = call_id
        self.cause = cause


class BudgetExceeded(VoiceVbcError):
    """Wall-clock or resource budget exceeded. Callers should return a partial result."""

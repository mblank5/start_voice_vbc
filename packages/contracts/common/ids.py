"""Typed identifiers. Never pass bare `str` for identity-carrying values.

Why NewType: cheap at runtime (zero overhead), prevents accidental mixing in mypy.
"""

from __future__ import annotations

import secrets
from typing import NewType

TraceId = NewType("TraceId", str)
SpanId = NewType("SpanId", str)
SessionId = NewType("SessionId", str)
TurnId = NewType("TurnId", str)
RequestId = NewType("RequestId", str)
UserId = NewType("UserId", str)
AgentId = NewType("AgentId", str)
ToolId = NewType("ToolId", str)
ToolCallId = NewType("ToolCallId", str)


def new_id(prefix: str = "") -> str:
    """Generate a short, URL-safe, collision-resistant id.

    Uses 12 bytes (96 bits) of entropy — far more than enough for our scale,
    and shorter than UUID4 on the wire.
    """
    token = secrets.token_urlsafe(12)
    return f"{prefix}_{token}" if prefix else token

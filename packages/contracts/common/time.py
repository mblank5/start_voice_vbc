"""Time primitives. Wire format is UTC integer milliseconds.

Rationale: `int` serializes faster than ISO strings, is unambiguous across edge+cloud,
and aligns with OpenTelemetry wire formats.
"""

from __future__ import annotations

import time
from typing import NewType

EpochMs = NewType("EpochMs", int)


def now_ms() -> EpochMs:
    """Current UTC time in integer milliseconds."""
    return EpochMs(int(time.time() * 1000))

"""Agent runtime: session lifecycle, ReAct execution, parallel dispatch, tracing.

Boundary: harness depends on `packages.core` (abstractions) and `packages.contracts` (data).
Harness never knows which transport is wired — that's passed in at boot. Same code runs
in prod and in sandbox.
"""

from harness.dispatcher import ParallelDispatcher
from harness.react_executor import (
    PlannerFn,
    ReActExecutor,
    ReActResult,
    ReActTermination,
)
from harness.session import Session

__all__ = [
    "ParallelDispatcher",
    "PlannerFn",
    "ReActExecutor",
    "ReActResult",
    "ReActTermination",
    "Session",
]

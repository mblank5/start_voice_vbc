"""Wall-clock budget primitive. Used by harness and agents to enforce soft deadlines.

Design notes:
- Monotonic clock only (`time.monotonic_ns`). Never use wall-clock for budget math.
- Zero allocations on the hot path (`remaining_ms` is branch-free).
- `Budget` is cheap (a single int). `Deadline` adds a name for diagnostics.
"""

from __future__ import annotations

import time
from dataclasses import dataclass


def _now_ns() -> int:
    return time.monotonic_ns()


@dataclass(slots=True, frozen=True)
class Budget:
    """Immutable budget. Construct once per request; derive children with `child()`."""

    deadline_ns: int

    @classmethod
    def from_ms(cls, wall_ms: int) -> Budget:
        return cls(deadline_ns=_now_ns() + wall_ms * 1_000_000)

    def remaining_ms(self) -> int:
        """Milliseconds left. Clamped at 0; never negative (so callers can pass it as a timeout)."""
        ns = self.deadline_ns - _now_ns()
        return max(0, ns // 1_000_000)

    def expired(self) -> bool:
        return self.deadline_ns <= _now_ns()

    def child(self, max_ms: int) -> Budget:
        """Derive a sub-budget. Capped at whatever time is left in the parent."""
        sub = _now_ns() + max_ms * 1_000_000
        return Budget(deadline_ns=min(sub, self.deadline_ns))


@dataclass(slots=True, frozen=True)
class Deadline:
    """Named budget for diagnostics. Wrap a Budget when you want to label it in traces."""

    name: str
    budget: Budget

    def remaining_ms(self) -> int:
        return self.budget.remaining_ms()

    def expired(self) -> bool:
        return self.budget.expired()

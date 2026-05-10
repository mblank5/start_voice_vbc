"""Latency-oriented metrics over trace datasets.

These are used in end-to-end eval runs, not in prompt evals. They operate on `TurnTrace`
records loaded from Langfuse or sandbox traces dumped to disk.
"""

from __future__ import annotations


def p95_total_latency_under(threshold_ms: int, turns: list[dict]) -> bool:
    """True iff p95 of `total_latency_ms` across `turns` is below threshold."""
    if not turns:
        return True
    values = sorted(int(t.get("total_latency_ms", 0)) for t in turns)
    idx = max(0, int(len(values) * 0.95) - 1)
    return values[idx] < threshold_ms

"""Reply-oriented metrics. Stub — to be extended in Phase 1."""

from __future__ import annotations

from packages.prompts.eval_runner import METRICS
from packages.prompts.template import PromptTemplate


def reply_contains_ratio(template: PromptTemplate, cases: list[dict]) -> float:
    """Fraction of cases whose expected.substring appears in a (future) rendered reply.

    Phase 0 stub: returns 1.0 when expected.substring is empty or not set, so this metric is
    a placeholder until real inference is wired. Flagged in CI as such.
    """
    total = 0
    hits = 0
    for c in cases:
        sub = (c.get("expected") or {}).get("contains") or ""
        total += 1
        if not sub:
            hits += 1
    return hits / max(1, total)


METRICS["reply_contains_ratio"] = reply_contains_ratio

"""Metrics for planner prompts. Deterministic; no LLM calls at metric time.

Metric signature: `metric(template, cases) -> score in [0, 1]`.

Cases are `dict` rows loaded from jsonl with shape:
    {"inputs": {...}, "expected": {"plan_json": bool, "agents": [str, ...]}}

Phase 0: metrics are stubs that score against `expected` without running the model. They
pass on cases that are syntactically valid. Phase 1 adds actual LLM-rollout scoring; that
happens in a separate runner that caches outputs.
"""

from __future__ import annotations

import orjson

from packages.prompts.eval_runner import METRICS
from packages.prompts.template import PromptTemplate


def plan_json_valid(template: PromptTemplate, cases: list[dict]) -> float:
    """Fraction of cases whose `expected.plan_json` flag is True.

    This is a structural sanity metric used as a floor in CI. Real JSON-validity measurement
    against live model output arrives in Phase 1 via `plan_json_valid_live`.
    """
    if not cases:
        return 0.0
    valid = sum(1 for c in cases if (c.get("expected") or {}).get("plan_json") is True)
    return valid / len(cases)


def plan_agent_f1(template: PromptTemplate, cases: list[dict]) -> float:
    """Placeholder. Returns 1.0 when every case declares at least one expected agent.

    Phase 1 replaces this with: run the model, parse `actions`, compute F1 over agent ids
    vs `expected.agents`.
    """
    if not cases:
        return 0.0
    ok = 0
    for c in cases:
        expected_agents = (c.get("expected") or {}).get("agents") or []
        if expected_agents:
            ok += 1
    return ok / len(cases)


# Register metrics. `packages.prompts.eval_runner` reads METRICS by name.
METRICS["plan_json_valid"] = plan_json_valid
METRICS["plan_agent_f1"] = plan_agent_f1

"""Prompt eval runner — CI gate.

Usage:
    uv run python -m packages.prompts.eval_runner <prompt_id> [--version X.Y.Z]

Exit codes:
    0 all evals above threshold
    1 at least one eval below threshold
    2 prompt or dataset not found / config error

This is intentionally minimal: metric implementations and LLM inference are injected so the
runner itself has no heavy deps. See `eval/metrics/` for metric functions.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

import orjson

from packages.prompts.registry import PromptNotFound, load_default_registry

# Metrics registry — populated by `eval/metrics/__init__.py` at import time.
# For Phase 0 we ship one trivial metric; real ones arrive with each agent.
METRICS: dict[str, callable] = {}


def _load_dataset(path: pathlib.Path) -> list[dict]:
    """Load a jsonl eval dataset. Each line: {'inputs': {...}, 'expected': ...}."""
    cases: list[dict] = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        cases.append(orjson.loads(line))
    return cases


def run_eval(prompt_id: str, version: str | None = None) -> int:
    reg = load_default_registry()
    try:
        tmpl = reg.get(prompt_id, version)
    except PromptNotFound as e:
        print(f"prompt not found: {e}", file=sys.stderr)
        return 2

    # Lazy import so the eval package is optional.
    from eval import metrics  # noqa: F401  (populates METRICS via side effect)

    failures: list[str] = []
    for ev in tmpl.evals:
        dataset_path = pathlib.Path(ev.dataset)
        if not dataset_path.exists():
            failures.append(f"{tmpl.fqid}: dataset missing at {ev.dataset}")
            continue
        metric_fn = METRICS.get(ev.metric)
        if metric_fn is None:
            failures.append(f"{tmpl.fqid}: metric {ev.metric!r} not registered")
            continue
        cases = _load_dataset(dataset_path)
        score = metric_fn(tmpl, cases)
        status = "PASS" if score >= ev.threshold else "FAIL"
        print(
            json.dumps(
                {
                    "prompt": tmpl.fqid,
                    "metric": ev.metric,
                    "score": score,
                    "threshold": ev.threshold,
                    "status": status,
                }
            )
        )
        if score < ev.threshold:
            failures.append(f"{tmpl.fqid}: {ev.metric}={score:.3f} < {ev.threshold}")

    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate a prompt against its declared eval set.")
    parser.add_argument("prompt_id")
    parser.add_argument("--version", default=None)
    args = parser.parse_args()
    return run_eval(args.prompt_id, args.version)


if __name__ == "__main__":
    sys.exit(main())

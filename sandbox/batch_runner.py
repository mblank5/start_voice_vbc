"""Batch runner. Run many scenarios in parallel, collect pass/fail + trace summaries.

Typical uses:
- CI: run every scenario under `sandbox/scenarios/` on each PR.
- Regression: run the `badcase/` subset after a fix.
- Eval: run a named subset with `--tag`.

Phase 0: argument parsing + scenario discovery. Execution wires in Phase 1.
"""

from __future__ import annotations

import argparse
import pathlib
import sys
from dataclasses import dataclass


@dataclass(slots=True)
class BatchResult:
    total: int
    passed: int
    failed: int
    skipped: int
    details: list[dict]

    @property
    def exit_code(self) -> int:
        return 0 if self.failed == 0 else 1


def discover_scenarios(
    root: pathlib.Path, *, tag: str | None = None
) -> list[pathlib.Path]:
    """Return a list of scenario YAML files under root (recursive), optionally filtered by tag.

    Phase 0: tag filtering is by top-level directory (e.g. `badcase/`, `happy_path/`).
    """
    paths = sorted(root.rglob("*.yaml"))
    if tag is None:
        return paths
    return [p for p in paths if tag in p.parts]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run many sandbox scenarios.")
    parser.add_argument(
        "--root",
        type=pathlib.Path,
        default=pathlib.Path("sandbox/scenarios"),
    )
    parser.add_argument("--tag", default=None, help="Filter by subdir (e.g. 'badcase').")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()

    scenarios = discover_scenarios(args.root, tag=args.tag)
    print(f"discovered {len(scenarios)} scenarios under {args.root}")
    for p in scenarios:
        print(f"  {p.relative_to(args.root)}")

    # TODO (Phase 1): parallel execution via anyio, capture traces, aggregate pass/fail.
    return 0


if __name__ == "__main__":
    sys.exit(main())

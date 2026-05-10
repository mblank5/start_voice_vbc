"""Auto-labeler CLI.

Usage:
    python -m eval.auto_labeler.cli gen --trace-id tr_abc123 --category wrong_tool

Phase 0: stub. Phase 1 wires scenario_gen + judge.
"""

from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate sandbox scenario from a prod trace.")
    parser.add_argument("--trace-id", required=True)
    parser.add_argument(
        "--category",
        choices=["wrong_intent", "wrong_tool", "bad_reply", "timeout", "other"],
        required=True,
    )
    parser.add_argument("--out", default="sandbox/scenarios/badcase/")
    args = parser.parse_args()
    print(
        f"[stub] would generate scenario for {args.trace_id} ({args.category}) into {args.out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Badcase miner CLI.

Usage:
    python -m eval.badcase_miner.cli recent --since 24h
    python -m eval.badcase_miner.cli run --trace-id tr_abc123

Commands:
- `recent` — scan N hours of traces, emit a list of candidate badcase trace ids.
- `run`    — deep-analyze one trace: category + suggested expected behavior.
"""

from __future__ import annotations

import argparse
import sys


def cmd_recent(args: argparse.Namespace) -> int:
    print(f"[stub] would scan Langfuse traces since={args.since}, limit={args.limit}")
    # Phase 1: fetch, run detectors, emit JSON list.
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    print(f"[stub] would deep-analyze trace {args.trace_id}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="voice-vbc badcase miner")
    sub = parser.add_subparsers(required=True)

    r = sub.add_parser("recent")
    r.add_argument("--since", default="24h")
    r.add_argument("--limit", type=int, default=1000)
    r.set_defaults(func=cmd_recent)

    d = sub.add_parser("run")
    d.add_argument("--trace-id", required=True)
    d.set_defaults(func=cmd_run)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

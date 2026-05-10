"""Sandbox runtime. Runs a Scenario end-to-end using the InProc transport.

Usage:
    uv run python -m sandbox.runtime --scenario sandbox/scenarios/<slug>.yaml

Phase 0: scaffold only. The harness wiring happens in Phase 1 when the InProc transport
lands. For now, the CLI validates the scenario and prints a summary.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

import orjson
import yaml

from sandbox.scenario import Scenario


def load(path: pathlib.Path) -> Scenario:
    data = yaml.safe_load(path.read_text())
    return Scenario.model_validate(data)


async def run(scenario: Scenario, dry_run: bool) -> int:
    # Phase 1: instantiate InProcTransport + agent registry + state backend, iterate turns.
    if dry_run:
        print(
            orjson.dumps(
                {
                    "slug": scenario.slug,
                    "turns": len(scenario.turns),
                    "events": len(scenario.events),
                    "final_assertions": len(scenario.final_assertions),
                    "status": "dry_run_ok",
                },
                option=orjson.OPT_INDENT_2,
            ).decode()
        )
        return 0
    print("sandbox runtime not yet implemented (Phase 1). Use --dry-run to validate scenarios.")
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a sandbox scenario.")
    parser.add_argument("--scenario", type=pathlib.Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    scenario = load(args.scenario)

    import anyio

    return anyio.run(run, scenario, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())

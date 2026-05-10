"""Smoke test: the example scenario parses against the schema."""

from __future__ import annotations

import pathlib

import yaml

from sandbox.scenario import Scenario


def test_example_scenario_parses() -> None:
    path = pathlib.Path("sandbox/scenarios/nav_complex_multi_turn.yaml")
    data = yaml.safe_load(path.read_text())
    scenario = Scenario.model_validate(data)
    assert scenario.slug == "nav_complex_multi_turn"
    assert len(scenario.turns) == 2
    assert scenario.turns[0].assertions, "first turn must have assertions"

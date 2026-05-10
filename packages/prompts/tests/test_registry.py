"""Smoke test: the default registry loads without error and the seeded planner prompt resolves."""

from __future__ import annotations

from packages.prompts import load_default_registry
from packages.prompts.renderer import render


def test_default_registry_loads() -> None:
    reg = load_default_registry()
    templates = reg.all()
    assert templates, "registry should contain at least the seeded planner prompt"


def test_planner_v1_renders() -> None:
    reg = load_default_registry()
    tmpl = reg.get("system_agent.planner")
    assert tmpl.version == "1.0.0"

    rendered = render(
        tmpl,
        {
            "user_utterance": "导航去天安门",
            "vehicle_state_summary": "车辆静止，电量80%",
            "persona_style": "你是一个简洁务实的助手。",
            "recent_turns": "",
            "available_agents": "nav: 导航\nvehicle: 车控",
        },
    )
    assert "导航去天安门" in rendered
    assert "Respond with the JSON object only" in rendered


def test_renderer_rejects_missing_input() -> None:
    import pytest

    from packages.prompts.renderer import PromptRenderError

    reg = load_default_registry()
    tmpl = reg.get("system_agent.planner")
    with pytest.raises(PromptRenderError, match="missing inputs"):
        render(tmpl, {"user_utterance": "x"})

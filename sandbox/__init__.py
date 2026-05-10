"""Sandbox: scenario-driven, deterministic end-to-end runner.

Identical harness code as prod — only the transport and tool bindings differ. See
`docs/adr/0002-transport-agnostic-sim-prod.md`.
"""

from sandbox.scenario import (
    AssertionKind,
    EventKind,
    InitialState,
    Scenario,
    ScenarioAssertion,
    ScenarioTurn,
    ScriptedEvent,
)

__all__ = [
    "AssertionKind",
    "EventKind",
    "InitialState",
    "Scenario",
    "ScenarioAssertion",
    "ScenarioTurn",
    "ScriptedEvent",
]

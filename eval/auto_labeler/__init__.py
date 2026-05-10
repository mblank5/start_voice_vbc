"""Auto-labeler. Given a confirmed badcase trace:
1. `scenario_gen.py` — replay the trace, capture inputs + initial state, produce a sandbox YAML.
2. `judge.py` — LLM-as-judge to propose expected behavior + assertions.
3. Human reviews the proposed scenario before it enters `sandbox/scenarios/badcase/`.

The output scenario MUST fail against the current system (verifies the bug still reproduces)
and MUST pass after the fix (verifies the fix sticks).
"""

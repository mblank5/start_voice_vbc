# sandbox/

Deterministic, scenario-driven end-to-end runner. **Same harness code as production** — only
the Transport and tool bindings differ (see ADR-0002).

## Layout

```
sandbox/
├── scenario.py           # Pydantic models for scenarios
├── runtime.py            # single-scenario runner CLI
├── batch_runner.py       # parallel runner CLI (CI, regression, eval)
├── mock_state/           # Mock StateBackend driven by scenario scripts (Phase 1)
├── replay/               # Replay a trace (recorded in prod) as a scenario (Phase 1)
├── scenarios/
│   ├── _schema.yaml      # (optional) JSON-schema for IDE validation
│   ├── happy_path/
│   ├── badcase/          # auto-generated from prod traces via /mine-badcase
│   └── regression/       # curated hard cases
└── tests/
```

## Writing a scenario

Use the `/new-scenario <slug>` slash command. It will:
1. Ask for initial state, user turns, expected behavior, assertions.
2. Validate against the schema.
3. Run a dry-run to confirm it parses.

## Scenario schema (summary)

```yaml
slug: my_scenario            # matches filename
description: >
  One-paragraph description
seed: 0                      # controls all randomness

initial_state:
  vehicle: {...}             # VehicleState fields to seed
  user: {user_id, persona_id}
  tool_payloads:             # mock tool responses by tool id
    nav.find_poi:
      "search_key": [...]

turns:
  - utterance: "..."
    expected: "narrative"
    assertions:
      - {kind: tool_called, target: nav.route_plan}
      - {kind: reply_contains, value: "some text"}
      - {kind: latency_below, value: 1500}

events:                      # scripted events at offsets
  - {at_ms: 2000, kind: traffic_jam}

final_assertions: [...]      # checked once at end
```

## Determinism rules

1. **No wall clock.** Tests must not read `time.time()` / `datetime.now()`.
2. **Seeded randomness.** `seed` is passed to any tool that uses randomness.
3. **No real network.** Mock impls only. If a scenario needs the internet, it's an
   integration test, not a sandbox scenario.
4. **State events tagged.** All state changes produced during a run carry `StateSource.SANDBOX`
   so traces are clean.

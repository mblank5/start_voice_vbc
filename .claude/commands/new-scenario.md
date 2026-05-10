---
description: Create a new sandbox scenario YAML under sandbox/scenarios/
argument-hint: <scenario-slug>
---

Create a new sandbox scenario at `sandbox/scenarios/$ARGUMENTS.yaml`.

Ask me interactively:
1. **Intent** — what user goal does this scenario exercise? (1 sentence)
2. **Initial vehicle state** — speed, gear, location (lat/lng or named place), HVAC, etc. Use sensible defaults if I skip.
3. **User turns** — list of utterances the simulated user will say, in order.
4. **Expected agent behavior** — one line per turn describing what should happen. (e.g. "route planned via A10", "window rolled down 50%", "clarification asked about which Zhang San")
5. **Scripted events** (optional) — external events injected during the run (low fuel, traffic jam, phone call).
6. **Assertions** (optional) — machine-checkable assertions (tool called with X, final TTS contains Y).

Then:
1. Validate the YAML against `sandbox/scenarios/_schema.yaml`.
2. Write the file.
3. Run it once: `uv run python -m sandbox.runtime --scenario sandbox/scenarios/$ARGUMENTS.yaml --dry-run`.
4. Show me the trace summary.

Rules:
- Every scenario MUST be deterministic. No clock-now, no random without seed.
- If assertions are provided, they become CI gates automatically.

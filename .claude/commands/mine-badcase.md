---
description: Turn a production trace into a reproducible badcase scenario + eval entry
argument-hint: <trace-id>
---

Take production trace `$ARGUMENTS` and convert it into:
1. A deterministic sandbox scenario under `sandbox/scenarios/badcase/`
2. An eval entry under `eval/datasets/badcase/`
3. (Optional) a regression test

Steps:
1. Fetch the trace from Langfuse: `uv run python -m eval.badcase_miner.fetch --trace $ARGUMENTS`.
2. Extract: user utterances, initial state, tool calls made, final reply.
3. Ask me:
   - What went wrong? (category: wrong_intent / wrong_tool / bad_reply / timeout / other)
   - What was the expected behavior?
4. Generate `sandbox/scenarios/badcase/$ARGUMENTS.yaml` by:
   - Using real user turns as the script
   - Snapshotting state as initial state
   - Replacing real tool responses with `mock` using recorded payloads (for replay determinism)
   - Adding assertions for the *expected* behavior (not the buggy one)
5. Generate `eval/datasets/badcase/$ARGUMENTS.jsonl` entry with `{trace_id, category, expected, notes}`.
6. Run the scenario in sandbox. It SHOULD fail (because bug not fixed yet). Confirm it fails for the expected reason.
7. Remind me to link this scenario in the fix PR.

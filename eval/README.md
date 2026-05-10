# eval/

The data flywheel.

```
    prod traces ──► badcase_miner ──► candidate badcases
                                          │
                                          ▼
                              human confirms category
                                          │
                                          ▼
             auto_labeler ──► sandbox scenarios + eval datasets
                                          │
                                          ▼
                         regression gate in CI  ◄──► prompt evals
```

## Layout

```
eval/
├── datasets/
│   ├── prompts/           # jsonl per prompt (for packages/prompts eval_runner)
│   ├── e2e/               # end-to-end turn-level eval sets
│   └── badcase/           # auto-generated from prod badcases
├── metrics/               # metric functions; imported for side-effect registration
│   ├── __init__.py        # registers into packages.prompts.eval_runner.METRICS
│   ├── plan_metrics.py    # plan_json_valid, plan_agent_f1, ...
│   ├── reply_metrics.py   # reply_contains, reply_intent_match
│   └── latency_metrics.py # p95_under, latency_distribution
├── badcase_miner/
│   ├── fetch.py           # pull traces from Langfuse
│   ├── detectors/         # rule-based + LLM-judge detectors
│   └── cli.py             # `python -m eval.badcase_miner.cli`
├── auto_labeler/
│   ├── scenario_gen.py    # trace → sandbox scenario
│   ├── judge.py           # LLM-as-judge
│   └── cli.py
└── runners/               # CLIs for running eval suites
```

## Rules

1. **Every metric is deterministic.** No wall-clock, no random without seed.
2. **Metrics have names matching prompt eval declarations.** A prompt YAML referencing
   `metric: plan_agent_f1` must resolve to an entry in `METRICS`.
3. **Badcase scenarios must fail before the fix and pass after.** The miner verifies this.
4. **Auto-labels require human confirmation before they enter regression.** Auto ≠ trusted.

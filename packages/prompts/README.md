# prompts/

**Prompts are code.** Every prompt has an id, semver, hash, required inputs, and its own eval set.
Changing a prompt without passing its eval is a blocked PR.

## Layout

```
packages/prompts/
├── template.py           # PromptTemplate, PromptEval (pydantic models)
├── registry.py           # load YAMLs, resolve by id@version, hot-reload hook
├── eval_runner.py        # `python -m packages.prompts.eval_runner <id>` — CI gate
├── renderer.py           # safe variable substitution (str.format, no jinja on hot path)
├── templates/            # *.yaml — one file per prompt
│   └── system_agent/
│       └── planner.v1.yaml
└── tests/
    ├── test_registry.py
    └── test_renderer.py
```

## Prompt YAML schema

```yaml
id: system_agent.planner            # stable, dot-separated; immutable
version: 1.0.0                      # semver; bump on any content/input change
model: qwen3-35b-a3b                # intended inference model
description: >
  One-paragraph description of what this prompt does.

inputs:                             # declared required variables
  - name: user_utterance
    type: str
  - name: vehicle_state_summary
    type: str
  - name: available_agents
    type: list[str]

template: |
  You are the planner of an in-vehicle voice assistant...
  User said: {user_utterance}
  Vehicle: {vehicle_state_summary}
  Available agents: {available_agents}
  ...

evals:                              # CI-gated
  - dataset: eval/datasets/prompts/system_planner_v1.jsonl
    metric: plan_f1
    threshold: 0.80
```

## Rules

1. **Never mutate an existing version.** Bump `version` and add a new file.
2. **Inputs are declared.** Renderer rejects unknown variables and requires all declared ones.
3. **No logic in templates.** If you need conditionals/loops, do them in Python and pass resolved strings in.
4. **Eval is mandatory.** Every prompt must have ≥ 1 eval entry. A prompt with no eval is a prompt the team doesn't trust — don't ship it.
5. **Prompt Center serves runtime lookups.** Code always goes through the registry, never loads YAMLs directly.

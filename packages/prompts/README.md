# prompts/

**Prompt 即代码。** 每个 prompt 有 id、semver、hash、声明的输入以及独立的 eval 集。
修改 prompt 但未通过其 eval 的 PR 会被阻断。

## 结构

```
packages/prompts/
├── template.py           # PromptTemplate, PromptEval（Pydantic 模型）
├── registry.py           # 加载 YAML，按 id@version 解析，热更新钩子
├── eval_runner.py        # `python -m packages.prompts.eval_runner <id>` — CI 门禁
├── renderer.py           # 安全变量替换（str.format，热路径不用 jinja）
├── templates/            # *.yaml — 每个 prompt 一个文件
│   └── system_agent/
│       └── planner.v1.yaml
└── tests/
    ├── test_registry.py
    └── test_renderer.py
```

## Prompt YAML schema

```yaml
id: system_agent.planner            # 稳定，点号分隔；不可变
version: 1.0.0                      # semver；内容/输入变更时 bump
model: qwen3-35b-a3b                # 目标推理模型
description: >
  一段描述说明此 prompt 做什么。

inputs:                             # 声明的必需变量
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

evals:                              # CI 门禁
  - dataset: eval/datasets/prompts/system_planner_v1.jsonl
    metric: plan_f1
    threshold: 0.80
```

## 规则

1. **永远不修改已有版本。** bump `version` 并新增文件。
2. **输入必须声明。** Renderer 拒绝未知变量并要求所有声明变量均已提供。
3. **模板中不含逻辑。** 如需条件/循环，在 Python 中完成并传入已解析的字符串。
4. **Eval 是强制的。** 每个 prompt 必须有 ≥ 1 条 eval 条目。没有 eval 的 prompt 是团队不信任的 prompt — 不可上线。
5. **Prompt Center 提供运行时查找。** 代码始终通过 registry，绝不直接加载 YAML。

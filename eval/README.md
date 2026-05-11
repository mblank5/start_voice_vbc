# eval/

数据飞轮。

```
    线上 trace ──► badcase_miner ──► 候选 badcase
                                          │
                                          ▼
                              人工确认分类
                                          │
                                          ▼
             auto_labeler ──► sandbox 场景 + eval 数据集
                                          │
                                          ▼
                         CI 回归门禁  ◄──► prompt eval
```

## 结构

```
eval/
├── datasets/
│   ├── prompts/           # 每个 prompt 的 jsonl（供 packages/prompts eval_runner 使用）
│   ├── e2e/               # 端到端 turn 级 eval 集
│   └── badcase/           # 从线上 badcase 自动生成
├── metrics/               # 指标函数；通过副作用导入注册
│   ├── __init__.py        # 注册到 packages.prompts.eval_runner.METRICS
│   ├── plan_metrics.py    # plan_json_valid, plan_agent_f1, ...
│   ├── reply_metrics.py   # reply_contains, reply_intent_match
│   └── latency_metrics.py # p95_under, latency_distribution
├── badcase_miner/
│   ├── fetch.py           # 从 Langfuse 拉取 trace
│   ├── detectors/         # 基于规则 + LLM-judge 的检测器
│   └── cli.py             # `python -m eval.badcase_miner.cli`
├── auto_labeler/
│   ├── scenario_gen.py    # trace → sandbox 场景
│   ├── judge.py           # LLM-as-judge
│   └── cli.py
└── runners/               # 运行 eval suite 的 CLI
```

## 规则

1. **所有指标必须确定性。** 禁止系统时钟，禁止无种子的随机。
2. **指标名称必须匹配 prompt eval 声明。** 引用 `metric: plan_agent_f1` 的 prompt YAML 必须能在 `METRICS` 中解析到对应条目。
3. **Badcase 场景必须在修复前失败、修复后通过。** Miner 会验证这一点。
4. **自动标签在进入回归前需要人工确认。** 自动 ≠ 可信。

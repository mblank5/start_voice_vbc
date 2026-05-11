# sandbox/

确定性的、场景驱动的端到端运行器。**与生产使用相同的 harness 代码** — 仅 Transport 和 tool 绑定不同（参见 ADR-0002）。

## 结构

```
sandbox/
├── scenario.py           # 场景的 Pydantic 模型
├── runtime.py            # 单场景运行器 CLI
├── batch_runner.py       # 并行运行器 CLI（CI、回归、eval）
├── mock_state/           # 由场景脚本驱动的 Mock StateBackend（Phase 1）
├── replay/               # 将 trace（线上录制）作为场景回放（Phase 1）
├── scenarios/
│   ├── _schema.yaml      # （可选）供 IDE 校验的 JSON-schema
│   ├── happy_path/
│   ├── badcase/          # 通过 /mine-badcase 从线上 trace 自动生成
│   └── regression/       # 精选的困难用例
└── tests/
```

## 编写场景

使用 `/new-scenario <slug>` 斜杠命令。它会：
1. 询问初始状态、用户 turn、预期行为、断言。
2. 根据 schema 校验。
3. 运行一次干跑确认可解析。

## 场景 schema（摘要）

```yaml
slug: my_scenario            # 匹配文件名
description: >
  一段描述
seed: 0                      # 控制所有随机性

initial_state:
  vehicle: {...}             # 要初始化的 VehicleState 字段
  user: {user_id, persona_id}
  tool_payloads:             # 按 tool id 预设的 mock tool 响应
    nav.find_poi:
      "search_key": [...]

turns:
  - utterance: "..."
    expected: "叙述"
    assertions:
      - {kind: tool_called, target: nav.route_plan}
      - {kind: reply_contains, value: "某段文本"}
      - {kind: latency_below, value: 1500}

events:                      # 按偏移量注入的脚本化事件
  - {at_ms: 2000, kind: traffic_jam}

final_assertions: [...]      # 结束时一次性检查
```

## 确定性规则

1. **禁止系统时钟。** 测试不得读取 `time.time()` / `datetime.now()`。
2. **种子化随机。** `seed` 传递给任何使用随机性的 tool。
3. **禁止真实网络。** 仅使用 Mock 实现。如果场景需要互联网，那它是集成测试，不是 sandbox 场景。
4. **状态事件标记。** 运行期间产生的所有状态变更携带 `StateSource.SANDBOX`，以保持 trace 干净。

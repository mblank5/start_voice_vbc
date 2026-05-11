# contracts/

**系统中每个边界的唯一真相来源。**

任何跨越边界的消息 — Agent↔Agent、Agent↔Tool、Agent↔State、Edge↔Cloud、code↔trace — 都在此处定义为 Pydantic v2 模型。仅此而已。

如果你需要发送新类型的消息，**先在此处添加 schema**，与使用它的代码在同一 PR 中。不允许"临时 dict"。

## 结构

```
packages/contracts/
├── agent_protocol/      # System Agent 与 Domain Agent 之间的消息
├── tool_protocol/       # tool 调用 / 响应信封（MCP 兼容）
├── state_schema/        # 车辆 + 用户 + session 状态
├── context_schema/      # 对话上下文、persona、记忆
├── telemetry_schema/    # trace / span / metric 记录
└── common/              # 共享基元（ID、时间戳、枚举）
```

## 规则

1. **Pydantic v2。** 所有模型使用 `model_config = ConfigDict(frozen=True, extra="forbid")`。
2. **向前兼容优先。** 允许添加可选字段；删除或重命名需要版本化 schema + 迁移 ADR。
3. **无行为。** 契约是数据而非逻辑。禁止有副作用的 `@validator`，禁止网络调用。
4. **ID 类型使用 `NewType`。** 对于 `TraceId`、`SessionId` 等，绝不传递裸 `str`。
5. **时间戳为 UTC 整数毫秒**（`int` 而非 `datetime`）— 序列化更廉价，端+云无歧义。
6. **枚举为字符串值**，以便在 trace 中可读。

## 版本管理

每个子包有一个 `_version.py` 导出 `SCHEMA_VERSION = "x.y.z"`。按 semver bump：
- **patch** — 新增可选字段
- **minor** — 新增模型 / 新增枚举变体
- **major** — 破坏性变更（需要 ADR + 迁移计划）

顶层 `packages/contracts/_version.py` 是消费者锁定的聚合版本。

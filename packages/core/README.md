# core/

抽象基类和传输层接缝。**无网络调用。不依赖具体服务。** 此处所有内容可在零外部基础设施的 sandbox 中导入。

## 包含内容

| 模块 | 用途 |
|---|---|
| `agent_base` | `BaseAgent` — 每个 agent（System + Domain）必须满足的契约。 |
| `tool_base` | `BaseTool` — 每个 tool 实现（real 或 mock）必须满足的契约。 |
| `state_backend` | `StateBackend` — 状态读取/订阅接口。Real 和 mock 实现在别处。 |
| `transport` | `Transport` — HTTP（生产）和进程内（sandbox）实现绑定到同一接口。 |
| `budget` | 时间预算辅助工具，harness 和 agent 用于 early-stop 逻辑。 |
| `errors` | 全栈使用的类型化异常。 |

## 传输层接缝

这是保证 **sandbox 与生产一致性** 的唯一机制：

```
Agent 代码 ──► Transport（抽象）
                ├─ HttpTransport        （生产：真实 HTTP 调用其他服务）
                └─ InProcTransport      （sandbox：直接协程调用，同进程）
```

Agent 永远不直接导入 `httpx`。永远不直接导入另一个 agent。它们从 harness 获取 `Transport` 并使用。切换 transport 只需 bootstrap 中改一行。

参见 `docs/adr/0002-transport-agnostic-sim-prod.md`。

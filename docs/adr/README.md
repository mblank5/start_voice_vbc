# ADR — 架构决策记录

每个决策一个文件。编号为零填充四位数字。状态流转：`Proposed` → `Accepted`
→（`Superseded` 被另一个 ADR 替代）。已 Accepted 的 ADR 不可就地编辑或删除；只能 supersede。

## 索引

| # | 标题 | 状态 |
|---|---|---|
| [0001](0001-mcp-as-agent-protocol.md) | MCP 加本地扩展作为 agent/tool 协议 | Accepted |
| [0002](0002-transport-agnostic-sim-prod.md) | 传输层无关接口实现仿真/生产一致性 | Accepted |
| [0003](0003-langfuse-as-trace-backend.md) | Langfuse 作为 LLM trace 后端 | Accepted |
| [0004](0004-prompt-management.md) | Prompt 管理 — git + 注册中心 + CI eval 门禁 | Accepted |
| [0005](0005-edge-cloud-state-sync.md) | 端云状态同步：WebSocket + 版本化事件 | Accepted |
| [0006](0006-react-with-parallel-actions.md) | ReAct 并行动作 + 有界预算 | Accepted |
| [0007](0007-latency-budget.md) | 端到端延迟预算 1500 ms（p95） | Accepted |
| [0008](0008-llm-backend-pluggability.md) | LLM 后端可插拔 + 先接 LongCat | Accepted |

## 如何添加

使用 `/write-adr <title>`。该命令会以下一个编号和标准章节（Context、Options、Decision、Consequences、References）起草文件。交互式填写内容；Status 保持 Proposed，直到 PR 中通过团队审核。

## 什么情况需要写 ADR

- 选择了其他模块必须知晓的协议、框架、数据存储或供应商。
- 做了一个排除某选项的决策（例如"我们不使用 LangGraph"）。
- 修改已有 ADR 的约束（supersede）。
- 新的跨模块约定。

小型、局部决策不需要 ADR。`docs/specs/` 中的 Spec 文档覆盖这些。

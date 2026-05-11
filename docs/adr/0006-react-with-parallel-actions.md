# ADR 0006: ReAct 并行动作 + 有界预算

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## 背景

System Agent 的 planner 范式必须：
- **表达力足够**，能处理如"关窗再放首歌"（两个无关意图）或"先接娃再去机场避开收费"（多步骤带约束）的请求。
- **有界** — 我们有端到端 1500 ms 的硬性预算（ADR-0007）。无界 ReAct 循环不可接受。
- **可观测** — 我们需要在 trace 中看到 Thought/Action/Observation 循环用于调试。

团队早期已决定范式必须是 ReAct。本 ADR 记录我们如何使其适配车载延迟要求。

## 备选方案

### 方案 A — 严格 DAG 规划（规划一次，执行）
- 优势：最可预测。
- 劣势：无法处理需要 tool 结果影响下一步的情况；失去 ReAct 的自适应能力。

### 方案 B — 无界 ReAct
- 优势：经典实现。
- 劣势：在长尾上违反延迟预算。在车上不可用。

### 方案 C — 有界并行 ReAct（我们的选择）
- 优势：保留自适应推理。独立子请求并行扇出。硬性轮次上限 + 时间上限防止失控。
- 劣势：执行器略复杂。我们接受这一成本。

## 决策

Harness 运行带有以下护栏的 ReAct 循环：
- **轮次预算**：每个 turn 默认 3 个 ReAct 循环，可按场景配置，绝不无界。
- **时间预算**：到期时，循环提前终止并返回当前最佳结果。
- **并行动作**：每个 Thought 可发射多个 Action，并发分发。调度器收集所有 Observation 后统一反馈。
- **流式**：Observation 可流式到达；composer 可在最后一条 Observation 到达前开始起草 TTS 文本，视意图而定。

## 后果

- 简单请求在 1 个循环内解决。
- 复合请求（"A 然后 B"）在独立时用 2 个并行动作在 1 个循环内解决，或在 A 条件 B 时需 2 个循环。
- 提前终止总是返回 *某个结果*（composer 有部分回复路径）。
- 无框架依赖（LangGraph、AutoGen）— 约 200 行执行器即可。

## 参考

- `harness/react_executor.py`
- `agents/system-agent/CLAUDE.md`
- `CLAUDE.md` §4

# harness/

Agent 运行时。通过 Transport 接缝将 System Agent 的 planner/composer 与 Domain Agent 粘合在一起。

## 职责

1. **Session 生命周期** — VAD 唤醒时创建，对话结束或超时时销毁。
2. **Turn 编排** — 每句语音，打开一个根 TURN span，调用 System Agent，关闭 span。
3. **ReAct 执行** — 有界的 Thought→Actions→Observations 循环，每循环进行预算检查。
4. **并行分发** — 一个 Thought 可产出 N 个 Action；调度器扇出、扇入、保持顺序。
5. **打断 / 取消** — session 级取消作用域传播到所有进行中的任务。
6. **追踪** — 发射 TURN / SYSTEM_PLAN / SYSTEM_COMPOSE / REACT_CYCLE / AGENT_CALL 类型的 span。

## harness 不是什么

- 不是 LLM 客户端。LLM 调用在 `services/llm-inference` 中，由 System Agent 的 planner 使用。
- 不是 tool 运行器。Tool 在 `tools/` 中，在 tool-registry 服务内执行。
- 不是框架。如果你发现自己在此处编写通用中间件，请将其推入 `packages/core` 或拉入 System Agent。

## 为什么不用 LangGraph / LangChain

参见 ADR-0006。简短版本：我们的 planner 逻辑很小（约 200 行），我们的非功能性需求（预算、取消、流式、并行扇出）很严格，我们承受不起热路径上的隐藏延迟或不透明行为。

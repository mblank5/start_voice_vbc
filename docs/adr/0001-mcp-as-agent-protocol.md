# ADR 0001: MCP 加本地扩展作为 agent/tool 协议

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## 背景

我们需要一个协议覆盖三类流量：
1. System Agent ↔ Domain Agent（按 turn 分发，有时流式）。
2. Agent ↔ Tool Registry（发现 + 调用 tool）。
3. （隐含）一个注册中心，新 tool 可在不修改 planner 的情况下添加。

该协议必须简单、语言无关，且不绑定任何 agent 框架。

## 备选方案

### 方案 A — MCP（Model Context Protocol）加 voice-vbc 扩展
- 优势：规范良好的 tool 发现 + 调用格式。已有 LLM tool-calling 集成。
  便于将来向其他团队暴露 tool。
- 劣势：MCP 不直接覆盖 Agent-to-Agent 分发格式；我们需要一个薄封装。

### 方案 B — OpenAI 风格函数调用直接写入 planner
- 优势：最简单。LLM 已经熟悉该格式。
- 劣势：planner 与 tool 接口紧耦合。流式、并行调用和预算字段仍需逐一扩展。

### 方案 C — 自定义 JSON-RPC
- 优势：完全自由。
- 劣势：我们会重新发明 MCP 已经提供的发现 + 规范格式。

## 决策

**MCP 是 tool 流量的线路格式。** 我们用 voice-vbc 特有字段（`idempotent`、`requires_state`、`latency_budget_ms`、`owner_team`）扩展 `ToolSpec`，但保持 call/result 信封兼容。

**Agent-to-agent 流量使用我们自己的 `AgentRequest` / `AgentResponse` / `AgentStreamChunk`
/ `AgentCancel`**，定义在 `packages/contracts/agent_protocol/`。它携带预算、上下文引用和意图提示，这些是 MCP 未建模的。

两者均位于 `packages/contracts/` 并统一版本管理。

## 后果

- 新 tool 向 Tool Registry 注册一个 ToolSpec；agent 在 `tools_menu.py` 中声明订阅。
- Prompt 模板直接从 `ToolSpec` 渲染 MCP 风格的 tool schema 供 LLM 消费 — 无需重复文档。
- 如果将来需要向外部团队暴露 tool，MCP 开箱即用。

## 参考

- `packages/contracts/tool_protocol/spec.py`
- `packages/contracts/agent_protocol/messages.py`
- `services/tool-registry/README.md`

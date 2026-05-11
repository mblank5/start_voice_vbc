# agents/memory-agent — 范围指南

## 职责

长期记忆（稳定的用户事实）+ 情景记忆（事件）。Turn 开始时检索并填充 `ContextSnapshot.memories`；写回发生在 turn 结束后，基于 trace 分析。

## 延迟预算

- 检索（top-k 显著性）：≤ 40 ms（在 turn 开始时调用；必须快）
- 写回：异步；不在热路径上

## Tool 订阅（初始）

参见 `tools_menu.py`。候选：`ltm_query`、`ltm_upsert`、`episode_query`、`episode_append`。

## 禁止行为

- 在 turn 开始时阻塞等待记忆检索。使用硬性 40 ms 预算；超时则返回空。
- 在 turn 内联写入记忆。缓冲 + turn 结束后刷新。
- 猜测用户未曾陈述的记忆。事实需要一个来源 trace_id。

# {{MODULE}} — 设计

> 在 `requirements.md` review 完成后填写此文件。设计是回答"是什么"的"怎么做"。
> 控制在两页以内；细节属于代码 + docstring。

## 概述

TODO: 一段话总结方案。

## 模块边界

什么在范围内，什么在范围外。本模块涉及 `packages/contracts/` 中的哪些契约？
哪些是绝对不能触碰的？

## 数据流

TODO: 时序图或步骤列表。从 AgentRequest / ToolCall 入口开始，到回复结束。

## 关键类型

TODO: 列出新增的 Pydantic 模型或 dataclass；指出文件位置。

## 外部依赖

| 依赖 | 原因 | 考虑过的替代方案 |
|---|---|---|
| TODO | TODO | TODO |

## 延迟预算分解

| 子阶段 | 目标 (ms) |
|---|---|
| TODO | TODO |

总和必须在 ADR-0007 分配给本模块的额度内。

## 错误处理

- 哪些错误可恢复 vs 致命？
- 哪些状态会产生 `CLARIFICATION_NEEDED` vs `FAILED` vs `REFUSED`？
- 每种情况下 agent 对用户说什么？

## Sandbox 钩子

- 需要什么 mock 实现？
- 什么场景断言验证行为？
- 什么不变量始终成立（无论场景如何）？

## 待决问题

- TODO: 列出未解决的设计选择以及谁来决策。

## 超出范围

- TODO: 明确列出本设计不解决的事项。

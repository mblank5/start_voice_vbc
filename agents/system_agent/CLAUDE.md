# agents/system-agent — 范围指南

范围仅限本 agent。根目录 `CLAUDE.md` 仍然适用。

## 单一职责

规划 → 分发 → 组合。永远不直接与 tool 交互；通过 Domain Agent 路由。

## 延迟预算

- Planner LLM 调用：≤ 250 ms（首 token）
- 每个 ReAct 循环：≤ 450 ms，含扇出
- Composer 首个 TTS 文本 chunk：最后一条 observation 后 ≤ 150 ms

## 子结构

```
system-agent/
├── agent.py            # SystemAgent 类；串联 planner + executor + composer
├── planner/            # Thought+Actions 生成（使用 `system_agent.planner` prompt）
├── composer/           # 最终 TTS 回复生成（Persona 感知）
├── persona/            # Persona 定义 + 解析
└── prompts/            # Agent 私有 prompt 片段（非 planner prompt 本身 —
                        #   那个在 packages/prompts/templates/system_agent/）
```

## 禁止行为

- 当其他 Domain Agent 有有用的部分结果时，阻塞在单个 Domain Agent 上（使用 `anyio.race`）。
- 在 planner 中添加重试。重试（如有）属于 Domain Agent。
- 在 planner/composer 模块之外调用 `llm-inference`。

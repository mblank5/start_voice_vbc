# agents/

每个子目录是一个 agent。共七个 agent：

| Agent | 角色 |
|---|---|
| `system_agent` | Planner + composer。唯一的编排者。 |
| `nav_agent` | 导航（简单 + 复杂 + 多轮）。 |
| `vehicle_agent` | 带状态感知和主动确认的车辆控制。 |
| `music_agent` | 音乐播放 + 偏好驱动的内容。 |
| `wiki_agent` | 知识问答：LLM / 网络搜索 / 模糊地理。 |
| `memory_agent` | 长期 + 情景记忆。 |
| `manual_qa_agent` | 车主手册 RAG + 实时状态问答。 |

## 约定

- 每个 agent 继承 `BaseAgent` 并设置 `AGENT_ID: ClassVar[AgentId]`。
- 每个 agent 通过 `tools_menu.TOOLS` 订阅一组 tool。未订阅的 tool 在运行时对该 agent 不可见。
- 每个 agent 有自己的 `CLAUDE.md` 限定行为 + 延迟预算 + 禁止模式。
- 各 agent 的 spec（`docs/specs/<agent>/`）拥有需求/设计/任务。

## 目录命名

目录和 Python 模块均使用 snake_case（`system_agent`）。这避免了 Python 的连字符导入问题。文档中可非正式地使用 `system-agent` 以提高可读性 — 它们指向同一事物。

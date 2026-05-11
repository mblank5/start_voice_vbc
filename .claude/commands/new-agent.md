---
description: 在 agents/<name>/ 下生成新领域 Agent 脚手架
argument-hint: <agent-name>
---

在 `agents/$ARGUMENTS-agent/` 下生成一个名为 `$ARGUMENTS` 的新领域 agent。

生成前需验证的前置条件：
1. `agents/$ARGUMENTS-agent/` 尚不存在。
2. `docs/specs/$ARGUMENTS-agent/requirements.md` 存在且不为空（agent 必须先有 spec — 如果缺失，停下并告诉我先运行 `/new-spec $ARGUMENTS-agent`）。
3. `packages/contracts/` 中已定义此 agent 需要的所有新消息类型（不确定请问我，不要自行发明）。

生成以下文件（均为最小骨架，无业务逻辑）：

```
agents/$ARGUMENTS-agent/
├── CLAUDE.md              # 范围：仅限本 agent；引用根目录 CLAUDE.md
├── README.md              # 一段话 + 如何在 sandbox 中运行
├── pyproject.toml         # 依赖 packages/core 和 packages/contracts
├── __init__.py
├── agent.py               # class {Name}Agent(BaseAgent)，no-op handle()
├── tools_menu.py          # 本 agent 订阅的 tool id 列表（初始为空）
├── prompts/               # agent 专用 prompt（空）
└── tests/
    └── test_contract.py   # 验证 agent 正确实现了 BaseAgent
```

内容规则：
- `agent.py` 必须从 `packages.core.agent_base` 导入 `BaseAgent` 并仅实现最少的抽象方法。无逻辑。
- `tools_menu.py` 必须有一个类型化列表：`TOOLS: list[str] = []`。
- `CLAUDE.md` 必须包含：agent 的单一职责、tool 订阅、延迟预算和禁止行为。
- `tests/test_contract.py` 必须能针对当前 `BaseAgent` 通过。

生成后：
- 运行 `uv run pytest agents/$ARGUMENTS-agent -q` 确认测试通过。
- 展示目录树并询问我是否需要创建 spec 任务列表（如未完成则 `/new-spec $ARGUMENTS-agent`，否则更新已有 `tasks.md`）。

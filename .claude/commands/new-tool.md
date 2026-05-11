---
description: 在 tools/<category>/ 下生成包含 real + mock 实现的新 tool 脚手架
argument-hint: <category> <tool_name>
---

参数：`$ARGUMENTS` 应为两个 token：`<category> <tool_name>`（如 `nav_tools find_poi`）。

在 `tools/<category>/` 下生成一个名为 `<tool_name>` 的 tool，包含 real 和 mock 两个实现。

步骤：
1. 将 `$ARGUMENTS` 解析为 `category` 和 `tool_name`。如果不是两个 token，停下并询问。
2. 如果 `tools/<category>/` 不存在，创建它并包含 `__init__.py` 和 `registry.py`（向 Tool Registry 注册本分类所有 tool）。
3. 生成：
   ```
   tools/<category>/
   ├── __init__.py
   ├── <tool_name>.py       # 根据 VOICE_VBC_TRANSPORT 从 .real 或 .mock 导入
   ├── <tool_name>_real.py  # real 实现骨架
   ├── <tool_name>_mock.py  # mock 实现骨架（确定性，场景驱动）
   └── tests/test_<tool_name>.py
   ```
4. 两个实现都必须实现来自 `packages.core.tool_base` 的相同 `BaseTool` 接口。
5. 在 `packages/contracts/tool_protocol/<category>/` 中使用 Pydantic 定义该 tool 的输入/输出 schema。
6. 确保 tool 声明了：`name`、`description`、`latency_budget_ms`、`idempotent: bool`、`requires_state: list[str]`。

不要实现真实逻辑。留一个 `NotImplementedError` 并附 TODO 引用相关 spec。

提醒我：
- 该 tool 必须在启动时注册到 Tool Registry（编辑 `services/tool-registry/registry_config.yaml`）。
- 使用它的 agent 必须将其 id 添加到其 `tools_menu.py`。

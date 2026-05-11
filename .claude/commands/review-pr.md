---
description: 在请求人类 review 前，按团队规范自审当前分支
---

自审当前分支。针对本分支相对 `main` 的未提交 + 已提交变更运行检查。

生成包含以下章节的报告。不可跳过任何一项 — 确实不适用时标记 N/A。

### 1. 范围检查
- 列出所有变更的文件。对每个文件，用一行说明为什么改动。
- 标记看起来与 PR 声明目的无关的文件。

### 2. 契约合规性
- 所有新增/变更的 `packages/contracts/` schema 是否伴随实现更新？
- 是否有实现引用了不存在的契约字段？
- 是否有绕过契约层的 agent-to-agent 消息？

### 3. 性能规范（参见根目录 `CLAUDE.md` §3）
- 热路径上有同步 IO？
- 热路径上有标准库 `json`？
- 有每次调用新建 `httpx.Client`？
- 有非流式 LLM 调用？
- 有 pickle？
- 有 `print` 或非结构化日志？
- 如果本次变更触及热路径，是否有微基准测试？

### 4. ReAct 约束（§4）
- planner 中有无界循环？
- 有不带超时的阻塞 tool 调用？

### 5. Prompt 变更
- 列出所有变更的 `packages/prompts/templates/*.yaml`。
- 对每个：`version` 是否已 bump？eval 是否仍通过？（对每个运行 `uv run python -m packages.prompts.eval <id>`。）

### 6. 测试
- 添加/变更了什么测试？
- 运行 `uv run pytest -q`。报告失败。
- 运行 `uv run ruff check .` 和 `uv run mypy packages agents harness`。报告失败。

### 7. 文档
- 新模块 → `docs/specs/<module>/` 是否存在且与代码匹配？
- 新决策 → `docs/adr/*.md` 是否存在？
- 引入了新术语？是否已添加到根目录 `CLAUDE.md` §9？

### 8. 禁止模式（§8）
- 有违反？列出。

### 9. 最终结论
- `READY` / `NEEDS_WORK`，附编号列表说明需修复项。

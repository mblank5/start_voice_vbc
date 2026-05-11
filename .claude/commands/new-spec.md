---
description: 在 docs/specs/<module>/ 下生成新模块 spec（需求/设计/任务）
argument-hint: <module-name>
---

为模块 `$ARGUMENTS` 在 `docs/specs/$ARGUMENTS/` 下创建新 spec。

步骤：
1. 首先检查 `docs/specs/$ARGUMENTS/` 是否已存在。如果是，停下并告知用户。
2. 将 `docs/specs/_template/` 中的三个文件复制到 `docs/specs/$ARGUMENTS/`：
   - `requirements.md`
   - `design.md`
   - `tasks.md`
3. 在三个文件中将 `{{MODULE}}` 替换为 `$ARGUMENTS`。
4. 在 `requirements.md` 中，交互式向我询问：
   - 一句话用途
   - 主要用户场景（1-3 条）
   - 成功指标（可衡量的）
   - 硬性约束（延迟、内存、依赖）
5. 将从我处获得的信息填入，其余保留为 `TODO:` 标记。
6. 暂不填写 `design.md` 或 `tasks.md` — 那些留待需求 review 后的下一个迭代。
7. 展示最终的 `requirements.md` 并提醒我开一个标记为 `spec:$ARGUMENTS` 的 PR。

规则：
- 不写任何实现代码。此命令仅涉及文档。
- 不发明我未陈述的需求。如有不清楚的，请询问。

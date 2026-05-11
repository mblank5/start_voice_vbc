# Spec 文档

每个模块一个子目录。内含：`requirements.md`、`design.md`、`tasks.md`。

## 工作流程

1. 运行 `/new-spec <module>` — 将 `_template/` 复制到 `docs/specs/<module>/`，交互式填写 `requirements.md`。
2. 开一个标记为 `spec:<module>` 的 PR。团队仅 review 需求部分。
3. 合入后，填写 `design.md` 并开另一个 PR。
4. 设计合入后，填写 `tasks.md` 并开始实现。

这个三步流程是刻意的：在模糊需求之上 review 500 行设计，正是团队交付错误产物的方式。

## 当前 spec

每个 agent 和每个主要服务都应在此处有 spec 条目。Phase 0 仅交付模板 — spec 由各负责团队填写。

- `system-agent/` — (TODO)
- `nav-agent/` — (TODO)
- `vehicle-agent/` — (TODO)
- `music-agent/` — (TODO)
- `wiki-agent/` — (TODO)
- `memory-agent/` — (TODO)
- `manual-qa-agent/` — (TODO)
- `tool-registry/` — (TODO)
- `state-center/` — (TODO)
- `prompt-center/` — (TODO)

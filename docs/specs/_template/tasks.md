# {{MODULE}} — 任务

> 在 `design.md` review 完成后填写此文件。每个任务应足够小，使得一次 Claude Code 会话即可用简洁的 prompt 完成。

## 里程碑

### M1 — 骨架接入
- [ ] 如需扩展契约（`packages/contracts/`）
- [ ] Agent / 服务类已存在，使用正确基类 + CLAUDE.md
- [ ] 契约测试通过（类满足基类要求）
- [ ] 已注册到相关 bootstrap 中（`services/tool-registry/registry_config.yaml`、agent harness 等）

### M2 — 快乐路径跑通 sandbox
- [ ] Mock tool 已实现
- [ ] 场景 `happy_path/{{MODULE}}.yaml` 通过
- [ ] Prompt（如有）有 ≥1 条 eval 通过
- [ ] 延迟微基准测试已添加

### M3 — 边界用例 + 集成
- [ ] Real tool 实现已接入（或标记 NotImplemented 并附理由）
- [ ] 确认 / 错误路径已有场景覆盖
- [ ] 针对 dev 集群的集成测试

### M4 — 加固
- [ ] 来自挖掘的 badcase 场景（如有）
- [ ] Runbook 位于 `docs/runbooks/{{MODULE}}.md`
- [ ] 仪表盘面板已添加到 `observability/dashboards/`

## 待办

（就绪后将条目移入里程碑）

- TODO

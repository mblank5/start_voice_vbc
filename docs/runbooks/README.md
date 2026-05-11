# 运维手册

每个服务一个文件。服务上线前必须完成。每年 review 一次。

使用 `/runbook <service>` 从 `_template/runbook.md` 生成骨架并自动填充可从代码推导的部分（入口点、环境变量、端口）。你需要手动填写 SLO、告警、故障模式和恢复流程。

## 状态

Phase 0 — 仅模板。各服务的 runbook 将在其 spec 到达里程碑 M4（加固）时填写，参见 `docs/specs/<service>/tasks.md`。

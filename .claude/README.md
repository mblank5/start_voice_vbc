# .claude/

团队共享的 Claude Code 配置。**已提交至 git**，自动加载。

## commands/

每位工程师均可使用的斜杠命令：

| 命令 | 用途 |
|---|---|
| `/new-spec <module>` | 创建 `docs/specs/<module>/{requirements,design,tasks}.md` |
| `/new-agent <name>` | 在 `agents/<name>-agent/` 下生成领域 Agent 脚手架 |
| `/new-tool <category> <name>` | 生成包含 real + mock 实现的 tool 脚手架 |
| `/new-scenario <slug>` | 编写 sandbox 场景 YAML |
| `/write-adr <title>` | 起草一份新的 ADR |
| `/review-pr` | 用团队规范自审当前分支 |
| `/mine-badcase <trace-id>` | 将线上 trace 转为 sandbox 场景 + eval 条目 |
| `/runbook <service>` | 从代码生成 runbook 骨架 |

## settings.json

团队级权限与环境配置。个人覆盖项放在 `settings.local.json`（已 gitignore）。

## 维护准则

- 当某个 prompt 模式变得有价值时，把它提升为此处的 command。
- 当某个 command 被证明有误时，删除它 — 不要留下过时的指引。
- 会话导出应放在 `docs/prompts_archive/`，而非 `.claude/sessions/`（已 gitignore）。

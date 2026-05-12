# 新人上手 — 30 分钟完成首次成功运行

欢迎。本文档是契约：**如果你按照这些步骤操作但某个步骤失败了，那是仓库的 bug，不是你的问题。请报告。**

## 0. 前置条件

- Python 3.12+
- [uv](https://github.com/astral-sh/uv)（包管理器）
- Docker（后续本地平台服务需要）
- 内部集群访问权限（用于 LLM / ASR / TTS 服务 — sandbox 不需要）
- Claude Code 已配置 GLM-4.5 作为模型

## 1. 克隆与安装（5 分钟）

```bash
git clone git@github.com:<org>/voice-vbc.git
cd voice-vbc
uv sync
```

## 2. 按顺序阅读以下文档（10 分钟）

1. 根目录 `README.md` — 概览我们在做什么。
2. 根目录 `CLAUDE.md` — **团队规范**。Claude Code 每个会话自动加载。
3. `docs/adr/README.md` — 塑造一切的七项架构决策。
4. `services/README.md` — 10 个服务及其延迟预算。

先别急着读代码。先读文档。

## 3. 运行 sandbox 干跑（2 分钟）

```bash
uv run python -m sandbox.runtime \
    --scenario sandbox/scenarios/nav_complex_multi_turn.yaml \
    --dry-run
```

预期：场景的 JSON 摘要。如果失败，停下来，在 #voice-vbc-dev 频道求助。

## 4. 运行测试（3 分钟）

```bash
uv run pytest -q
```

全部绿灯？你的环境已完全就绪。

## 5. 选取你的第一个任务（10 分钟）

打开 `docs/specs/<your-module>/tasks.md` 中的 spec。找一个标记为 `M1`（骨架里程碑）的任务。在你的团队频道认领它。

写任何代码之前，先打开该模块的 `CLAUDE.md`。它会告诉你这个模块做什么、延迟预算是多少、哪些行为是被禁止的。

## 6. 做一个改动

vibe-coding 循环：

```
┌─ (1) 阅读相关文件 — 使用 `/read` 或 `grep` ──────┐
│                                                   │
│   (2) 如果任务 >1 天 → 先 `/new-spec`             │
│                                                   │
│   (3) 小 diff（<200 行）通过 Claude Code 完成      │
│                                                   │
│   (4) `/review-pr` — 按规范自审                    │
│                                                   │
│   (5) `uv run pytest -q` — 测试通过               │
│                                                   │
│   (6) 开 PR；描述中链接 ADR + prompt               │
└───────────────────────────────────────────────────┘
```

## 7. 你的第一个 PR

你的第一个 PR 应该很简单：挑一个 CLAUDE.md 或 README 中的 TODO，修复它，开一个 PR。这样可以用低风险的方式走通完整流程。

## 各功能对应位置

| 想要... | 去... |
|---|---|
| 新增一个 agent | `/new-agent <name>`，然后填写 `docs/specs/<name>-agent/` |
| 新增一个 tool | `/new-tool <category> <name>`，然后编辑两个实现 |
| 添加 sandbox 场景 | `/new-scenario <slug>` |
| 修改 prompt | `packages/prompts/templates/<area>/<id>.v<ver>.yaml`，升 `version` |
| 做架构决策 | `/write-adr <title>` |
| 调查线上 badcase | `/mine-badcase <trace-id>` |
| 写 runbook | `/runbook <service>` |

## 术语表

参见根目录 `CLAUDE.md` §9。如果缺少某术语，请在你的下一个 PR 中添加。

## 求助

- 团队频道：#voice-vbc-dev
- 架构问题：在相关 `docs/adr/*.md` 中找到 ADR 作者并 @
- "我被 X 的访问权限卡住了"：在频道发帖，@ on-call

## 开启 GitHub Pages（可选）

仓库里 `web/` 下有一个纯静态的对话 Demo，通过 `.github/workflows/pages.yml`
自动部署。第一次用时，管理员需要在 GitHub 上把 Pages 开关打开：

1. 进仓库 **Settings → Pages**。
2. **Build and deployment** → **Source** 选 **GitHub Actions**（不是 Branch）。
3. 保存后，push 一次 `phase-0-skeleton` 或 `main` 的 `web/**` 变更，workflow
   会自动跑。部署成功后访问 `https://<owner>.github.io/<repo>/`。
4. 第一次访问时，在左侧面板填 LongCat API Key（存在浏览器 localStorage，不上传）。

细节见 [`web/README.md`](../web/README.md)。

## 离开前（交接清单）

任何计划离开 >3 天时：

- [ ] 已分配任务有状态评论或已重新分配。
- [ ] 进行中的 PR 有足够描述让队友可以接手。
- [ ] 你有价值的 prompt 已放入 `docs/prompts_archive/`。
- [ ] 尚未转化为 badcase 的线上发现 — 至少已作为 issue 记录。

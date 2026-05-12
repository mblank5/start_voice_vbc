# voice-vbc

[![CI](https://github.com/mblank5/start_voice_vbc/actions/workflows/ci.yml/badge.svg)](https://github.com/mblank5/start_voice_vbc/actions/workflows/ci.yml)

车载语音助手。多 Agent 架构。基于 ReAct。自部署于 10×H200。

> **初次接触本仓库？** 从 [`docs/onboarding.md`](docs/onboarding.md) 开始 — 30 分钟完成首次成功运行。
>
> **使用 Claude Code？** 阅读 [`CLAUDE.md`](CLAUDE.md) — 团队规范，每个会话自动加载。

---

## 架构概览

```
    mic ──► VAD ──► ASR ──► ┌─────────────────────────────┐ ──► TTS ──► speaker
                            │        System Agent         │
                            │   (ReAct: 规划 + 组合)       │
                            └────────────┬────────────────┘
                                         │ 并行扇出
        ┌──────────┬──────────┬──────────┼──────────┬──────────┬──────────┐
        ▼          ▼          ▼          ▼          ▼          ▼          ▼
       nav      vehicle     music       wiki      memory    manual-qa   ...
        │          │          │          │          │          │
        └──────────┴──────────┴──────────┴──────────┴──────────┘
                                │  (通过 Tool Registry / MCP Hub 调用 tool)
                                ▼
                   ┌─────────────────────────────┐
                   │  State Center   Context C.  │
                   │  Prompt Center  Telemetry   │
                   └─────────────────────────────┘
```

## 仓库结构

参见 [`CLAUDE.md` §5](CLAUDE.md)。

## 核心设计决策

| 主题 | 决策 | ADR |
|---|---|---|
| Agent 协议 | MCP 加本地扩展 | [0001](docs/adr/0001-mcp-as-agent-protocol.md) |
| 仿真/生产一致性 | 传输层无关接口 + 双重绑定 | [0002](docs/adr/0002-transport-agnostic-sim-prod.md) |
| Trace 后端 | Langfuse（自部署） | [0003](docs/adr/0003-langfuse-as-trace-backend.md) |
| Prompt 管理 | Git 源 + 运行时中心 + CI eval 门禁 | [0004](docs/adr/0004-prompt-management.md) |
| 端云状态 | WebSocket + 版本化事件 + 快照 | [0005](docs/adr/0005-edge-cloud-state-sync.md) |
| 规划 | ReAct 并行动作 + 预算 | [0006](docs/adr/0006-react-with-parallel-actions.md) |
| 延迟预算 | 端到端 1500 ms | [0007](docs/adr/0007-latency-budget.md) |

## 快速开始

```bash
# 1. 安装
uv sync

# 2. 启动本地依赖服务（tool-registry、state-center、prompt-center、langfuse）
make dev-up

# 3. 运行 sandbox 示例场景
python -m sandbox.runtime --scenario sandbox/scenarios/nav_complex_multi_turn.yaml
```

## 在线 Demo

一个纯浏览器的对话 Demo 部署在 GitHub Pages，走 LongCat OpenAI 兼容接口直连 LLM：

- 地址：`https://<owner>.github.io/<repo>/`（仓库开启 Pages 后生效 —— 见
  [`docs/onboarding.md` §开启 Pages](docs/onboarding.md#开启-github-pages-可选)）。
- 复刻了 System Agent 的 **plan → dispatch → compose** 架构，tools 走浏览器里的 mock。
- 代码与说明：[`web/README.md`](web/README.md)。
- API key 由用户填入、只存 `localStorage`，不会进仓库。

## 状态

Phase 0 — 仅骨架。尚无 Agent 包含真实逻辑。各模块计划参见 `docs/specs/`。

# voice-vbc — Claude Code + GLM-4.5 团队规范

> 本文件在 Claude Code 每个会话中 **始终加载**。每位工程师、每个 Agent、每个 PR 都必须遵守。
> 如果此处的规则与你想做的事情冲突，**请停下并新建一个 ADR**。

---

## 1. 我们在做什么

一个生产级车载语音助手：

- **1 个 System Agent**：规划 + 组合最终 TTS 回复
- **6 个领域 Agent**：`nav` / `vehicle` / `music` / `wiki` / `memory` / `manual-qa`
- **规划范式**：ReAct，带 **有限轮次** + **并行动作** + **时间预算**
- **模型**（自部署于 10×H200）：Qwen3-ASR、Qwen3-TTS、Qwen3-35B-A3B
- **部署**：云端服务 + 2 台台架车机（car HMI）

当前不在范围内：手机 App、语音克隆、纯离线模式。

---

## 2. 四条架构原则（不可违反）

1. **契约优先** — Agent↔Agent、Agent↔Tool、Agent↔State、Edge↔Cloud：先定 schema，再写代码。所有 schema 存放于 `packages/contracts/`。
2. **一切皆 Trace** — 每次交互产出一条结构化 trace（输入、计划、工具调用、状态快照、输出、评分）。同一条 trace 驱动调试、评测、回放、标注、回归。
3. **Prompt 即代码** — 每个 prompt 有 `id`、`semver`、`hash` 以及独立的 eval 集。修改 prompt 必须通过其 eval 才能合入。
4. **沙箱优先** — 新 Agent 或 tool 必须先在 `sandbox/` 跑绿，再接入真实流水线。

---

## 3. 性能规范（强制，仓库对性能敏感）

- **热路径全部异步。** `asyncio` + `uvloop`。禁止同步 HTTP、同步文件 IO、禁止请求路径上 `time.sleep`。
- **仅 Pydantic v2。** 使用 `model_validate` / `model_dump`，不使用 v1 API。
- **JSON → `orjson`。** 热路径禁止使用标准库 `json`。
- **HTTP → `httpx.AsyncClient` 并带连接池。** 禁止每次请求创建新 client。
- **LLM 调用默认流式。** 除非明确声明为离线批处理。
- **线路上禁止 pickle。** 绝不允许。
- **日志必须结构化。** 使用 `structlog`。禁止 `print`，禁止不带字段的 f-string 日志。
- **热路径数据结构**：优先用 `dict` 查找代替 list 扫描。固定形状记录优先用 tuple 代替 dict。
- **Rust 允许** 用于 gateway / state-center / telemetry-collector / 音频转发器。其余均为 Python，除非有 ADR 说明。

如果一个代码变更在热路径上增加了延迟，PR 必须包含 before/after 微基准测试。

---

## 4. ReAct 规划 — 硬约束

System Agent 使用 ReAct，但有以下不可商量的护栏：

- **轮次预算**：默认 3 个 Thought-Action-Observation 循环。可按场景配置，但绝不可无上界。
- **时间预算**：软超时触发 `early_stop` 并返回最佳部分答案。绝不可在某个 tool 上阻塞超出预算。
- **并行动作**：一个 Thought 可产出多个 Action 并发执行。Harness 扇出、扇入，将所有 observation 在一个轮次内反馈。
- **流式**：如果计划允许，composer 可在最后一条 observation 仍在到达时就开始输出 TTS 文本。

参见 `docs/adr/0006-react-with-parallel-actions.md`。

---

## 5. 目录结构（各模块所在位置）

```
packages/contracts/     所有 schema（Pydantic v2）
packages/core/          基类 + 传输层抽象
packages/prompts/       prompt 模板 + 注册中心 + eval
harness/                ReAct 执行器、调度器、会话
services/               可独立部署的服务
agents/                 system-agent + 6 个领域 agent
tools/                  tool 实现（真实 + mock）
sandbox/                场景、回放、批量运行器
eval/                   数据集、指标、badcase 挖掘、自动标注
edge/                   台架车机桥接、音频 IO、状态同步客户端
observability/          仪表盘、告警、链路追踪约定
infra/                  k8s、CI、脚本
docs/adr/               架构决策记录
docs/specs/             各模块的需求/设计/任务
docs/runbooks/          运维手册
```

---

## 6. 我们如何 vibe-code（Claude Code + GLM-4.5）

### 开始任何任务之前

1. **先读后写。** 使用 `read` / `grep`。不要凭记忆生成代码。
2. **查看相关 `CLAUDE.md`。** 每个模块都有自己的。它不覆盖全局规则，但收窄上下文。
3. **如果任务跨度 >1 天或 >1 个模块 → 先写 spec** 放在 `docs/specs/<module>/`。
4. **如果任务引入了横切决策 → 先写 ADR** 放在 `docs/adr/`。

### 编码时

- 每个 turn 的 diff **< ~200 行**。超出则拆分。
- **先更新** `contracts/`，再更新实现。
- 新依赖？PR 中讨论后再添加。
- 实现架构决策时，在代码注释中引用 ADR 编号。

### 提交 PR 时

- PR 描述必须包含：
  1. 改了什么（列表）
  2. 实现了哪个 ADR / spec
  3. 如果变更是 vibe-coded 的，附上关键 prompt（粘贴或链接到 `docs/prompts_archive/`）
  4. 对热路径的延迟影响（如有）
- 请人类 review 之前，先运行 `/review-pr`。

---

## 7. GLM-4.5 专项注意事项

- GLM 在极长上下文时容易降级。保持各模块 `CLAUDE.md` 精简；它们会叠加。
- GLM 偶尔会编造函数签名。生成代码后，**务必用 `grep` 验证导入的名称确实存在。**
- 工具调用稳定性在 ≤5 个 tool 时表现良好。菜单更大时，先做摘要。
- 让 GLM 重构时，它喜欢重写整个世界。明确约束范围："只动文件 X，只动函数 Y"。

---

## 8. 禁止行为（除非有 ADR 允许）

- 在热路径上使用 LangChain / LangGraph / 任何重量级 agent 框架
- 跨模块的全局可变状态
- 修改 `contracts/` 但不在同一 PR 中更新所有实现
- 静默异常（`except:` / 裸 `except Exception: pass`）
- 提交密钥、`.env`、trace 转储、>1MB 的音频样本
- 未经对方 review 就修改其他团队的 agent

---

## 9. 术语表（唯一权威来源）

- **System Agent** — 唯一的主 agent，负责规划和组合。不叫"main agent"或"master agent"。
- **Domain Agent** — 专域 agent（nav / vehicle / music / wiki / memory / manual-qa）。
- **Tool** — agent 可调用的原子能力。注册在 `tool-registry` 中。
- **Session** — 一次用户交互；可包含多个 turn。
- **Turn** — 一次（用户语音 → 助手回复）循环。
- **ReAct cycle** — 一个 turn 内的一个 Thought → Action(s) → Observation 步骤。
- **Persona** — 用户可配置的助手人格档案。
- **Long-term memory** — 用户属性、关系、偏好。
- **Episodic memory** — 过去发生的事件（事件、地点、时间）。
- **Scenario** — 驱动 sandbox 的 YAML 脚本（mock 状态 + 预设事件 + 预期行为）。
- **Trace** — 完整 turn 的一条结构化记录；可观测性的核心产物。

如果缺少某术语，请在引入该术语的同一 PR 中添加到此处。

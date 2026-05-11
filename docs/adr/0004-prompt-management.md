# ADR 0004: Prompt 管理 — git 为真相源 + 运行时注册中心 + CI eval 门禁

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## 背景

Prompt 是一等工程产物。它们必须可 review、可版本化、可 diff、可测试，且可在运行时切换而无需部署。我们要防止的失败模式是：工程师修改了一个 prompt，手动测试"看起来没问题"，但质量在线上悄悄回退。

## 备选方案

### 方案 A — Git 模板 + 内存注册中心 + 强制 eval 门禁
- 优势：PR 可 review、可 hash、有版本。Eval 门禁阻断回退。通过 prompt-center 服务热更新。
- 劣势：需要构建注册中心和运行器。纪律要求：每个 prompt 必须有 eval 数据集。

### 方案 B — Langfuse 托管的 prompt
- 优势：UI 可编辑。对非工程师友好。
- 劣势：分裂了真相源。PR 不再捕获 prompt 变更。Review 更困难。

### 方案 C — Prompt 写在 Python 字符串常量中
- 优势：零工具依赖。
- 劣势：不部署就无法 A/B。与代码混合时难以 diff + review。

## 决策

**方案 A。** Prompt 存放于 `packages/prompts/templates/<area>/<id>.v<ver>.yaml`。
每个模板声明输入、模型、内容，以及 ≥1 条 eval 条目。CI 对每个变更的 prompt 运行 `packages.prompts.eval_runner`，达不到阈值即阻断。运行时，`services/prompt-center` 提供已解析的 prompt；内存查找耗时微秒级。

没有 eval 的 prompt 不可上线。没有 eval 的 prompt 是团队不信任的 prompt。

## 后果

- 每位团队成员可在本地运行 `uv run python -m packages.prompts.eval_runner <id>` 检查修改。
- 添加新 prompt = 新 YAML + 新 jsonl 数据集。必须两者兼备。
- 热更新允许在不重新部署的情况下紧急修复 prompt（仍需经过 PR + CI）。

## 参考

- `packages/prompts/README.md`
- `packages/prompts/templates/system_agent/planner.v1.yaml`
- `services/prompt-center/README.md`

# ADR 0002: 传输层无关接口实现仿真/生产一致性

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## 背景

我们希望 sandbox 运行和生产运行执行 **相同的 agent 代码**。差异仅限于配置 — 绝不涉及行为。缺少这一不变量，sandbox 就是骗子：通过的用例并不意味着生产也通过。

## 备选方案

### 方案 A — 传输层无关的 `Transport` + `StateBackend` 抽象，双重绑定
- 优势：Agent 代码仅导入抽象接口。切换只需 bootstrap 中改一行。
  Mock 可以很复杂（场景驱动）且不泄漏到 agent 代码中。
- 劣势：每个新的集成点都需要一个 mock 绑定。有初始开销。

### 方案 B — 在 sandbox 中用本地 HTTP 服务器 stub 外部服务
- 优势：精确的网络保真度。
- 劣势：sandbox 运行更慢，更难确定性，更难调试。

### 方案 C — 按行为的功能开关
- 优势：细粒度。
- 劣势：条件分支散布于代码库。违反"一条代码路径"原则。

## 决策

**方案 A。** Agent 通过 `AgentContext` 获取 `Transport` 和 `StateBackend`。生产环境启动 `HttpTransport` + `CloudStateBackend`。Sandbox 启动 `InProcTransport` + `SandboxStateBackend`。Agent 代码永远不按环境分支。

Tool 实现遵循相同模式：一个 `BaseTool` 接口，两个实现（`*_real.py` 和 `*_mock.py`），通过 `VOICE_VBC_TRANSPORT` 在导入时路由。

## 后果

- 每个新的外部依赖 **必须** 在同一 PR 中附带 mock 绑定。
- Sandbox 运行快速（无网络）且确定性（mock 消费场景数据）。
- 回放（将生产 trace 重跑为 sandbox）变得简单直接：mock transport 从 trace 中拉取录制的 tool 响应。

## 参考

- `packages/core/transport.py`
- `packages/core/state_backend.py`
- `tools/nav_tools/find_poi.py`（规范模式）

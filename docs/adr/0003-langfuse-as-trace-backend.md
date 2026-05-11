# ADR 0003: Langfuse 作为 LLM trace 后端

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## 背景

我们需要同时覆盖系统级（HTTP span、延迟、错误）和 LLM 级（prompt、completion、带 payload 的 tool call）的可观测性。标准 OTEL 后端（Tempo、Jaeger）擅长前者但在后者上较弱。

## 备选方案

### 方案 A — Langfuse（自部署）用于 LLM，OTEL/Tempo 用于系统
- 优势：Langfuse 原生支持 LLM：prompt 版本管理、session 分组、payload 存储、人工标注 UI。OTEL 覆盖其余一切。两者均为 OSS、可自部署。
- 劣势：需要看两个 UI。通过 `trace_id` 桥接。

### 方案 B — Phoenix (Arize)
- 优势：同样原生支持 LLM。
- 劣势：在我们的规模下自部署方案不够成熟，标注体验不同。

### 方案 C — 自研
- 优势：完全控制。
- 劣势：这不是我们的本职工作。我们在做语音助手，不是可观测平台。

## 决策

**Langfuse 自部署**，用于带 payload 的 LLM 级 trace。**OTEL → Tempo + Grafana** 用于系统级 span。两者共享我们在 turn 开始时生成的 `trace_id`，在任一 UI 中单次查询即可链接到另一个。

telemetry-collector 服务负责扇出：所有服务发射 OTLP；collector 富化并将过滤后的子集（LLM / tool span）发送到 Langfuse。

## 后果

- 我们的 `Span` 契约是两者兼容的超集。
- 做 badcase review 的人员主要在 Langfuse 中工作（prompt + 推理视图是他们需要的）。
- PR Review / 事故调查通常从 Grafana 开始（延迟、错误），然后通过 trace id 钻入 Langfuse。

## 参考

- `services/telemetry-collector/README.md`
- `packages/contracts/telemetry_schema/records.py`

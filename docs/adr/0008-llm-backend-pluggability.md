# ADR 0008：LLM 后端可插拔 + 先接 LongCat

- 状态：Accepted
- 日期：2026-05-11
- 决策人：核心团队

## 背景

MVP 和并发 demo 跑在 MockLLMClient 上（规则驱动，零网络），这在 CI 和单元测试里好用，
但我们必须证明**架构能接真 LLM 不返工**。

团队提供了 LongCat 的 OpenAI 兼容接口（`https://api.longcat.chat/openai`）作为第一批
真实 LLM 后端。这个 ADR 记录：怎么接、怎么切、怎么保持 sandbox 确定性。

## 备选方案

### 方案 A —— 直接在 SystemAgent / Planner 里硬写 LongCat client
- 优点：最简单。
- 缺点：违反 ADR-0002 的 sim/prod 一致性原则；CI 强依赖外部 API；切模型要改业务代码。

### 方案 B —— LLM 作为 Transport 的一部分
- 优点：统一抽象面。
- 缺点：LLM 调用的语义（messages → string）和 Transport（agent/tool RPC）差别太大，硬混一起反而难用。

### 方案 C（选定）—— 独立的 `LLMClient` 抽象 + 工厂按环境绑定
- `packages/core/llm_client.py`：`LLMClient` 抽象基类，只暴露 `async chat(messages, **kw)`。
- `packages/core/llm_clients/longcat.py`：真实实现，`httpx.AsyncClient` + 连接池 + orjson。
- `sandbox/mock_llm.py`：规则驱动 Mock（已有）。
- `sandbox/llm_factory.py`：`build_llm(kind)` 按 CLI 参数 / `VOICE_VBC_LLM` env /
  `LONGCAT_API_KEY` 是否存在三级优先级决定。

Agent 代码**只依赖 `LLMClient`**。切 Mock / LongCat 是启动时一行配置。

## 决策

采用方案 C。Sandbox CLI 新增 `--llm {auto,mock,longcat}` 参数，默认 `auto`（有
`LONGCAT_API_KEY` 则 longcat，否则 mock）。

## 影响

- CI / 单元测试默认 mock，确定性保留。
- 真实 LLM 集成测试（`sandbox/tests/test_real_llm_longcat.py`）在有 `LONGCAT_API_KEY`
  时才跑；本地开发者一行 env 打开。
- Planner 的 JSON 解析必须鲁棒（容忍 code fence / 前言）—— 已加。
- 真实 LLM 下 end-to-end p95 ≈ 4 秒（2 次 LLM 调用 × ~2 秒），**远超 ADR-0007 的 1500 ms 预算**。
  后续必须做：
  1. Planner 和 composer 使用流式输出
  2. Composer 在最后一个 observation 到达前就开始起草
  3. vLLM 开启 prefix cache，长 system prompt 不重复 prefill
  4. 考虑让 planner 和 composer 共享上下文，减少一次 prefill

这是数据驱动的下一轮 Phase 目标。

## 未决问题

- LongCat 模型对 `response_format: json_object` 的支持程度待验证。已传但未强依赖。
- 长期是否要切到自托管 Qwen3-35B-A3B（见 `services/llm-inference`）—— LongCat 是过渡。

## 引用

- `packages/core/llm_clients/longcat.py`
- `sandbox/llm_factory.py`
- `sandbox/tests/test_real_llm_longcat.py`
- ADR-0002（sim/prod 一致性 —— LLM 层的相同模式）
- ADR-0007（延迟预算 —— 本 ADR 暴露的差距）

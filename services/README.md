# services/

可独立部署的服务。每个子目录是一个服务，有自己的 `pyproject.toml`、`Dockerfile` 和 `README.md`。服务间仅通过 `packages/contracts/` 中的契约通信。

## 清单

### 模型服务
| 服务 | 角色 | 硬件 |
|---|---|---|
| `asr-service` | Qwen3-ASR 流式转写 | 2×H200 |
| `tts-service` | Qwen3-TTS 流式合成 | 2×H200 |
| `vad-service` | Silero / 现成 VAD | CPU |
| `llm-inference` | Qwen3-35B-A3B 通过 vLLM 服务 | 2×H200 |

### 平台
| 服务 | 角色 |
|---|---|
| `tool-registry` | MCP Hub。Tool 发现、分发、单 tool 配额 + 鉴权。 |
| `state-center` | 端云状态同步。WebSocket 扇出 + 版本化快照。 |
| `context-center` | 按 turn 的上下文快照。滑动窗口 + 记忆引用。 |
| `prompt-center` | 运行时 prompt 解析（源自 git）。热更新 + A/B。 |
| `telemetry-collector` | OTEL collector sidecar；发送至 Langfuse + Grafana。 |
| `gateway` | Edge↔Cloud WebSocket 网关；鉴权、路由、打断。 |

## 硬件分配（目标）

| 资源池 | GPU | 用途 |
|---|---|---|
| LLM | 2×H200 | vLLM 服务 Qwen3-35B-A3B，tensor-parallel 2 |
| ASR | 2×H200 | Qwen3-ASR 流式 |
| TTS | 2×H200 | Qwen3-TTS 流式 |
| Dev | 2×H200 | 共享实验、微调试验 |
| Reserve | 2×H200 | 压力测试、eval 运行、微调 |

## 延迟预算（端到端 1500 ms，参见 ADR-0007）

| 阶段 | 预算 (ms) | 负责服务 |
|---|---|---|
| VAD 语音结束 | 200 | `vad-service` |
| ASR partial → final | 300 | `asr-service` |
| Context + State 获取 | 50 | `context-center`, `state-center` |
| System planner | 350 | `llm-inference` + System Agent |
| Domain agent + tools（并行） | 400 | Agents + `tool-registry` |
| System composer + TTS 首 chunk | 350 | `llm-inference` + `tts-service` |
| 网络 + 缓冲 | 150 | `gateway`, edge |
| **合计** | **1500 (p95)** | |

超出预算的服务 **必须** 在其 trace 中记录超额部分；CI 仪表盘在回退时告警。

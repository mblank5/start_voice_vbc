# services/

Independently deployable services. Each subdirectory is one service with its own
`pyproject.toml`, `Dockerfile`, and `README.md`. Services communicate only via the contracts
in `packages/contracts/`.

## Inventory

### Model serving
| Service | Role | Hardware |
|---|---|---|
| `asr-service` | Qwen3-ASR streaming transcription | 2×H200 |
| `tts-service` | Qwen3-TTS streaming synthesis | 2×H200 |
| `vad-service` | Silero / off-the-shelf VAD | CPU |
| `llm-inference` | Qwen3-35B-A3B via vLLM | 2×H200 |

### Platform
| Service | Role |
|---|---|
| `tool-registry` | MCP Hub. Tool discovery, dispatch, per-tool quota + auth. |
| `state-center` | Edge/cloud state sync. WebSocket fan-out + versioned snapshots. |
| `context-center` | Per-turn context snapshots. Rolling window + memory refs. |
| `prompt-center` | Runtime prompt resolution (from git source). Hot reload + A/B. |
| `telemetry-collector` | OTEL collector sidecar; ships to Langfuse + Grafana. |
| `gateway` | Edge↔cloud WebSocket gateway; auth, routing, barge-in. |

## Hardware allocation (target)

| Pool | GPUs | Purpose |
|---|---|---|
| LLM | 2×H200 | vLLM serving Qwen3-35B-A3B, tensor-parallel 2 |
| ASR | 2×H200 | Qwen3-ASR streaming |
| TTS | 2×H200 | Qwen3-TTS streaming |
| Dev | 2×H200 | Shared experiments, fine-tune trials |
| Reserve | 2×H200 | Load tests, eval runs, finetune |

## Latency budget (end-to-end 1500 ms, see ADR-0007)

| Stage | Budget (ms) | Owner service |
|---|---|---|
| VAD end-of-speech | 200 | `vad-service` |
| ASR partial → final | 300 | `asr-service` |
| Context + State fetch | 50 | `context-center`, `state-center` |
| System planner | 350 | `llm-inference` + System Agent |
| Domain agent + tools (parallel) | 400 | Agents + `tool-registry` |
| System composer + TTS first chunk | 350 | `llm-inference` + `tts-service` |
| Network + buffers | 150 | `gateway`, edge |
| **Total** | **1500 (p95)** | |

A service that breaches its budget MUST add the overage to its trace; CI dashboards alert on
regression.

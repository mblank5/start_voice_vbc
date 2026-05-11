# ADR 0007: 端到端延迟预算 1500 ms（p95）

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## 背景

车内语音体验对延迟极其敏感。用户感知 >~1.5 s 的回复为迟钝；>~2.5 s 则感觉坏了。我们必须在架构选择使其无法挽回之前现在就设定预算，并让每个服务各自遵守。

## 决策

**端到端 p95 ≤ 1500 ms**，从用户说话结束（VAD final）到第一帧 TTS 音频到达扬声器。

各阶段预算：

| 阶段 | 预算 (ms) | 负责方 |
|---|---|---|
| VAD 语音结束 | 200 | vad-service |
| ASR partial→final | 300 | asr-service |
| Context + State 获取（并行） | 50 | context-center, state-center |
| System planner（LLM 首 token + 解码） | 350 | llm-inference + System Agent |
| Domain agent + tools（并行，首个有效结果） | 400 | agents + tool-registry |
| System composer + TTS 首 chunk | 350 | llm-inference + tts-service |
| 网络 + 缓冲 | 150 | gateway, edge |
| **合计** | **1500** | |

总和为 1800。我们超额预订 20%，因为阶段间存在重叠（流式重叠 compose/TTS、并行 state 获取等）。无重叠的实际最坏情况为 1800；有重叠时我们实际可控制在 1500。

## 后果

- 每个服务用 p95/p99 仪表盘追踪其阶段延迟。
- 任何服务超标触发告警，并要求在下周的周会中说明。
- ReAct 执行器的默认时间预算为 1000 ms（留 500 ms 给 IO 阶段）。
- 如果新增 agent 会突破该预算，新增该 agent 的 ADR 必须明确重新协商预算。

## 参考

- `services/README.md` 延迟预算表
- ADR-0006（ReAct 的约束源自本预算）

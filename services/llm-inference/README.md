# llm-inference

Qwen3-35B-A3B behind vLLM. Used by System Agent planner/composer and any domain agent that
needs LLM reasoning.

## Interface

OpenAI-compatible `/v1/chat/completions` with streaming.

## SLO

- First token: p95 ≤ 250 ms
- Inter-token: p95 ≤ 40 ms
- Availability: 99.5%

## Hardware

2×H200, tensor-parallel 2. MoE: 35B total, ~3B active.

## Key env

`LLM_INFERENCE_URL`, `LLM_INFERENCE_MODEL`

## TODO in Phase 1

- vLLM serve config
- Speculative decoding evaluation
- Prefix cache tuning for long system prompts

# gateway

Edge ↔ cloud WebSocket gateway. The only externally-facing service.

## Responsibilities

- WebSocket termination, TLS, auth (device + user tokens)
- Multiplex audio (ASR in, TTS out), state events, control messages
- Barge-in detection: on inbound VAD speech_start during TTS, cancel TTS + notify harness
- Backpressure: drop audio frames before dropping control messages
- Route session → available cloud instance; sticky binding for turn duration

## Interface

- WebSocket `/ws/session`: framed binary+JSON multiplex

## SLO

- Connection setup p95 ≤ 100 ms
- Frame forwarding latency p95 ≤ 20 ms
- Availability: 99.9%

## Rust candidacy

Primary Rust candidate. Python prototype ships Phase 1; Rust port evaluated once load testing
starts (expected Phase 2).

## Key env

`GATEWAY_URL`, TLS cert paths, auth backends.

# vad-service

Off-the-shelf VAD (Silero by default). Runs CPU-only.

## Interface

WebSocket `/v1/vad/stream`: binary PCM in, JSON events out (`{kind: speech_start|speech_end, ts_ms}`).

## SLO

- speech_start latency: p95 ≤ 80 ms
- speech_end latency: p95 ≤ 200 ms after actual silence

## Hardware

CPU. Deploy close to the edge to minimize RTT (same region as gateway).

## Key env

`VAD_SERVICE_URL`

## TODO in Phase 1

- Tune min_speech_ms / min_silence_ms for in-vehicle noise
- Integrate with gateway for barge-in detection

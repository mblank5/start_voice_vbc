# asr-service

Qwen3-ASR streaming transcription. Consumes PCM frames, emits partial + final transcripts.

## Interface

WebSocket `/v1/asr/stream`: binary PCM in, JSON messages out (`{kind: partial|final, text, ...}`).

## SLO

- First partial: p95 ≤ 150 ms after speech start
- Final: p95 ≤ 300 ms after VAD end-of-speech

## Hardware

2×H200.

## Key env

`ASR_SERVICE_URL`

## TODO in Phase 1

- Frame size / chunk tuning
- Hot-word boosting for in-vehicle vocab (车型名, POI)
- Barge-in / cancellation semantics

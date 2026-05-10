# tts-service

Qwen3-TTS streaming synthesis. Consumes text chunks, emits PCM frames.

## Interface

WebSocket `/v1/tts/stream`: JSON text chunks in (`{text, persona_id, final}`), binary PCM out.

## SLO

- First audio chunk: p95 ≤ 250 ms after first text chunk
- Time-to-silence after `final=true`: p95 ≤ 150 ms

## Hardware

2×H200.

## Key env

`TTS_SERVICE_URL`

## TODO in Phase 1

- Persona voice bindings (multiple speakers per persona)
- Prosody tags for emphasis / pacing
- Cancellation semantics (abandon synth on barge-in)

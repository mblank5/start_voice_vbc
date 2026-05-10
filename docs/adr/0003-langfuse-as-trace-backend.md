# ADR 0003: Langfuse as the LLM trace backend

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## Context

We need observability that covers both system-level (HTTP spans, latencies, errors) and
LLM-level (prompts, completions, tool calls with payloads). Standard OTEL backends (Tempo,
Jaeger) are good at the first but weak at the second.

## Options considered

### Option A — Langfuse (self-hosted) for LLM, OTEL/Tempo for system
- Pros: Langfuse is LLM-native: prompt versioning, session grouping, payload storage,
  human annotation UI. OTEL covers everything else. Both are OSS, self-hostable.
- Cons: Two UIs to glance at. We bridge them via `trace_id`.

### Option B — Phoenix (Arize)
- Pros: Also LLM-native.
- Cons: Less mature self-host story at our scale, different ergonomics for annotation.

### Option C — Build our own
- Pros: Full control.
- Cons: Not our job. We're building a voice assistant, not an observability platform.

## Decision

**Langfuse self-hosted** for LLM-level traces with payloads. **OTEL → Tempo + Grafana**
for system-level spans. Both share the `trace_id` we generate at turn start, so a single
query in either UI links to the other.

The telemetry collector service handles fan-out: all service emit OTLP; the collector
enriches and ships a filtered subset (LLM / tool spans) to Langfuse.

## Consequences

- Our `Span` contract is a superset compatible with both.
- Humans doing badcase review spend most time in Langfuse (the prompts + reasoning views
  are what they need).
- PR Reviews / incident investigations usually start in Grafana (latency, errors) and
  drill into Langfuse by trace id.

## References

- `services/telemetry-collector/README.md`
- `packages/contracts/telemetry_schema/records.py`

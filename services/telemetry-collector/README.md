# telemetry-collector

OTEL collector sidecar. Receives OTLP, splits fan-out:
- System spans → Tempo / Grafana
- LLM / tool / agent spans → Langfuse (with prompt + response payloads)
- Metrics → Prometheus

## Responsibilities

- Terminate OTLP gRPC / HTTP
- Enrich spans with environment tags (`env`, `region`, `build_sha`)
- Redact PII (phone numbers, addresses) per policy
- Downsample high-volume non-error spans in prod

## Interface

- gRPC `:4317` (OTLP)
- HTTP `:4318` (OTLP/JSON)

## SLO

- Collector overhead ≤ 5% of service CPU
- Drop rate ≤ 0.1% at 10k spans/s

## Key env

`OTEL_EXPORTER_OTLP_ENDPOINT`, `LANGFUSE_HOST`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`

## Rust candidacy

Yes. Current impl is the official otel-collector (Go). We may swap in a Rust component for
the PII redaction stage if it becomes a bottleneck.

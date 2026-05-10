"""Trace/span records. Mirrors OpenTelemetry but adds voice-vbc domain fields.

Every turn produces one `TurnTrace` with a tree of spans. Langfuse is the primary backend
for LLM-level inspection; OTEL is the transport for system-level spans.
"""

from packages.contracts.telemetry_schema.records import (
    ReActStep,
    Span,
    SpanKind,
    TurnTrace,
)

__all__ = ["ReActStep", "Span", "SpanKind", "TurnTrace"]

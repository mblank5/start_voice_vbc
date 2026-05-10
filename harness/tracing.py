"""Tracing helpers. Thin wrappers over OpenTelemetry + our own Span/TurnTrace contracts.

The harness creates spans for TURN / SYSTEM_PLAN / SYSTEM_COMPOSE / REACT_CYCLE / AGENT_CALL.
Transport adds spans for TOOL_CALL / LLM_CALL at its boundaries.

For Phase 0 this is a no-op recorder that prints structured events; wire to OTEL + Langfuse
in Phase 1.
"""

from __future__ import annotations

import contextlib
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

import structlog

from packages.contracts.common import SpanId, TraceId, new_id, now_ms
from packages.contracts.telemetry_schema import Span, SpanKind

_log = structlog.get_logger(__name__)


@dataclass(slots=True)
class _SpanHandle:
    span_id: SpanId
    trace_id: TraceId
    parent_span_id: SpanId | None
    kind: SpanKind
    started_at: int
    attributes: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def set_attr(self, key: str, value: Any) -> None:
        self.attributes[key] = value

    def set_error(self, message: str) -> None:
        self.error = message


class Tracer:
    """Minimal tracer used by the harness. Concrete backends (OTEL, Langfuse) subscribe via
    `on_span_end`. Phase 0 just logs; wiring in Phase 1."""

    def __init__(self) -> None:
        self._listeners: list[callable] = []

    def add_listener(self, fn) -> None:  # noqa: ANN001 — callable of (Span) -> None
        self._listeners.append(fn)

    @contextlib.asynccontextmanager
    async def span(
        self,
        kind: SpanKind,
        *,
        trace_id: TraceId,
        parent_span_id: SpanId | None = None,
    ) -> AsyncIterator[_SpanHandle]:
        handle = _SpanHandle(
            span_id=SpanId(new_id("span")),
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            kind=kind,
            started_at=now_ms(),
        )
        try:
            yield handle
        except Exception as e:  # noqa: BLE001 — we re-raise below
            handle.set_error(repr(e))
            raise
        finally:
            ended = now_ms()
            span = Span(
                span_id=handle.span_id,
                parent_span_id=handle.parent_span_id,
                trace_id=handle.trace_id,
                kind=handle.kind,
                started_at=handle.started_at,
                ended_at=ended,
                latency_ms=max(0, ended - handle.started_at),
                attributes=handle.attributes,
                error=handle.error,
            )
            for listener in self._listeners:
                try:
                    listener(span)
                except Exception:  # noqa: BLE001
                    _log.exception("trace_listener_failed", span_kind=kind)


_default = Tracer()


def default_tracer() -> Tracer:
    return _default

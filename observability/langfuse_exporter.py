"""Langfuse trace exporter. 把 Span 数据推到 Langfuse 实例。

初始化：
- 读 LANGFUSE_HOST / LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY 环境变量。
- 任一缺失 → no-op 模式（warn 一次，之后静默 skip）。
- langfuse SDK 不可用（ImportError）→ no-op，不 crash。
- 任何 export 异常 → warn 一次，业务流程不受影响。

设计原则：**永不 crash 调用方**。Langfuse 是观测附加品，挂了不能影响主链路。

用法：
    exporter = LangfuseExporter()
    if exporter.enabled:
        exporter.export_span(span)
        exporter.flush()

也可以挂到 Tracer 上，让每个 span 结束时自动导出（见 setup_langfuse_listener）。
"""

from __future__ import annotations

import os
from typing import Any

import structlog

from packages.contracts.telemetry_schema import Span

_log = structlog.get_logger(__name__)


class LangfuseExporter:
    """Langfuse Python SDK 的薄封装，no-hard-dep。"""

    __slots__ = ("_client", "_enabled", "_warned")

    def __init__(self) -> None:
        self._client: Any = None
        self._enabled = False
        self._warned = False

        host = os.environ.get("LANGFUSE_HOST", "").strip()
        public_key = os.environ.get("LANGFUSE_PUBLIC_KEY", "").strip()
        secret_key = os.environ.get("LANGFUSE_SECRET_KEY", "").strip()

        if not (host and public_key and secret_key):
            _log.info(
                "langfuse_not_configured",
                hint="设置 LANGFUSE_HOST / LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY 启用",
            )
            return

        try:
            from langfuse import Langfuse  # noqa: PLC0415

            self._client = Langfuse(
                host=host,
                public_key=public_key,
                secret_key=secret_key,
            )
            self._enabled = True
            _log.info("langfuse_initialized", host=host)
        except ImportError as e:
            _log.warning("langfuse_sdk_missing", error=repr(e))
        except Exception as e:  # noqa: BLE001
            _log.warning("langfuse_init_failed", error=repr(e))

    @property
    def enabled(self) -> bool:
        return self._enabled

    def export_span(self, span: Span) -> None:
        """把单个 Span 导出为 Langfuse 的 trace+generation。

        失败时 warn 一次后静默 skip，永不 crash 调用方。
        """
        if not self._enabled:
            return

        try:
            trace = self._client.trace(
                id=str(span.trace_id),
                name=span.kind.value,
            )
            trace.generation(
                name=span.kind.value,
                start_time=_ms_to_iso(span.started_at),
                end_time=_ms_to_iso(span.ended_at),
                metadata={
                    "span_id": str(span.span_id),
                    "parent_span_id": str(span.parent_span_id) if span.parent_span_id else None,
                    "latency_ms": span.latency_ms,
                    "error": span.error,
                    **span.attributes,
                },
            )
        except Exception as e:  # noqa: BLE001
            if not self._warned:
                _log.warning("langfuse_export_failed", error=repr(e))
                self._warned = True

    def export_turn_trace(self, spans: list[Span]) -> None:
        """整个 turn 的所有 span 一次性推送 + flush。"""
        if not self._enabled:
            return
        for span in spans:
            self.export_span(span)
        self.flush()

    def flush(self) -> None:
        """flush 已 buffer 的数据到 Langfuse。"""
        if not self._enabled or self._client is None:
            return
        try:
            self._client.flush()
        except Exception as e:  # noqa: BLE001
            if not self._warned:
                _log.warning("langfuse_flush_failed", error=repr(e))
                self._warned = True

    def shutdown(self) -> None:
        """优雅关闭。进程退出前调一次。"""
        if self._enabled and self._client is not None:
            try:
                self._client.shutdown()
            except Exception:  # noqa: BLE001
                pass


def _ms_to_iso(epoch_ms: int) -> str:
    """Convert epoch ms to ISO 8601 string for Langfuse."""
    import datetime

    dt = datetime.datetime.fromtimestamp(epoch_ms / 1000, tz=datetime.UTC)
    return dt.isoformat()


def setup_langfuse_listener(tracer) -> LangfuseExporter | None:
    """把 LangfuseExporter 注册成 Tracer 的 listener。

    没配置 → return None（调用方可以判断是否生效）。
    配好了 → 每个 span 结束时自动 export。
    """
    exporter = LangfuseExporter()
    if not exporter.enabled:
        return None
    tracer.add_listener(exporter.export_span)
    return exporter

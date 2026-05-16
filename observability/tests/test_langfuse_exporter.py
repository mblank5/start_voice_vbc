"""LangfuseExporter 行为测试。

核心保证：
- 没配置 env → no-op，调用所有方法不 crash
- 配了但 SDK / 网络挂掉 → warn 一次，调用方继续工作
- listener 形态能挂上 Tracer
"""

from __future__ import annotations

from unittest import mock

import pytest

from harness.tracing import Tracer
from observability.langfuse_exporter import LangfuseExporter, setup_langfuse_listener
from packages.contracts.common import SpanId, TraceId, new_id, now_ms
from packages.contracts.telemetry_schema import Span, SpanKind


def _make_span() -> Span:
    return Span(
        span_id=SpanId(new_id("sp")),
        parent_span_id=None,
        trace_id=TraceId(new_id("tr")),
        kind=SpanKind.SYSTEM_PLAN,
        started_at=now_ms(),
        ended_at=now_ms(),
        latency_ms=42,
        attributes={"agent": "system"},
    )


def test_no_op_when_env_missing(monkeypatch):
    """无 env 时 enabled=False，所有方法可调用且不 crash。"""
    for k in ("LANGFUSE_HOST", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        monkeypatch.delenv(k, raising=False)

    exporter = LangfuseExporter()
    assert exporter.enabled is False

    span = _make_span()
    exporter.export_span(span)
    exporter.export_turn_trace([span, span])
    exporter.flush()
    exporter.shutdown()


def test_setup_returns_none_when_disabled(monkeypatch):
    """没配 env → setup_langfuse_listener 返回 None。"""
    for k in ("LANGFUSE_HOST", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        monkeypatch.delenv(k, raising=False)

    tracer = Tracer()
    result = setup_langfuse_listener(tracer)
    assert result is None
    assert tracer._listeners == []  # noqa: SLF001 — 测试需要看内部


def test_export_failure_does_not_crash_caller(monkeypatch):
    """模拟 SDK 调用失败 → warn 一次，业务流程不抛。"""
    monkeypatch.setenv("LANGFUSE_HOST", "https://fake.test")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "pk_fake")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "sk_fake")

    fake_client = mock.MagicMock()
    fake_client.trace.side_effect = RuntimeError("network blew up")

    fake_module = mock.MagicMock()
    fake_module.Langfuse.return_value = fake_client

    with mock.patch.dict("sys.modules", {"langfuse": fake_module}):
        exporter = LangfuseExporter()
        assert exporter.enabled is True

        # 第一次调用应该被吞掉，不抛
        exporter.export_span(_make_span())
        # 第二次也不抛（warn 只触发一次）
        exporter.export_span(_make_span())


def test_listener_invoked_on_span_end(monkeypatch):
    """正常路径：每个 span 结束时被调一次。"""
    import anyio

    monkeypatch.setenv("LANGFUSE_HOST", "https://fake.test")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "pk_fake")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "sk_fake")

    fake_client = mock.MagicMock()
    fake_module = mock.MagicMock()
    fake_module.Langfuse.return_value = fake_client

    with mock.patch.dict("sys.modules", {"langfuse": fake_module}):
        tracer = Tracer()
        exporter = setup_langfuse_listener(tracer)
        assert exporter is not None
        assert exporter.enabled is True

        async def run() -> None:
            async with tracer.span(
                SpanKind.SYSTEM_PLAN,
                trace_id=TraceId(new_id("tr")),
            ) as h:
                h.set_attr("k", "v")

        anyio.run(run)

        # trace.generation 至少被调过 1 次
        assert fake_client.trace.called


@pytest.mark.skipif(True, reason="需要本地起 Langfuse 才能跑；保留为模板")
def test_real_langfuse_smoke():  # pragma: no cover
    """真实 Langfuse 烟雾测试：导出一个 span，验证能见到。

    本地跑：先 docker compose up langfuse，然后 export 三个 env，再 pytest -k real_langfuse_smoke。
    """
    exporter = LangfuseExporter()
    assert exporter.enabled
    exporter.export_span(_make_span())
    exporter.flush()
    exporter.shutdown()

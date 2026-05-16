"""Observability：trace 导出 + metric 收集骨架。

子模块：
- langfuse_exporter：把 Span 推到 Langfuse 实例（配好 env 才生效）

未来：
- otlp_exporter：OpenTelemetry collector（系统级 span）
- metric_collector：Prometheus 端点
"""

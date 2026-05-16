# observability/

Trace 导出 + metric 收集骨架。

## langfuse_exporter

把 Span 推送到 [Langfuse](https://langfuse.com) 实例（自托管或 cloud）。

### 怎么启用

设置三个环境变量：

```bash
export LANGFUSE_HOST=http://localhost:3000
export LANGFUSE_PUBLIC_KEY=pk-lf-...
export LANGFUSE_SECRET_KEY=sk-lf-...
```

任一缺失 → 自动 no-op（不 crash 主流程）。

### 本地起 Langfuse（测试用）

```yaml
# docker-compose.langfuse.yml
services:
  langfuse-db:
    image: postgres:16
    environment:
      POSTGRES_USER: langfuse
      POSTGRES_PASSWORD: langfuse
      POSTGRES_DB: langfuse
    volumes: [langfuse_db:/var/lib/postgresql/data]
    ports: ["5433:5432"]
  langfuse:
    image: langfuse/langfuse:2
    depends_on: [langfuse-db]
    environment:
      DATABASE_URL: postgresql://langfuse:langfuse@langfuse-db:5432/langfuse
      NEXTAUTH_SECRET: change-me
      SALT: change-me
      NEXTAUTH_URL: http://localhost:3000
    ports: ["3000:3000"]
volumes:
  langfuse_db:
```

```bash
docker compose -f docker-compose.langfuse.yml up -d
# 访问 http://localhost:3000，注册账号，新建项目，拿到 pk-lf- 和 sk-lf- key
```

### 接入 Tracer

```python
from harness.tracing import default_tracer
from observability.langfuse_exporter import setup_langfuse_listener

tracer = default_tracer()
exporter = setup_langfuse_listener(tracer)
# 没配 env → exporter is None，但 tracer 仍可用，只是不导出
# 配好了 → 每个 span 结束时自动推到 Langfuse
```

### 设计原则

**永不 crash 调用方**。Langfuse 是观测附加品；挂了不能影响主链路。
- SDK 缺失 / 初始化失败 → warn + skip
- export 调用失败 → 第一次 warn，后续静默
- shutdown 异常 → 完全吞掉

### 未来扩展

- `otlp_exporter.py`：OpenTelemetry collector（系统级 span）
- `metric_collector.py`：Prometheus 端点
- `pii_redactor.py`：导出前脱敏（电话、地址等）—— 见 ADR-0003

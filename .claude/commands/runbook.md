---
description: 为服务生成 runbook 骨架
argument-hint: <service-name>
---

通过复制 `docs/runbooks/_template/runbook.md` 并填充可从代码推导的部分来生成 `docs/runbooks/$ARGUMENTS.md`。

步骤：
1. 验证 `services/$ARGUMENTS/` 存在。
2. 复制模板。
3. 从代码自动填充：
   - 入口点（从 `services/$ARGUMENTS/pyproject.toml` 或 `main.py`）
   - 环境变量（grep `os.environ.get` / `os.getenv`）
   - 端口（grep 配置中的 `8000` / `9000` 风格数字）
   - 外部依赖（从 `pyproject.toml` 的 deps）
4. 为以下内容留下 TODO 标记：
   - SLO
   - 告警阈值
   - 恢复流程
   - 值班联系人
5. 展示文件并询问我交互式填写 TODO。

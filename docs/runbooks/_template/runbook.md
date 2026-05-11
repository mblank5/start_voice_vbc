# 运维手册: {{SERVICE}}

> 使用 `/runbook {{SERVICE}}` 自动填充可从代码推导的部分。
> 手动填写 TODO 部分。

## 用途

本服务做什么？一段话说明。

## 负责人

- 值班轮换: TODO
- 主要负责人: TODO
- Slack / IM 频道: TODO

## SLO

| 指标 | 目标 |
|---|---|
| 可用性 | TODO |
| 延迟 p95 | TODO |
| 错误率 | TODO |

## 本地运行方法

```bash
# TODO: 确切命令
uv run python -m services.{{SERVICE}}.main
```

## 部署方法

- CI 流水线: TODO
- 部署命令: TODO
- 回滚命令: TODO

## 依赖

- 上游（本服务调用的）: TODO
- 下游（调用本服务的）: TODO
- 数据存储: TODO

## 关键环境变量

| 变量 | 用途 | 默认值 |
|---|---|---|
| TODO | | |

## 端口

| 端口 | 协议 | 用途 |
|---|---|---|
| TODO | | |

## 可观测性

- 仪表盘: TODO
- 主要指标: TODO
- 发射的 trace span 类型: TODO

## 告警

| 告警 | 阈值 | Runbook 章节 |
|---|---|---|
| TODO | | |

## 常见故障

### 现象: TODO
**可能原因:** TODO
**诊断:** 运行的命令、检查的日志
**缓解:** TODO
**根本修复:** TODO

（每种已知故障模式重复上述结构）

## 恢复流程

### 服务完全宕机
TODO 逐步操作

### 部分降级（高延迟）
TODO 逐步操作

### 数据损坏
TODO 逐步操作

## 事后

- 48 小时内撰写复盘: TODO 模板链接
- 如需修复，将发现关联到 `docs/specs/{{SERVICE}}/tasks.md` 中的任务。

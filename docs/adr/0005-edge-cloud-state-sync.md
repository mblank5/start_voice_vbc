# ADR 0005: 端云状态同步：WebSocket + 版本化事件

- Status: Accepted
- Date: 2026-05-10
- Deciders: core team

## 背景

车辆状态（档位、车速、空调、电量）频繁变化，必须在数十毫秒内同步到云端，以支持状态感知的 agent 行为（vehicle-agent 确认请求、nav-agent 考虑车速）。链路为移动/蜂窝网络 — 有损且延迟波动。

## 备选方案

### 方案 A — WebSocket，端侧持有状态，云端为副本，版本化事件
- 优势：低延迟，支持离线缓冲 + 重连后回放。`version` 提供幂等扇出，避免重复应用。
- 劣势：需要处理重连和漂移检测。

### 方案 B — CRDT（如 Automerge）
- 优势：自动收敛。
- 劣势：对我们的场景来说过于复杂（端侧是车辆状态的唯一写者；云端是用户画像的唯一写者）。有延迟开销。

### 方案 C — 轮询
- 优势：实现简单。
- 劣势：要么太慢要么太贵。无法满足延迟预算。

## 决策

**方案 A。** `StateEvent` 携带 `version`（按实体单调递增）、`source`（edge / cloud / sandbox）、`changes`（点号路径增量）、`emitted_at`，以及可选的 `trace_id` 用于关联。端侧发布车辆增量；云端发布用户画像增量。双方按实体维护最后已见版本用于去重。

会话事件（session start/end、turn start/end）由云端发射。

缺口检测：重连时，端侧发送 `last_ack_version`；云端回放缺失增量或回退到快照。

## 后果

- state-center 服务负责 WebSocket 终结、去重和扇出。
- 所有状态读取可指定 `min_version=N` — 刚发射写入的调用方可立即读到自己的写入。
- Sandbox 事件标记 `source=sandbox`，以便生产仪表盘可过滤。

## 参考

- `packages/contracts/state_schema/events.py`
- `services/state-center/README.md`

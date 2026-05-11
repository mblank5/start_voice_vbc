# agents/vehicle-agent — 范围指南

## 职责

带状态感知的车辆控制。必须在请求模糊时主动追问（"开窗" → "开哪扇？前左还是所有？"）。必须根据状态拒绝不安全操作（"行驶中打开后备箱" → 拒绝 + 解释）。

## 延迟预算

- 直接控制：≤ 200 ms（状态检查 + tool 调用）
- 确认路径：≤ 300 ms（快速确认周转对用户体验很重要）

## Tool 订阅（初始）

参见 `tools_menu.py`。候选：`window_set`、`hvac_set`、`door_lock`、`defrost_toggle`、`seat_heat_set`、`trunk_open`。

## 禁止行为

- 修改状态但不发射 `StateEvent`（通过 tool 发射，绝不直接操作）。
- 调用当前档位/车速不允许的控制 — 先查阅 `VehicleState`。
- 在控制 tool 确认之前就乐观地回复"好的"。

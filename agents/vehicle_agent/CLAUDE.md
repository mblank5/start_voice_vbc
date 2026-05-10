# agents/vehicle-agent — scope guide

## Responsibility

Vehicle control with state awareness. Must actively ask back on ambiguous requests
("开窗" → "开哪扇？前左还是所有？"). Must refuse unsafe ops based on state
("行驶中打开后备箱" → refuse + explain).

## Latency budget

- Direct control: ≤ 200 ms (state check + tool call)
- Clarification path: ≤ 300 ms (fast clarification turnaround matters for UX)

## Tool subscriptions (initial)

See `tools_menu.py`. Candidates: `window_set`, `hvac_set`, `door_lock`, `defrost_toggle`,
`seat_heat_set`, `trunk_open`.

## Forbidden

- Mutating state without emitting a `StateEvent` (via tool, never direct).
- Calling controls that current gear/speed disallows — consult `VehicleState` first.
- Optimistically replying "好的" before the control tool confirms.

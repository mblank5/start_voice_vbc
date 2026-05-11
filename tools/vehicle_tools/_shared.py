"""Shared specs for vehicle tools. Keeps real + mock impls pinned to one definition each."""

from __future__ import annotations

from packages.contracts.common import ToolId
from packages.contracts.tool_protocol import ToolParamSchema, ToolSpec

WINDOW_SET_SPEC: ToolSpec = ToolSpec(
    id=ToolId("vehicle.window_set"),
    name="window_set",
    description=(
        "Set a window position. `window` is one of FL (front-left), FR (front-right), "
        "RL (rear-left), RR (rear-right), or ALL. `position_pct` is 0..100 where 0 is "
        "fully closed and 100 is fully open."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "window": {
                "type": "string",
                "description": "FL|FR|RL|RR|ALL",
            },
            "position_pct": {
                "type": "integer",
                "description": "0..100; 0=closed, 100=open",
                "default": 100,
            },
        },
        required=["window"],
        additional_properties=False,
    ),
    latency_budget_ms=200,
    idempotent=True,
    requires_state=["vehicle.windows_open_pct", "vehicle.location.speed_kmh"],
    owner_team="vehicle",
)


HVAC_SET_SPEC: ToolSpec = ToolSpec(
    id=ToolId("vehicle.hvac_set"),
    name="hvac_set",
    description=(
        "Configure the HVAC system: turn it on/off, enable AC, set a target temperature. "
        "`temperature_c` must be between 16 and 32."
    ),
    params=ToolParamSchema(
        type="object",
        properties={
            "on": {"type": "boolean", "description": "master on/off"},
            "temperature_c": {
                "type": "number",
                "description": "target temperature in Celsius, 16..32",
                "default": 22,
            },
            "ac_on": {"type": "boolean", "description": "compressor on/off", "default": True},
        },
        required=["on"],
        additional_properties=False,
    ),
    latency_budget_ms=200,
    idempotent=True,
    requires_state=["vehicle.hvac"],
    owner_team="vehicle",
)


DOOR_LOCK_SPEC: ToolSpec = ToolSpec(
    id=ToolId("vehicle.door_lock"),
    name="door_lock",
    description="Lock or unlock all doors. `locked=true` locks; `locked=false` unlocks.",
    params=ToolParamSchema(
        type="object",
        properties={
            "locked": {"type": "boolean", "description": "true=lock, false=unlock"},
        },
        required=["locked"],
        additional_properties=False,
    ),
    latency_budget_ms=150,
    idempotent=True,
    requires_state=["vehicle.doors_locked", "vehicle.location.speed_kmh"],
    owner_team="vehicle",
)

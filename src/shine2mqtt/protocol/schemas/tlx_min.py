from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from shine2mqtt.domain.models.inverter import SafetyFunction

# access = "r"
# unit = None
# size = 2 (bytes)
# type is the output type
# a type always has a default decoder
# but can have a custom decoder as well


@dataclass
class DecodingInfo:
    type: type[int] = int
    decoder: Callable[..., Any] | None = None
    kwargs: dict | None = None


@dataclass
class RegisterInfo:
    name: str
    register: int
    decoding: DecodingInfo
    access: str = "r"
    unit: str | None = None
    size: int = 2


HOLDING_REGISTERS = [
    {
        "name": "remote_on_off",
        "register": 0,
        "access": "rw",
        "size": 2,
        "decoding": {
            "type": bool,
        },
    },
    {
        "name": "safety_function",
        "register": 1,
        "access": "rw",
        "size": 2,
        "decoding": {
            "type": SafetyFunction,
        },
    },
    {
        "name": "power_factor_memory",
        "register": 2,
        "size": 2,
        "access": "rw",
        "decoding": {
            "type": bool,
        },
    },
    {
        "name": "active_power_ac_max",
        "register": 3,
        "unit": "%",
        "access": "rw",
        "range": [(0, 100), 255],
        "note": "Value of 255 indicates no limit",
        "size": 2,
        "decoding": {
            "type": int,
        },
    },
    {
        "name": "reactive_power_ac_max",
        "register": 4,
        "unit": "VAr",
        "access": "rw",
        "size": 2,
        "decoding": {
            "type": int,
        },
    },
    {
        "name": "power_factor",
        "register": 5,
        "access": "rw",
        "size": 2,
        "range": [(0, 1.0)],
        "decoding": {
            "type": float,
            "kwargs": {"scale": 0.0001},
        },
    },
    {
        "name": "rated_power_ac",
        "register": 6,
        "unit": "W",
        "size": 4,
        "decoding": {
            "type": float,
            "kwargs": {"scale": 0.1},
        },
    },
    {
        "name": "rated_voltage_dc",
        "register": 8,
        "unit": "V",
        "size": 2,
        "decoding": {
            "type": float,
            "kwargs": {"scale": 0.1},
        },
    },
    {
        "name": "inverter_fw_version",
        "register": 9,
        "size": 5,
        "decoding": {
            "type": str,
        },
    },
    # {
    #     "name": "inverter_control_fw_version",
    #     "register": 12,
    #     "size": 5,
    #     "decoding": {"type": str, "decoder": inverter_control_fw_version_decoder},
    # },
]

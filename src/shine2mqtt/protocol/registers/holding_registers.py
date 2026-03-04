from dataclasses import dataclass
from enum import StrEnum, auto

from shine2mqtt.protocol.registers.decoding import (
    BoolDecoding,
    DateTimeDecoding,
    Decoding,
    FloatDecoding,
    IntDecoding,
    InverterControlFirmwareVersionDecoding,
    SafetyFunctionDecoding,
    StringDecoding,
    StringMapDecoding,
)


@dataclass
class RegisterInfo:
    name: str
    register: int
    decoding: Decoding
    size: int = 2
    byte_offset: int = 0
    access: str = "r"
    unit: str | None = None


SAFETY_FUNCTION_BIT_FIELDS: dict[int, str] = {
    0: "spi",
    1: "auto_test_start",
    2: "low_voltage_fault_ride_through",
    3: "frequency_derating",
    4: "soft_start",
    5: "demand_response_management_system",
    6: "power_voltage_control",
    7: "high_voltage_fault_ride_through",
    8: "rate_of_change_of_frequency_protection",
    9: "frequency_derating_recovery",
}

POWER_FACTOR_MODES_MAP = {
    0: "Unity PF",
    1: "Default PF curve",
    2: "User PF curve",
    4: "Q under-excited",
    5: "Q over-excited",
    6: "Volt-VAR",
    7: "Direct Q control",
}

LCD_LANGUAGE_MAP = {
    0: "Italian",
    1: "English",
    2: "German",
    3: "Spanish",
    4: "French",
    5: "Chinese",
    6: "Polish",
    7: "Portuguese",
    8: "Hungarian",
}


class HoldingRegister(StrEnum):
    REMOTE_ON_OFF = auto()
    SAFETY_FUNCTION = auto()


HOLDING_REGISTERS = [
    RegisterInfo(
        name="remote_on_off",
        register=0,
        access="rw",
        decoding=BoolDecoding(),
    ),
    RegisterInfo(
        name="safety_function",
        register=1,
        access="rw",
        decoding=SafetyFunctionDecoding(),
    ),
    RegisterInfo(
        name="power_factor_memory",
        register=2,
        access="rw",
        decoding=BoolDecoding(),
    ),
    RegisterInfo(
        name="active_power_ac_max",
        register=3,
        unit="%",
        access="rw",
        decoding=IntDecoding(),
    ),
    RegisterInfo(
        name="reactive_power_ac_max",
        register=4,
        unit="VAr",
        access="rw",
        decoding=IntDecoding(),
    ),
    RegisterInfo(
        name="power_factor",
        register=5,
        access="rw",
        decoding=FloatDecoding(scale=0.0001),
    ),
    RegisterInfo(
        name="rated_power_ac",
        register=6,
        size=4,
        unit="W",
        decoding=FloatDecoding(scale=0.1),
    ),
    RegisterInfo(
        name="rated_voltage_dc",
        register=8,
        unit="V",
        decoding=FloatDecoding(scale=0.1),
    ),
    RegisterInfo(
        name="inverter_fw_version",
        register=9,
        size=6,
        decoding=StringDecoding(rstrip="\x00"),
    ),
    RegisterInfo(
        name="inverter_control_fw_version",
        register=12,
        size=6,
        decoding=InverterControlFirmwareVersionDecoding(),
    ),
    RegisterInfo(
        name="lcd_language",
        register=15,
        decoding=StringMapDecoding(mapping=LCD_LANGUAGE_MAP),
    ),
    RegisterInfo(
        name="device_type",
        register=34,
        size=16,
        decoding=StringDecoding(rstrip="\x00"),
    ),
    RegisterInfo(
        name="trackers",
        register=44,
        size=1,
        decoding=IntDecoding(),
    ),
    RegisterInfo(
        name="phases",
        register=44,
        size=1,
        byte_offset=1,
        decoding=IntDecoding(),
    ),
    RegisterInfo(
        name="system_time",
        register=45,
        size=12,
        decoding=DateTimeDecoding(),
    ),
    RegisterInfo(
        name="voltage_ac_low_limit",
        register=52,
        unit="V",
        decoding=FloatDecoding(scale=0.1),
    ),
    RegisterInfo(
        name="voltage_ac_high_limit",
        register=53,
        unit="V",
        decoding=FloatDecoding(scale=0.1),
    ),
    RegisterInfo(
        name="frequency_ac_low_limit",
        register=54,
        unit="Hz",
        decoding=FloatDecoding(scale=0.01),
    ),
    RegisterInfo(
        name="frequency_ac_high_limit",
        register=55,
        unit="Hz",
        decoding=FloatDecoding(scale=0.01),
    ),
    RegisterInfo(
        name="power_factor_control_mode",
        register=89,
        decoding=StringMapDecoding(mapping=POWER_FACTOR_MODES_MAP),
    ),
]

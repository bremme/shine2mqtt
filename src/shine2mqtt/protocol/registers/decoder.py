from abc import ABC, abstractmethod
from datetime import datetime

from shine2mqtt.protocol.messages.announce.announce import SafetyFunction
from shine2mqtt.protocol.registers.decoding import (
    BitFieldDecoding,
    BoolDecoding,
    DateTimeDecoding,
    FloatDecoding,
    IntDecoding,
    InverterControlFirmwareVersionDecoding,
    SafetyFunctionDecoding,
    StringDecoding,
    StringMapDecoding,
)
from shine2mqtt.util.conversions import get_bit


class RegisterDecoder[_, R](ABC):
    @abstractmethod
    def decode(self, data: bytes) -> R:
        pass

    def encode(self, value: R) -> bytes:
        raise NotImplementedError("Encoding not implemented for this decoder")


class MultiFieldDecoder[_, R](RegisterDecoder[_, R], ABC):
    pass


# Generic decoders #####################################################################
class IntDecoder(RegisterDecoder[IntDecoding, int]):
    def decode(self, data: bytes) -> int:
        return int.from_bytes(data, byteorder="big", signed=False)


class BoolDecoder(RegisterDecoder[BoolDecoding, bool]):
    def __init__(self):
        self._int_decoder = IntDecoder()

    def decode(self, data: bytes) -> bool:
        return bool(self._int_decoder.decode(data))


class FloatDecoder(RegisterDecoder[FloatDecoding, float]):
    def __init__(self, scale: float = 1.0, precision: int | None = None):
        self._scale = scale
        self._precision = precision
        self._int_decoder = IntDecoder()

    def decode(self, data: bytes) -> float:
        value = self._int_decoder.decode(data) * self._scale
        return round(value, self._precision) if self._precision is not None else value


class BitFieldDecoder(MultiFieldDecoder[BitFieldDecoding, dict[str, bool]]):
    def __init__(self, fields: dict[int, str]):
        self._fields = fields
        self._int_decoder = IntDecoder()

    def decode(self, data: bytes) -> dict[str, bool]:
        value = self._int_decoder.decode(data)
        return {field: get_bit(value, idx) for idx, field in self._fields.items()}


class StringDecoder(RegisterDecoder[StringDecoding, str]):
    def __init__(self, strip=True, rstrip: str | None = None):
        self._strip = strip
        self._rstrip = rstrip

    def decode(self, data: bytes) -> str:
        string = data.decode("ascii")

        if self._strip:
            string = string.strip()

        if self._rstrip:
            string = string.rstrip(self._rstrip)

        return string


class StringMapDecoder(RegisterDecoder[StringMapDecoding, str]):
    def __init__(self, mapping: dict[int, str]):
        self._mapping = mapping
        self._int_decoder = IntDecoder()

    def decode(self, data: bytes) -> str:
        value = self._int_decoder.decode(data)
        return self._mapping.get(value, "Unknown")


class DateTimeDecoder(RegisterDecoder[DateTimeDecoding, datetime]):
    def __init__(self):
        self._int_decoder = IntDecoder()

    def decode(self, data: bytes) -> datetime:
        # datetime with 12 (bytes) year, month, day, hour, minute, second
        # datetime with 6 (bytes) year + 2000, month, day, hour, minute, second
        size = 2 if len(data) >= 12 else 1
        year_offset = 0 if size == 2 else 2000

        slices = [data[i : i + size] for i in range(0, len(data), size)]

        year = self._int_decoder.decode(slices[0]) + year_offset
        month = self._int_decoder.decode(slices[1])
        day = self._int_decoder.decode(slices[2])
        hour = self._int_decoder.decode(slices[3])
        minute = self._int_decoder.decode(slices[4])
        second = self._int_decoder.decode(slices[5])

        return datetime(year=year, month=month, day=day, hour=hour, minute=minute, second=second)


# Custom decoders ######################################################################
class InverterControlFirmwareVersionDecoder(
    RegisterDecoder[InverterControlFirmwareVersionDecoding, str]
):
    def __init__(self):
        self._string_decoder = StringDecoder()
        self._int_decoder = IntDecoder()

    def decode(self, data: bytes) -> str:
        high = self._string_decoder.decode(data[:2])
        mid = self._string_decoder.decode(data[2:4])
        low = self._int_decoder.decode(data[4:6])
        return f"{high}{mid}.{low}"


class SafetyFunctionDecoder(RegisterDecoder[SafetyFunctionDecoding, SafetyFunction]):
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

    def __init__(self):
        self._bit_field_decoder = BitFieldDecoder(fields=self.SAFETY_FUNCTION_BIT_FIELDS)

    def decode(self, data: bytes) -> SafetyFunction:
        bit_fields = self._bit_field_decoder.decode(data)
        return SafetyFunction(**bit_fields)

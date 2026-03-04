from dataclasses import dataclass


@dataclass
class Decoding: ...


# Generic decodings ####################################################################
@dataclass
class IntDecoding(Decoding): ...


@dataclass
class FloatDecoding(Decoding):
    scale: float


@dataclass
class BoolDecoding(Decoding): ...


@dataclass
class BitFieldDecoding(Decoding):
    fields: dict[int, str]


@dataclass
class StringDecoding(Decoding):
    rstrip: str | None = None


@dataclass
class StringMapDecoding(Decoding):
    mapping: dict[int, str]


@dataclass
class DateTimeDecoding(Decoding): ...


# Custom decodings #####################################################################
@dataclass
class InverterControlFirmwareVersionDecoding(Decoding): ...


@dataclass
class SafetyFunctionDecoding(Decoding): ...

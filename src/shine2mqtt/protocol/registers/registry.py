from shine2mqtt.protocol.registers.decoder import (
    BitFieldDecoder,
    BoolDecoder,
    DateTimeDecoder,
    FloatDecoder,
    IntDecoder,
    InverterControlFirmwareVersionDecoder,
    RegisterDecoder,
    SafetyFunctionDecoder,
    StringDecoder,
    StringMapDecoder,
)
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
from shine2mqtt.protocol.registers.holding_registers import (
    RegisterInfo,
)
from shine2mqtt.util.logger import logger


class RegisterDecoderRegistry:
    def __init__(self, registers: list[RegisterInfo]):
        self._decoders: dict[int, RegisterDecoder] = {}

        for info in registers:
            self._decoders[info.register] = self._create_decoder(info)

    def _create_decoder(self, info: RegisterInfo) -> RegisterDecoder:
        match info.decoding:
            case IntDecoding():
                return IntDecoder()
            case BoolDecoding():
                return BoolDecoder()
            case FloatDecoding(scale=scale):
                return FloatDecoder(scale=scale)
            case BitFieldDecoding(fields=fields):
                return BitFieldDecoder(fields=fields)
            case StringDecoding(rstrip=rstrip):
                return StringDecoder(rstrip=rstrip)
            case StringMapDecoding(mapping=mapping):
                return StringMapDecoder(mapping=mapping)
            case DateTimeDecoding():
                return DateTimeDecoder()
            case InverterControlFirmwareVersionDecoding():
                return InverterControlFirmwareVersionDecoder()
            case SafetyFunctionDecoding():
                return SafetyFunctionDecoder()
            case _:
                raise RuntimeError(
                    f"Unsupported decoding type {info.decoding} for register {info.register}"
                )

    def get(self, register: int) -> RegisterDecoder:
        decoder = self._decoders.get(register, None)

        if decoder is None:
            message = f"No decoder registered for this register {register}"
            logger.error(message)
            raise KeyError(message)

        return decoder

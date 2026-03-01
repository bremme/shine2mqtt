# new test
import struct

from shine2mqtt.protocol.frame.header.header import MBAPHeader
from shine2mqtt.protocol.messages.announce.announce import GrowattAnnounceMessage
from shine2mqtt.protocol.messages.decoder.decoder import MessageDecoder
from shine2mqtt.protocol.messages.preamble.decoder import PreambleDecoder
from shine2mqtt.protocol.schemas.tlx_min import HOLDING_REGISTERS
from shine2mqtt.util.conversions import reg2byte_calculator


def bool_decoder(data: bytes) -> bool:
    return struct.unpack_from(">B", data)[0] == 1


def int_decoder(data: bytes) -> int:
    size = len(data)
    if size == 1:
        return struct.unpack_from(">B", data)[0]
    elif size == 2:
        return struct.unpack_from(">H", data)[0]
    elif size == 4:
        return struct.unpack_from(">I", data)[0]
    else:
        raise ValueError(f"Unsupported size for int decoder: {size}")


def float_decoder(data: bytes, scale: float) -> float:
    int_value = int_decoder(data)
    return int_value * scale


def str_decoder(data: bytes) -> str:
    size = len(data)
    return struct.unpack_from(f">{size}s", data)[0].decode("ascii")


decoders = {
    bool: bool_decoder,
    int: int_decoder,
    float: float_decoder,
    str: str_decoder,
}


class AnnounceRequestDecoder2(MessageDecoder[GrowattAnnounceMessage]):
    def __init__(self, preamble_decoder: PreambleDecoder):
        self._preamble_decoder = preamble_decoder

    def decode(self, header: MBAPHeader, payload: bytes) -> GrowattAnnounceMessage:
        reg2byte = reg2byte_calculator(offset=71)

        for field in HOLDING_REGISTERS:
            decoding_info: dict = field["decoding"]
            decoder_type = decoding_info["type"]
            decoder_func = decoders.get(decoder_type)
            if not decoder_func:
                raise ValueError(f"No decoder found for type {decoder_type}")

            register_start = field["register"]
            register_end = register_start + decoding_info.get("size", 2)

            data = payload[reg2byte(register_start) : reg2byte(register_end)]

            # Example of how to call the decoder function with the appropriate parameters
            value = decoder_func(data, **decoding_info.get("kwargs", {}))

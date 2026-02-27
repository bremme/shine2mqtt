from shine2mqtt.protocol.constants import PROTOCOL_VERSIONS_WITH_CRC
from shine2mqtt.protocol.frame.crc.calculator import CRCCalculator
from shine2mqtt.protocol.frame.crc.constants import CRC16_LENGTH
from shine2mqtt.protocol.frame.crc.decoder import CRCDecoder
from shine2mqtt.protocol.frame.header.header import MBAPHeader


class FrameValidator:
    def __init__(self, crc_calculator: CRCCalculator, crc_decoder: CRCDecoder):
        self.crc_calculator = crc_calculator
        self.crc_decoder = crc_decoder

    def validate(self, frame: bytes, header: MBAPHeader) -> None:
        self._validate_payload_length(frame, header.length)

        if header.protocol_id in PROTOCOL_VERSIONS_WITH_CRC:
            self._validate_crc(frame)

    def _validate_payload_length(self, frame: bytes, expected_payload_length: int) -> None:
        header_length = 8
        payload_length = len(frame) - header_length
        if payload_length != expected_payload_length:
            raise ValueError(
                f"Invalid payload length: expected {expected_payload_length}, got {payload_length}."
            )

    def _validate_crc(self, frame: bytes) -> None:
        offset = len(frame) - CRC16_LENGTH
        crc = self.crc_decoder.decode(frame[offset : offset + CRC16_LENGTH])
        computed_crc = self.crc_calculator.calculate_crc16(frame[:-CRC16_LENGTH])

        if crc != computed_crc:
            raise ValueError(f"Invalid CRC: expected 0x{crc:04x}, got 0x{computed_crc:04x}.")

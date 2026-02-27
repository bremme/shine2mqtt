from shine2mqtt.protocol.codec.byte import ByteDecoder
from shine2mqtt.protocol.constants import PROTOCOL_VERSIONS_WITH_PADDING_IN_PREAMBLE
from shine2mqtt.protocol.messages.preamble.preamble import Preamble


class PreambleDecoder(ByteDecoder):
    def decode(self, payload: bytes, protocol_id: int) -> Preamble:
        if protocol_id in PROTOCOL_VERSIONS_WITH_PADDING_IN_PREAMBLE:
            inverter_serial_offset = 30
            timestamp_offset = 60
        else:
            inverter_serial_offset = 10
            timestamp_offset = 20

        # Message preamble block #####################################################
        datalogger_serial = self.decode_str(payload, 0, 10)
        # 10-30 is \x00 for protocol 06
        inverter_serial = self.decode_str(payload, inverter_serial_offset, 10)
        # 40-60 is \x00 for protocol 06
        timestamp = self.decode_datetime(payload, offset=timestamp_offset, fmt="B")

        return Preamble(
            datalogger_serial=datalogger_serial,
            inverter_serial=inverter_serial,
            timestamp=timestamp,
        )

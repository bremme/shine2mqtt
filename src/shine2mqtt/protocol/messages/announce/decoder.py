from shine2mqtt.protocol.frame.header.header import MBAPHeader
from shine2mqtt.protocol.messages.announce.announce import GrowattAnnounceMessage, SafetyFunction
from shine2mqtt.protocol.messages.decoder.decoder import MessageDecoder
from shine2mqtt.protocol.messages.preamble.decoder import PreambleDecoder
from shine2mqtt.util.conversions import reg2byte_calculator

POWER_FACTOR_MODES = {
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


class AnnounceRequestDecoder(MessageDecoder[GrowattAnnounceMessage]):
    def __init__(self, preamble_decoder: PreambleDecoder):
        self._preamble_decoder = preamble_decoder

    def decode(self, header: MBAPHeader, payload: bytes) -> GrowattAnnounceMessage:
        preamble = self._preamble_decoder.decode(payload, protocol_id=header.protocol_id)
        reg2byte = reg2byte_calculator(offset=71)
        return GrowattAnnounceMessage(
            header=header,
            # Message preamble block #####################################################
            datalogger_serial=preamble.datalogger_serial,
            inverter_serial=preamble.inverter_serial,
            timestamp=preamble.timestamp,
            # Holding registers (read/write) ###########################################
            # See 4.1 Holding Registers in Protocol document v1.20 (page 9)
            # Offset of 71 in the payload, every register is 2 bytes
            remote_on_off=self.decode_bool(payload, reg2byte(0)),
            safety_function=self._decode_safety_function(payload, reg2byte(1)),
            power_factor_memory=self.decode_bool(payload, reg2byte(2)),
            active_power_ac_max=self.decode_u16(payload, reg2byte(3)),
            reactive_power_ac_max=self.decode_u16(payload, reg2byte(4)),
            power_factor=self._decode_u16_scaled(payload, reg2byte(5), 0.0001),
            rated_power_ac=self._decode_u32_scaled(payload, reg2byte(6), 0.1),
            rated_voltage_dc=self._decode_u16_scaled(payload, reg2byte(8), 0.1),
            inverter_fw_version=self._decode_inverter_fw_version(payload, reg2byte(9)),
            inverter_control_fw_version=self._decode_inverter_control_fw_version(
                payload, reg2byte(12)
            ),
            lcd_language=self._decode_lcd_language(payload, reg2byte(15)),
            #
            device_type=self.decode_str(payload, reg2byte(34), 16).rstrip("\x00"),
            trackers=self.decode_u8(payload, reg2byte(44)),
            phases=self.decode_u8(payload, reg2byte(44) + 1),
            #
            system_time=self._decode_datetime(payload, offset=reg2byte(45), fmt="H"),
            voltage_ac_low_limit=self._decode_u16_scaled(payload, reg2byte(52), 0.1),
            voltage_ac_high_limit=self._decode_u16_scaled(payload, reg2byte(53), 0.1),
            frequency_ac_low_limit=self._decode_u16_scaled(payload, reg2byte(54), 0.01),
            frequency_ac_high_limit=self._decode_u16_scaled(payload, reg2byte(55), 0.01),
            #
            power_factor_control_mode=self._decode_power_factor_control_mode(payload, reg2byte(89)),
        )

    def _decode_safety_function(self, payload: bytes, offset: int) -> SafetyFunction:
        value = self.decode_u16(payload, offset)
        return SafetyFunction(
            spi=self.get_bit(value, 0),
            auto_test_start=self.get_bit(value, 1),
            low_voltage_fault_ride_through=self.get_bit(value, 2),
            frequency_derating=self.get_bit(value, 3),
            soft_start=self.get_bit(value, 4),
            demand_response_management_system=self.get_bit(value, 5),
            power_voltage_control=self.get_bit(value, 6),
            high_voltage_fault_ride_through=self.get_bit(value, 7),
            rate_of_change_of_frequency_protection=self.get_bit(value, 8),
            frequency_derating_recovery=self.get_bit(value, 9),
        )

    def _decode_power_factor_control_mode(self, payload: bytes, offset: int) -> str:
        value = self.decode_u16(payload, offset)

        return POWER_FACTOR_MODES.get(value, "Unknown")

    def _decode_inverter_fw_version(self, payload: bytes, offset: int) -> str:
        return self.decode_str(payload, offset, 6).rstrip("\x00")

    def _decode_inverter_control_fw_version(self, payload: bytes, offset: int) -> str:
        high = self.decode_str(payload, offset, 2)
        mid = self.decode_str(payload, offset + 2, 2)
        low = self.decode_u16(payload, offset + 4)
        return f"{high}{mid}.{low}"

    def _decode_lcd_language(self, payload: bytes, offset: int) -> str:
        lang_code = self.decode_u16(payload, offset)

        return LCD_LANGUAGE_MAP.get(lang_code, "Unknown")

import struct
from datetime import datetime

from shine2mqtt.util.logger import logger


class ByteDecoder:
    DEFAULT_DATETIME = datetime(2000, 1, 1, 0, 0, 0)

    @staticmethod
    def decode_bool(frame: bytes, offset: int) -> bool:
        return struct.unpack_from(">B", frame, offset)[0] == 1

    @staticmethod
    def decode_u8(frame: bytes, offset: int) -> int:
        return struct.unpack_from(">B", frame, offset)[0]

    @staticmethod
    def decode_u16(frame: bytes, offset: int) -> int:
        return struct.unpack_from(">H", frame, offset)[0]

    @staticmethod
    def decode_u32(frame: bytes, offset: int) -> int:
        return struct.unpack_from(">I", frame, offset)[0]

    @staticmethod
    def decode_str(frame: bytes, offset: int, length: int) -> str:
        return struct.unpack_from(f">{length}s", frame, offset)[0].decode("ascii").strip()

    @staticmethod
    def get_bit(value: int, bit_position: int) -> bool:
        return bool(value & (1 << bit_position))

    def decode_datetime(self, frame: bytes, offset: int, fmt: str) -> datetime:
        step = 2 if fmt == "H" else 1
        year_offset = 0 if fmt == "H" else 2000

        year = struct.unpack_from(f">{fmt}", frame, offset + 0)[0] + year_offset
        month = struct.unpack_from(f">{fmt}", frame, offset + 1 * step)[0]
        day = struct.unpack_from(f">{fmt}", frame, offset + 2 * step)[0]
        hour = struct.unpack_from(f">{fmt}", frame, offset + 3 * step)[0]
        minute = struct.unpack_from(f">{fmt}", frame, offset + 4 * step)[0]
        second = struct.unpack_from(f">{fmt}", frame, offset + 5 * step)[0]

        try:
            return datetime(
                year=year, month=month, day=day, hour=hour, minute=minute, second=second
            )
        except ValueError:
            logger.warning(
                f"Invalid datetime values: {year}-{month}-{day} {hour}:{minute}:{second}, return default datetime {self.DEFAULT_DATETIME}"
            )
            return self.DEFAULT_DATETIME


class ByteEncoder:
    @staticmethod
    def encode_bool(value: bool) -> bytes:
        return struct.pack(">B", 1 if value else 0)

    @staticmethod
    def encode_u8(value: int) -> bytes:
        return struct.pack(">B", value)

    @staticmethod
    def encode_u16(value: int) -> bytes:
        return struct.pack(">H", value)

    @staticmethod
    def encode_u32(value: int) -> bytes:
        return struct.pack(">I", value)

    @staticmethod
    def encode_str(value: str, length: int) -> bytes:
        return struct.pack(f">{length}s", value.encode("ascii"))

    @staticmethod
    def set_bit(value: int, bit_index: int, bit_value: bool) -> int:
        if bit_value:
            return value | (1 << bit_index)
        else:
            return value & ~(1 << bit_index)

from dataclasses import dataclass

from shine2mqtt.protocol.frame.header.header import MBAPHeader


@dataclass(frozen=True)
class BaseMessage:
    header: MBAPHeader


@dataclass(frozen=True)
class DataloggerMessage(BaseMessage):
    datalogger_serial: str

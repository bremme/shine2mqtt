from dataclasses import dataclass

from shine2mqtt.protocol.messages.message import DataloggerMessage


# Server messages ######################################################################
# responses
# request
@dataclass(frozen=True)
class GrowattWriteSingleRegisterRequestMessage(DataloggerMessage):
    register: int
    value: int


@dataclass(frozen=True)
class GrowattWriteMultipleRegistersRequestMessage(DataloggerMessage):
    register_start: int
    register_end: int
    values: bytes


# Datalogger messages ##################################################################
# responses
@dataclass(frozen=True)
class GrowattWriteSingleRegisterResponseMessage(DataloggerMessage):
    register: int
    ack: bool
    value: int


@dataclass(frozen=True)
class GrowattWriteMultipleRegistersResponseMessage(DataloggerMessage):
    register_start: int
    register_end: int
    ack: bool

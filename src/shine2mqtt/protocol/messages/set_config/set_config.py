from dataclasses import dataclass

from shine2mqtt.protocol.messages.message import DataloggerMessage


# Server messages ######################################################################
# responses
# request
@dataclass(frozen=True)
class GrowattSetConfigRequestMessage(DataloggerMessage):
    register: int
    value: str


# Datalogger messages ##################################################################
# responses
@dataclass(frozen=True)
class GrowattSetConfigResponseMessage(DataloggerMessage):
    register: int
    ack: bool

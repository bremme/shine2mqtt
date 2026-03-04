from dataclasses import dataclass

from shine2mqtt.protocol.messages.message import DataloggerMessage

# Datalogger messages ######################################################################


# responses
@dataclass(frozen=True)
class GrowattGetConfigResponseMessage(DataloggerMessage):
    register: int
    data: bytes
    value: str
    name: str | None = None
    description: str = ""


# Server messages ######################################################################


# request
@dataclass(frozen=True)
class GrowattGetConfigRequestMessage(DataloggerMessage):
    register_start: int
    register_end: int

from dataclasses import dataclass

from shine2mqtt.protocol.messages.message import DataloggerMessage


@dataclass(frozen=True)
class GrowattPingMessage(DataloggerMessage):
    pass

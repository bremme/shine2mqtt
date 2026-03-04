from abc import ABC, abstractmethod

from shine2mqtt.protocol.codec.byte import ByteDecoder
from shine2mqtt.protocol.frame.header.header import MBAPHeader
from shine2mqtt.protocol.messages.message import BaseMessage


class MessageDecoder[T: BaseMessage](ABC, ByteDecoder):
    @abstractmethod
    def decode(self, header: MBAPHeader, payload: bytes) -> T: ...

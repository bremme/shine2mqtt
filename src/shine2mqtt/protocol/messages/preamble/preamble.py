from dataclasses import dataclass
from datetime import datetime


@dataclass
class Preamble:
    datalogger_serial: str
    inverter_serial: str
    timestamp: datetime

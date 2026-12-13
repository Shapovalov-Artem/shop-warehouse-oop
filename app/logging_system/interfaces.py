from __future__ import annotations
from abc import ABC, abstractmethod
from .log_event import LogEvent

class ILogger(ABC):
    @abstractmethod
    def log(self, event: LogEvent): ...

    @abstractmethod
    def set_formatter(self, formatter: ILogFormatter): ...

    @abstractmethod
    def write(self, message: str): ...

class ILogFormatter(ABC):
    @abstractmethod
    def format(self, event: LogEvent): ...
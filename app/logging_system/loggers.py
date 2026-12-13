from .interfaces import ILogger, ILogFormatter
from .log_event import LogEvent
from .formatters import *

class NullLogger(ILogger):
    def __init__(self):
        self._formatter = TextFormatter()

    def log(self, event: LogEvent) -> None:
        pass

    def write(self, message: str) -> None:
        pass

    def set_formatter(self, formatter: ILogFormatter) -> None:
        if not isinstance(formatter, ILogFormatter):
            raise TypeError("formatter должен реализовывать ILogFormatter")
        self._formatter = formatter


class ConsoleLogger(ILogger):
    def __init__(self, formatter: ILogFormatter = None):
        self._formatter = formatter if formatter is not None else TextFormatter()

    def log(self, event: LogEvent):
        self.write(self._formatter.format(event))

    def write(self, message: str) -> None:
        print(message)

    def set_formatter(self, formatter: ILogFormatter):
        if not isinstance(formatter, ILogFormatter):
            raise TypeError("formatter должен реализовывать ILogFormatter")
        self._formatter = formatter

class FileLogger(ILogger):
    def __init__(self, filename: str , formatter: ILogFormatter = None):
        self._formatter = formatter if formatter is not None else TextFormatter()
        self._filename = filename

    def log(self, event: LogEvent):
        self.write(self._formatter.format(event))

    def write(self, message: str) -> None:
        with open(self._filename, "a", encoding="utf-8") as file:
            file.write(message + "\n")

    def set_formatter(self, formatter: ILogFormatter):
        if not isinstance(formatter, ILogFormatter):
            raise TypeError("formatter должен реализовывать ILogFormatter")
        self._formatter = formatter


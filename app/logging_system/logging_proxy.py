from .factories import create_formatter, create_logger
from .formatters import TextFormatter
from .interfaces import ILogger, ILogFormatter
from .log_event import LogEvent
from .loggers import ConsoleLogger
import sys


class LoggingProxy(ILogger):
    def __init__(self, current_logger: ILogger | None = None, formatter: ILogFormatter | None = None):
        self.formatter_ = formatter if formatter is not None else TextFormatter()
        initial_logger = current_logger if current_logger is not None else ConsoleLogger()
        self.current_logger_: ILogger = initial_logger
        self.last_error: Exception | None = None

    def log(self, event: LogEvent) -> None:
        try:
            formatted_message = self.formatter_.format(event)
            self.write(formatted_message)
            self.last_error = None
        except Exception as exc:
            self.last_error = exc
            print(f"Ошибка логирования: {exc}", file=sys.stderr)

    def write(self, message: str) -> None:
        self.current_logger_.write(message)

    def set_logger(self, logger: ILogger) -> None:
        logger.set_formatter(self.formatter_)
        self.current_logger_ = logger

    def set_formatter(self, formatter: ILogFormatter) -> None:
        if not isinstance(formatter, ILogFormatter):
            raise TypeError("Объект должен реализовывать ILogFormatter")

        self.current_logger_.set_formatter(formatter)
        self.formatter_ = formatter

    def set_logger_from_string(self, logger_type: str, filename: str = "logs.txt") -> None:
        self.set_logger(create_logger(logger_type, filename))

    def set_formatter_from_string(self, format_type: str) -> None:
        self.set_formatter(create_formatter(format_type))

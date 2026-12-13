from .interfaces import ILogger, ILogFormatter
from .formatters import TextFormatter, JsonFormatter, CsvFormatter
from .loggers import ConsoleLogger, FileLogger, NullLogger


def create_formatter(formatter_type: str) -> ILogFormatter:
    formatter_type = formatter_type.lower()

    if formatter_type == "text":
        return TextFormatter()

    elif formatter_type == "json":
        return JsonFormatter()

    elif formatter_type == "csv":
        return CsvFormatter()

    else:
        raise ValueError(f"Неизвестный форматтер: {formatter_type}")


def create_logger(logger_type: str, filename: str | None = None) -> ILogger:
    logger_type = logger_type.lower()

    if logger_type == "console":
        return ConsoleLogger()

    elif logger_type == "file":
        if not filename:
            raise ValueError("Для FileLogger необходимо указать имя файла")

        return FileLogger(filename)

    elif logger_type == "null":
        return NullLogger()

    else:
        raise ValueError(f"Неизвестный тип логгера: {logger_type}")

from command import Command
from handler import Handler, Context, build_chain


class LoggerTypeKnownHandler(Handler):
    def _check(self, ctx: Context):
        if ctx.data["logger_type"] not in ("console", "file", "null"):
            raise ValueError("Тип логгера: console, file или null")


class FileNameGivenHandler(Handler):
    def _check(self, ctx: Context):
        if ctx.data["logger_type"] == "file" and not ctx.data["filename"]:
            raise ValueError("Для логгера file нужно указать имя файла")


class FormatKnownHandler(Handler):
    def _check(self, ctx: Context):
        if ctx.data["format_type"] not in ("text", "json", "csv"):
            raise ValueError("Формат: text, json или csv")


class SetLoggerCommand(Command):
    def __init__(self, mediator, proxy, logger_type: str, filename: str | None = None):
        self._mediator = mediator
        self._proxy = proxy
        self._logger_type = logger_type.strip().lower()
        self._filename = (filename or "").strip() or None

    def execute(self):
        ctx = Context(self._mediator, logger_type=self._logger_type, filename=self._filename)
        build_chain(LoggerTypeKnownHandler(), FileNameGivenHandler()).handle(ctx)
        self._proxy.set_logger_from_string(self._logger_type, self._filename)


class SetFormatCommand(Command):
    def __init__(self, mediator, proxy, format_type: str):
        self._mediator = mediator
        self._proxy = proxy
        self._format_type = format_type.strip().lower()

    def execute(self):
        ctx = Context(self._mediator, format_type=self._format_type)
        build_chain(FormatKnownHandler()).handle(ctx)
        self._proxy.set_formatter_from_string(self._format_type)
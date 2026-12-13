from .interfaces import ILogFormatter
from .log_event import LogEvent
import json
import io
import csv

class TextFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        return f"[{event.timestamp.replace("T", " ")}] [{event.level}] [{event.source}] {event.message}"

class JsonFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        data = {
            "timestamp" : event.timestamp,
            "level" : event.level,
            "source" : event.source,
            "message" : event.message,
        }

        json_str = json.dumps(data, ensure_ascii=False, separators=(",",":"))
        return json_str        

class CsvFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        source = event.source.replace(";", " ").replace("\n", " ").replace("\r", " ")
        message = event.message.replace(";", " ").replace("\n", " ").replace("\r", " ")
        output = io.StringIO()
        writer = csv.writer(output, delimiter=";", lineterminator="")
        writer.writerow([event.timestamp.replace("T", " "), event.level, source, message])
        csv_string = output.getvalue()
        return csv_string

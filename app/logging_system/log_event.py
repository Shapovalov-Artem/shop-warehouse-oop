from datetime import datetime
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class LogEvent:
    timestamp: str
    level: str
    source: str
    message: str

    @staticmethod
    def get_current_timestamp() -> str:
        return datetime.now().isoformat(timespec="seconds")

    @classmethod
    def create(cls, level: str, source: str, message: str) -> "LogEvent":
        return cls(
            timestamp=cls.get_current_timestamp(),
            level=str(level).upper(),
            source=str(source).upper(),
            message=str(message),
        )
    

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

    @classmethod
    def from_string(cls, value: str) -> "LogLevel":
        value = value.strip().upper()
        # aliases
        aliases = {"WARN": "WARNING", "ERR": "ERROR", "CRIT": "CRITICAL"}
        value = aliases.get(value, value)
        try:
            return cls(value)
        except ValueError:
            return cls.INFO

@dataclass
class LogEntry:
    timestamp: datetime | None
    level: LogLevel
    message: str
    raw_line: str = ""
    source: str = ""

@dataclass
class AnalysisResult:
    total: int = 0
    by_level: dict[str, int] = field(default_factory=dict)
    top_patterns: list[tuple[str, int]] = field(default_factory=list)
    parsed_errors: int = 0
    unparsed_lines: int = 0
    source: str = ""
    # maybe time buckets

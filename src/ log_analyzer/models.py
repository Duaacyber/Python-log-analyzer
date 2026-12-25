"""Data models used across the analyzer."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

    @classmethod
    def from_string(cls, value: str) -> "LogLevel":
        """Map a raw level string to a LogLevel, tolerating aliases."""
        value = (value or "").strip().upper()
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
    source: str = ""

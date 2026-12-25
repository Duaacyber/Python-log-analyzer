"""Log Analyzer — parse and summarize log files from multiple formats."""

__version__ = "0.1.0"

from .models import LogEntry, LogLevel, AnalysisResult
from .parsers import (
    LogParser,
    PlainTextParser,
    JsonLinesParser,
    SyslogParser,
    detect_parser,
)
from .analyzer import Analyzer, normalize_message
from .exceptions import LogAnalyzerError, LogFileError, ParseError

__all__ = [
    "LogEntry",
    "LogLevel",
    "AnalysisResult",
    "LogParser",
    "PlainTextParser",
    "JsonLinesParser",
    "SyslogParser",
    "detect_parser",
    "Analyzer",
    "normalize_message",
    "LogAnalyzerError",
    "LogFileError",
    "ParseError",
]

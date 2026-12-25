"""Custom exception hierarchy for the log analyzer."""


class LogAnalyzerError(Exception):
    """Base exception for all log analyzer errors."""


class LogFileError(LogAnalyzerError):
    """Raised when a log file cannot be opened or read."""


class ParseError(LogAnalyzerError):
    """Raised when a log line cannot be parsed."""

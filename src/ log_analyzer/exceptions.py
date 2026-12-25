class LogAnalyzerError(Exception):
    """Base exception for log analyzer."""

class LogFileError(LogAnalyzerError):
    """Raised when a log file cannot be read."""

class ParseError(LogAnalyzerError):
    """Raised when a log line cannot be parsed."""

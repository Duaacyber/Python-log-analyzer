import json
import re
from datetime import datetime
from typing import Iterator
from .models import LogEntry, LogLevel
from .exceptions import ParseError

class LogParser:
    """Base parser interface."""
    def parse_line(self, line: str) -> LogEntry | None:
        raise NotImplementedError
    def can_parse(self, line: str) -> bool:
        raise NotImplementedError

import re
from collections import Counter
from typing import Iterable, Iterator
from .models import LogEntry, AnalysisResult, LogLevel

def normalize_message(message: str) -> str:
    # Apply in order
    msg = re.sub(r'\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?\b', '<TIMESTAMP>', message)
    msg = re.sub(r'\b\d{1,3}(?:\.\d{1,3}){3}\b', '<IP>', msg)
    msg = re.sub(r'\b[a-fA-F0-9]{8,}\b', '<HASH>', msg)
    msg = re.sub(r'\b\d+\b', '<NUM>', msg)
    return msg

class Analyzer:
    def __init__(self, entries: Iterable[LogEntry]):
        self.entries = list(entries)  # or iterate multiple times
    ...

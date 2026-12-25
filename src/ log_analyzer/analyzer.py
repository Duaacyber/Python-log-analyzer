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
    def __init__(self, entries: Iterable[LogEntry], source: str = ""):
        self.result = self._analyze(entries, source)
    
    def _analyze(self, entries, source):
        result = AnalysisResult(source=source)
        level_counts = Counter()
        pattern_counts = Counter()
        total = 0
        for entry in entries:
            total += 1
            level_counts[entry.level.value] += 1
            if entry.level in (LogLevel.ERROR, LogLevel.CRITICAL):
                pattern_counts[normalize_message(entry.message)] += 1
        result.total = total
        result.by_level = dict(level_counts)
        result.top_patterns = pattern_counts.most_common(10)
        return result

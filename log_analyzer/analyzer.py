"""Core analysis: severity counts and pattern-normalized error grouping."""

from __future__ import annotations

import re
from collections import Counter
from typing import Iterable

from .models import AnalysisResult, LogEntry, LogLevel

# Order matters: timestamps before numbers, IPs before hash heuristics.
_TS_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?\b")
_IP_RE = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
_HASH_RE = re.compile(r"\b[a-fA-F0-9]{8,}\b")
_NUM_RE = re.compile(r"\b\d+\b")


def normalize_message(message: str) -> str:
    """Replace variable parts of a message with stable placeholders."""
    msg = _TS_RE.sub("<TIMESTAMP>", message)
    msg = _IP_RE.sub("<IP>", msg)
    msg = _HASH_RE.sub("<HASH>", msg)
    msg = _NUM_RE.sub("<NUM>", msg)
    return msg


class Analyzer:
    """Consumes an iterable of LogEntry once and produces an AnalysisResult."""

    def __init__(
        self,
        entries: Iterable[LogEntry],
        source: str = "",
        top_n: int = 10,
    ) -> None:
        self.result = self._run(entries, source, top_n)

    @staticmethod
    def _run(
        entries: Iterable[LogEntry], source: str, top_n: int
    ) -> AnalysisResult:
        by_level: Counter[str] = Counter()
        patterns: Counter[str] = Counter()
        total = 0

        for entry in entries:
            total += 1
            by_level[entry.level.value] += 1
            if entry.level in (LogLevel.ERROR, LogLevel.CRITICAL):
                patterns[normalize_message(entry.message)] += 1

        return AnalysisResult(
            total=total,
            by_level=dict(by_level),
            top_patterns=patterns.most_common(top_n),
            source=source,
        )

"""Parsers for common log formats."""

from __future__ import annotations

import json
import re
from datetime import datetime

from .exceptions import LogFileError
from .models import LogEntry, LogLevel


class LogParser:
    """Base interface for log parsers."""

    def can_parse(self, line: str) -> bool:
        raise NotImplementedError

    def parse_line(self, line: str) -> LogEntry | None:
        raise NotImplementedError


class PlainTextParser(LogParser):
    """Parses lines like: 2024-01-15 14:23:01 ERROR Some message"""

    PATTERN = re.compile(
        r"^(?P<ts>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})\s+"
        r"(?P<level>[A-Za-z]+)\s+"
        r"(?P<msg>.*)$"
    )

    def can_parse(self, line: str) -> bool:
        return bool(self.PATTERN.match(line.strip()))

    def parse_line(self, line: str) -> LogEntry | None:
        m = self.PATTERN.match(line.strip())
        if not m:
            return None
        ts = None
        try:
            ts = datetime.strptime(
                m.group("ts").replace("T", " "), "%Y-%m-%d %H:%M:%S"
            )
        except ValueError:
            ts = None
        return LogEntry(
            timestamp=ts,
            level=LogLevel.from_string(m.group("level")),
            message=m.group("msg").strip(),
            raw_line=line.rstrip("\n"),
        )


class JsonLinesParser(LogParser):
    """Parses one JSON object per line."""

    @staticmethod
    def _parse_ts(value: str) -> datetime | None:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            pass
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        return None

    def can_parse(self, line: str) -> bool:
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            return False
        return isinstance(data, dict)

    def parse_line(self, line: str) -> LogEntry | None:
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            return None
        if not isinstance(data, dict):
            return None

        level_raw = data.get("level") or data.get("severity") or "INFO"
        message = data.get("message") or data.get("msg") or ""
        ts_raw = data.get("timestamp") or data.get("time")
        ts = self._parse_ts(str(ts_raw)) if ts_raw else None

        return LogEntry(
            timestamp=ts,
            level=LogLevel.from_string(str(level_raw)),
            message=str(message),
            raw_line=line.rstrip("\n"),
        )


class SyslogParser(LogParser):
    """Parses RFC 3164-style syslog lines, e.g.:

    <11>Oct 11 22:14:16 mymachine app: Database connection failed
    """

    PATTERN = re.compile(
        r"^<(?P<pri>\d+)>"
        r"(?P<ts>[A-Z][a-z]{2}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+"
        r"(?P<host>\S+)\s+"
        r"(?P<tag>[^:]+):\s*"
        r"(?P<msg>.*)$"
    )

    SEVERITY_MAP = {
        0: LogLevel.CRITICAL,
        1: LogLevel.CRITICAL,
        2: LogLevel.CRITICAL,
        3: LogLevel.ERROR,
        4: LogLevel.WARNING,
        5: LogLevel.INFO,
        6: LogLevel.INFO,
        7: LogLevel.DEBUG,
    }

    def can_parse(self, line: str) -> bool:
        return bool(self.PATTERN.match(line.strip()))

    def parse_line(self, line: str) -> LogEntry | None:
        m = self.PATTERN.match(line.strip())
        if not m:
            return None
        severity = int(m.group("pri")) & 7
        level = self.SEVERITY_MAP.get(severity, LogLevel.INFO)

        ts = None
        try:
            year = datetime.now().year
            ts = datetime.strptime(
                f"{year} {m.group('ts')}", "%Y %b %d %H:%M:%S"
            )
        except ValueError:
            ts = None

        message = f"{m.group('tag').strip()}: {m.group('msg').strip()}"
        return LogEntry(
            timestamp=ts,
            level=level,
            message=message,
            raw_line=line.rstrip("\n"),
            source=m.group("host"),
        )


def detect_parser(path: str) -> LogParser:
    """Inspect the first non-empty lines and pick the best-fitting parser."""
    candidates: list[LogParser] = [
        JsonLinesParser(),
        SyslogParser(),
        PlainTextParser(),
    ]

    sample: list[str] = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                stripped = line.strip()
                if stripped:
                    sample.append(stripped)
                if len(sample) >= 20:
                    break
    except OSError as exc:
        raise LogFileError(f"Cannot read file '{path}': {exc}") from exc

    if not sample:
        return PlainTextParser()

    best = candidates[-1]
    best_hits = -1
    for parser in candidates:
        hits = sum(1 for line in sample if parser.can_parse(line))
        if hits > best_hits:
            best_hits = hits
            best = parser
    return best

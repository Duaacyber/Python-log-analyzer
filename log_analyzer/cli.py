"""Command-line interface and orchestration."""

from __future__ import annotations

import argparse
import sys
from typing import Iterator

from . import __version__
from .analyzer import Analyzer
from .exceptions import LogAnalyzerError, LogFileError
from .models import LogEntry, LogLevel
from .parsers import (
    JsonLinesParser,
    LogParser,
    PlainTextParser,
    SyslogParser,
    detect_parser,
)
from .reporters import ConsoleReporter, CsvReporter, JsonReporter

_PARSERS = {
    "plain": PlainTextParser,
    "json": JsonLinesParser,
    "syslog": SyslogParser,
}

_REPORTERS = {
    "text": ConsoleReporter,
    "json": JsonReporter,
    "csv": CsvReporter,
}


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="log-analyzer",
        description="Parse and summarize log files from multiple formats.",
    )
    p.add_argument("file", help="Path to the log file to analyze")
    p.add_argument(
        "--format",
        dest="output_format",
        choices=["text", "json", "csv"],
        default="text",
        help="Output format (default: text)",
    )
    p.add_argument(
        "--level",
        help="Only include entries at this level (e.g. ERROR, WARNING, INFO)",
    )
    p.add_argument(
        "--top",
        type=int,
        default=10,
        help="Number of top error patterns to show (default: 10)",
    )
    p.add_argument(
        "--output",
        "-o",
        help="Write report to this file instead of stdout",
    )
    p.add_argument(
        "--parser",
        choices=["auto", "plain", "json", "syslog"],
        default="auto",
        help="Force a specific parser (default: auto-detect)",
    )
    p.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return p


def read_entries(path: str, parser: LogParser) -> Iterator[LogEntry]:
    """Yield LogEntry objects line-by-line (low memory footprint)."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                stripped = line.strip()
                if not stripped:
                    continue
                entry = parser.parse_line(stripped)
                if entry is not None:
                    yield entry
    except FileNotFoundError as exc:
        raise LogFileError(f"File not found: {path}") from exc
    except OSError as exc:
        raise LogFileError(f"Cannot read file '{path}': {exc}") from exc


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    try:
        if args.parser == "auto":
            parser: LogParser = detect_parser(args.file)
        else:
            parser = _PARSERS[args.parser]()

        entries: Iterator[LogEntry] = read_entries(args.file, parser)

        if args.level:
            target = LogLevel.from_string(args.level)
            entries = (e for e in entries if e.level == target)

        result = Analyzer(entries, source=args.file, top_n=args.top).result
        output = _REPORTERS[args.output_format]().render(result)

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output + "\n")
        else:
            print(output)

    except LogAnalyzerError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130

    return 0

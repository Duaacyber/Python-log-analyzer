"""Output formatters for AnalysisResult."""

from __future__ import annotations

import csv
import io
import json

from .models import AnalysisResult

_LEVEL_ORDER = ("CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG")


class ConsoleReporter:
    def render(self, result: AnalysisResult) -> str:
        lines: list[str] = []
        lines.append("Log Analyzer Report")
        lines.append("=" * 40)
        lines.append(f"Source: {result.source or '(unknown)'}")
        lines.append(f"Total entries: {result.total}")
        lines.append("")

        if result.by_level:
            lines.append("By level:")
            for level in _LEVEL_ORDER:
                if level in result.by_level:
                    lines.append(
                        f"  {level:<10} {result.by_level[level]:>6}"
                    )
            lines.append("")

        if result.top_patterns:
            lines.append(
                f"Top {len(result.top_patterns)} error patterns:"
            )
            for pattern, count in result.top_patterns:
                lines.append(f"  {count:>4}x  {pattern}")
        else:
            lines.append("No error patterns found.")

        return "\n".join(lines)


class JsonReporter:
    def render(self, result: AnalysisResult) -> str:
        payload = {
            "source": result.source,
            "total": result.total,
            "by_level": result.by_level,
            "top_patterns": [
                {"pattern": pattern, "count": count}
                for pattern, count in result.top_patterns
            ],
        }
        return json.dumps(payload, indent=2)


class CsvReporter:
    def render(self, result: AnalysisResult) -> str:
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["rank", "pattern", "count"])
        for rank, (pattern, count) in enumerate(result.top_patterns, 1):
            writer.writerow([rank, pattern, count])
        return buf.getvalue().rstrip()

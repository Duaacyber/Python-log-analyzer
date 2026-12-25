import unittest
from datetime import datetime

from log_analyzer.analyzer import Analyzer, normalize_message
from log_analyzer.models import LogEntry, LogLevel


def _entry(level, message):
    return LogEntry(timestamp=datetime.now(), level=level, message=message)


class TestNormalizeMessage(unittest.TestCase):
    def test_replaces_ip(self):
        self.assertEqual(
            normalize_message("connection to 10.0.0.5 failed"),
            "connection to <IP> failed",
        )

    def test_replaces_numbers(self):
        self.assertEqual(
            normalize_message("retry 3 of 5"),
            "retry <NUM> of <NUM>",
        )

    def test_groups_similar_errors(self):
        a = normalize_message("connection to 10.0.0.1 failed")
        b = normalize_message("connection to 192.168.1.7 failed")
        self.assertEqual(a, b)


class TestAnalyzer(unittest.TestCase):
    def test_counts_by_level_and_total(self):
        entries = [
            _entry(LogLevel.INFO, "a"),
            _entry(LogLevel.ERROR, "b"),
            _entry(LogLevel.ERROR, "c"),
        ]
        result = Analyzer(entries).result
        self.assertEqual(result.total, 3)
        self.assertEqual(result.by_level["ERROR"], 2)
        self.assertEqual(result.by_level["INFO"], 1)

    def test_top_patterns_grouped(self):
        entries = [
            _entry(LogLevel.ERROR, "connection to 10.0.0.1 failed"),
            _entry(LogLevel.ERROR, "connection to 10.0.0.2 failed"),
            _entry(LogLevel.ERROR, "connection to 10.0.0.3 failed"),
        ]
        result = Analyzer(entries).result
        self.assertEqual(len(result.top_patterns), 1)
        self.assertEqual(result.top_patterns[0][1], 3)


if __name__ == "__main__":
    unittest.main()

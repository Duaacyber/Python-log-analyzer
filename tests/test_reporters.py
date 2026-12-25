import json
import unittest
from datetime import datetime

from log_analyzer.analyzer import Analyzer
from log_analyzer.models import LogEntry, LogLevel
from log_analyzer.reporters import (
    ConsoleReporter,
    CsvReporter,
    JsonReporter,
)


def _sample_result():
    entries = [
        LogEntry(timestamp=datetime.now(), level=LogLevel.INFO, message="start"),
        LogEntry(
            timestamp=datetime.now(),
            level=LogLevel.ERROR,
            message="db connection to 10.0.0.1 failed",
        ),
        LogEntry(
            timestamp=datetime.now(),
            level=LogLevel.ERROR,
            message="db connection to 10.0.0.2 failed",
        ),
    ]
    return Analyzer(entries, source="sample.log").result


class TestReporters(unittest.TestCase):
    def test_console_contains_key_sections(self):
        out = ConsoleReporter().render(_sample_result())
        self.assertIn("Log Analyzer Report", out)
        self.assertIn("Total entries: 3", out)
        self.assertIn("ERROR", out)

    def test_json_is_valid_and_has_expected_keys(self):
        out = JsonReporter().render(_sample_result())
        data = json.loads(out)
        self.assertEqual(data["total"], 3)
        self.assertIn("by_level", data)
        self.assertIn("top_patterns", data)

    def test_csv_has_header_and_rows(self):
        out = CsvReporter().render(_sample_result())
        lines = out.splitlines()
        self.assertEqual(lines[0], "rank,pattern,count")
        self.assertGreaterEqual(len(lines), 2)


if __name__ == "__main__":
    unittest.main()

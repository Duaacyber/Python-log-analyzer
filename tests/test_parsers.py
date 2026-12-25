import unittest
from datetime import datetime

from log_analyzer.models import LogLevel
from log_analyzer.parsers import (
    JsonLinesParser,
    PlainTextParser,
    SyslogParser,
)


class TestPlainTextParser(unittest.TestCase):
    def setUp(self):
        self.parser = PlainTextParser()

    def test_parses_standard_line(self):
        line = "2024-01-15 14:23:01 ERROR Database connection failed"
        entry = self.parser.parse_line(line)
        self.assertIsNotNone(entry)
        self.assertEqual(entry.level, LogLevel.ERROR)
        self.assertEqual(entry.message, "Database connection failed")
        self.assertEqual(entry.timestamp, datetime(2024, 1, 15, 14, 23, 1))

    def test_returns_none_for_unrelated_text(self):
        self.assertIsNone(self.parser.parse_line("not a log line"))

    def test_can_parse_matches(self):
        self.assertTrue(
            self.parser.can_parse("2024-01-15 14:23:01 INFO hi")
        )
        self.assertFalse(self.parser.can_parse("nothing here"))


class TestJsonLinesParser(unittest.TestCase):
    def setUp(self):
        self.parser = JsonLinesParser()

    def test_parses_json_line(self):
        line = (
            '{"timestamp":"2024-01-15T14:23:01Z",'
            '"level":"ERROR","message":"boom"}'
        )
        entry = self.parser.parse_line(line)
        self.assertIsNotNone(entry)
        self.assertEqual(entry.level, LogLevel.ERROR)
        self.assertEqual(entry.message, "boom")
        self.assertIsNotNone(entry.timestamp)

    def test_returns_none_for_non_json(self):
        self.assertIsNone(self.parser.parse_line("plain text"))


class TestSyslogParser(unittest.TestCase):
    def setUp(self):
        self.parser = SyslogParser()

    def test_parses_error_severity(self):
        line = "<11>Oct 11 22:14:16 mymachine app: Database connection failed"
        entry = self.parser.parse_line(line)
        self.assertIsNotNone(entry)
        self.assertEqual(entry.level, LogLevel.ERROR)
        self.assertIn("Database connection failed", entry.message)

    def test_critical_severity(self):
        line = "<10>Oct 11 22:14:18 mymachine app: System going down"
        entry = self.parser.parse_line(line)
        self.assertEqual(entry.level, LogLevel.CRITICAL)


if __name__ == "__main__":
    unittest.main()

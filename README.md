# Python Log Analyzer

A fast, modular CLI tool to parse, analyze, and summarize log files from multiple formats — built entirely with the Python standard library.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

---

## Table of Contents

- [Why this exists](#why-this-exists)
- [Features](#features)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Example Output](#example-output)
- [Supported Log Formats](#supported-log-formats)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Running the Tests](#running-the-tests)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Why this exists

Manually sifting through thousands of log lines to find the root cause of an outage is slow and error-prone.

This tool automates the process:

- **Auto-detects** the log format so you don't have to configure a parser.
- **Aggregates** entries by severity (DEBUG / INFO / WARNING / ERROR / CRITICAL).
- **Groups** similar error messages into patterns using regex normalization — so `connection to 10.0.0.1 failed` and `connection to 10.0.0.2 failed` become a single `connection to <IP> failed` pattern.
- **Streams** files line-by-line, keeping memory flat even on very large logs.
- **Exports** reports in text, JSON, or CSV.

No dependencies. No config files. Just point it at a log file and read the report.

---

## Features

- **Multi-format parsing** — plain text, JSON-lines, and syslog (RFC 3164).
- **Auto-detection** — samples the first 20 lines and picks the best-matching parser.
- **Severity analytics** — counts by level with a clean, readable summary.
- **Pattern normalization** — strips timestamps, IPs, hex hashes, and numbers to reveal the *shape* of repeated errors.
- **Streaming** — processes files as generators; constant memory usage.
- **Flexible output** — text (default), JSON, CSV; stdout or file.
- **Filtering** — restrict analysis to a single severity level.
- **Zero runtime dependencies** — Python 3.10+ standard library only.
- **Well-tested** — unit tests cover parsers, analyzer, and reporters.

---

## Quick Start

### Prerequisites

- Python **3.10 or newer**

### Install

```bash
git clone https://github.com/yourusername/python-log-analyzer.git
cd python-log-analyzer

# Optional: isolate in a virtual environment
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
# .venv\Scripts\activate       # Windows
```

There are no packages to install — the tool uses only the standard library.

### Try it right now

The repo ships with sample logs so you can see it work immediately:

```bash
python -m log_analyzer sample_logs/app_python.log
python -m log_analyzer sample_logs/app_json.log --format json
python -m log_analyzer sample_logs/syslog.log --level ERROR --top 5
```

---

## Usage

```
python -m log_analyzer <file> [options]

positional arguments:
  file                          Path to the log file to analyze

options:
  --format {text,json,csv}      Output format (default: text)
  --level LEVEL                 Only include entries at this severity
  --top N                       Number of top error patterns to show (default: 10)
  --output, -o PATH             Write the report to a file instead of stdout
  --parser {auto,plain,json,syslog}
                                Force a specific parser (default: auto)
  --version                     Show version and exit
  -h, --help                    Show help and exit
```

### Common recipes

```bash
# Basic summary
python -m log_analyzer logs/app.log

# Only errors, top 20 patterns, as JSON
python -m log_analyzer logs/app.log --level ERROR --top 20 --format json

# Export a CSV report for a spreadsheet
python -m log_analyzer logs/access.log --format csv -o reports/access.csv

# Force the plain-text parser even if auto-detection would guess otherwise
python -m log_analyzer logs/mixed.log --parser plain
```

---

## Example Output

Running on the bundled `sample_logs/app_python.log`:

```
Log Analyzer Report
========================================
Source: sample_logs/app_python.log
Total entries: 10

By level:
  CRITICAL        1
  ERROR           5
  WARNING         1
  INFO            3

Top 3 error patterns:
     3x  Database connection failed to <IP>
     2x  Retrying connection (attempt <NUM> of <NUM>)
```

And with `--format json`:

```json
{
  "source": "sample_logs/app_python.log",
  "total": 10,
  "by_level": {
    "INFO": 3,
    "WARNING": 1,
    "ERROR": 5,
    "CRITICAL": 1
  },
  "top_patterns": [
    { "pattern": "Database connection failed to <IP>", "count": 3 },
    { "pattern": "Retrying connection (attempt <NUM> of <NUM>)", "count": 2 }
  ]
}
```

---

## Supported Log Formats

### Plain text

Standard timestamped lines:

```
2024-01-15 14:23:01 ERROR Database connection failed to 10.0.0.5
```

### JSON-lines

One JSON object per line:

```json
{"timestamp":"2024-01-15T14:23:10Z","level":"ERROR","message":"Timeout calling payment-service"}
```

Recognized keys: `level` / `severity`, `message` / `msg`, `timestamp` / `time`.

### Syslog (RFC 3164)

```
<11>Oct 11 22:14:16 mymachine app: Database connection failed
```

The priority value (`<11>`) is mapped to a severity level using the standard syslog table.

> **Missing a format?** Add a subclass of `LogParser` in `log_analyzer/parsers.py` and register it in `detect_parser()` — the rest of the pipeline picks it up automatically.

---

## Architecture

```
                 ┌──────────────────────┐
   log file ───► │  detect_parser()     │  samples first 20 lines
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │  LogParser           │  PlainText / JsonLines / Syslog
                 │  .parse_line()       │  one line at a time
                 └──────────┬───────────┘
                            │  yields LogEntry
                            ▼
                 ┌──────────────────────┐
                 │  read_entries()      │  generator — flat memory
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │  Analyzer            │  counts by level,
                 │                      │  normalizes + groups errors
                 └──────────┬───────────┘
                            │  AnalysisResult
                            ▼
                 ┌──────────────────────┐
                 │  Reporter            │  Console / Json / Csv
                 └──────────┬───────────┘
                            │
                            ▼
                        stdout or file
```

### Design notes

- **Single-pass analysis.** `Analyzer` consumes the entry stream once, so memory does not grow with file size.
- **Pluggable parsers.** Each format is a small `LogParser` subclass with `can_parse()` and `parse_line()`.
- **Pluggable reporters.** Add a new output format by writing a class with a single `render(result) -> str` method.
- **Normalization is centralized.** All regex-based variable stripping lives in `normalize_message()` — easy to extend with UUIDs, URLs, request IDs, etc.
- **Custom exceptions.** A small hierarchy (`LogAnalyzerError` → `LogFileError`, `ParseError`) keeps error handling clean in the CLI.

---

## Project Structure

```
python-log-analyzer/
├── log_analyzer/
│   ├── __init__.py        # Public API
│   ├── __main__.py        # `python -m log_analyzer`
│   ├── analyzer.py        # Severity counts + pattern grouping
│   ├── cli.py             # Argument parsing and orchestration
│   ├── exceptions.py      # Custom exception hierarchy
│   ├── models.py          # LogEntry, LogLevel, AnalysisResult
│   ├── parsers.py         # PlainText / JsonLines / Syslog parsers
│   └── reporters.py       # Console / JSON / CSV output
├── sample_logs/
│   ├── app_python.log
│   ├── app_json.log
│   └── syslog.log
├── tests/
│   ├── test_analyzer.py
│   ├── test_parsers.py
│   └── test_reporters.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

---

## Running the Tests

```bash
python -m unittest discover -s tests -v
```

All tests run with the standard library's `unittest` — no pytest, no extra installs.

You can also run them through pytest if you prefer:

```bash
pip install pytest
pytest
```

---

## Roadmap

- [ ] Time-series bucketing — events per minute to spot spikes
- [ ] Anomaly detection on log volume (Isolation Forest)
- [ ] Additional parsers: Apache access logs, nginx error logs, Docker JSON
- [ ] `--since` / `--until` time-range filtering
- [ ] Optional LLM-powered root-cause hints for top errors
- [ ] Streamlit web dashboard
- [ ] Docker image

Contributions and PRs for any of these are welcome — see [Contributing](#contributing).

---

## Contributing

1. Fork the repo and create a feature branch.
2. Add tests for any new behavior.
3. Make sure `python -m unittest discover -s tests` passes.
4. Open a pull request with a clear description of the change.

Small, focused PRs are much easier to review than large ones.

---

## License

MIT — see [LICENSE](LICENSE) for the full text.

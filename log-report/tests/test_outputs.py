import hashlib
import json
import re
from collections import Counter
from pathlib import Path

INPUT_PATH = Path("/app/access.log")
REPORT_PATH = Path("/app/report.json")
EXP = re.compile(
    r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH|OPTIONS) (?P<path>\S+) HTTP/[0-9.]+"'
)
KEYS = {"total_requests", "unique_ips", "top_path"}


def log_lines() -> list[str]:
    return [line.strip() for line in INPUT_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]


def expected_ip_count() -> int:
    return len({line.split()[0] for line in log_lines()})


def expected_top_path() -> str:
    paths: Counter[str] = Counter()
    for line in log_lines():
        match = EXP.search(line)
        assert match is not None, f"Could not parse request path from log line: {line}"
        paths[match.group("path")] += 1
    return paths.most_common(1)[0][0]


def read_report() -> dict:
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))


def test_is_access_log_available():
    """Verifies success criterion 1: read non-empty lines from /app/access.log without modifying it."""
    assert INPUT_PATH.exists(), "/app/access.log must exist"
    assert log_lines(), "/app/access.log must contain non-empty log lines"


def test_report_path_json_schema_and_types():
    """Verifies success criterion 2: /app/report.json is valid JSON with exactly the required keys and types."""
    assert REPORT_PATH.exists(), "Expected /app/report.json to exist"
    try:
        data = read_report()
    except json.JSONDecodeError as exp:
        raise AssertionError(f"/app/report.json is not valid JSON: {exp}") from exp
    assert isinstance(data, dict), "/app/report.json must contain a JSON object"
    assert set(data) == KEYS, f"keys should be {sorted(KEYS)}"
    assert isinstance(data["total_requests"], int), "total_requests must be an integer"
    assert isinstance(data["unique_ips"], int), "unique_ips must be an integer"
    assert isinstance(data["top_path"], str), "top_path must be a string"


def test_total_requests_value():
    """Verifies success criterion 3: total_requests equals the number of non-empty log lines."""
    assert read_report()["total_requests"] == len(log_lines())


def test_unique_ips_value():
    """Verifies success criterion 4: unique_ips equals the number of distinct first-field client IPs."""
    assert read_report()["unique_ips"] == expected_ip_count()


def test_top_path_value():
    """Verifies success criterion 5: top_path equals the most frequently requested parsed HTTP path."""
    assert read_report()["top_path"] == expected_top_path()

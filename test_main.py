import pytest
import json
from main import parse_logs, ReportGenerator
from datetime import datetime
from pathlib import Path
import tempfile

@pytest.fixture
def temp_log_file():
    with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
        logs = [
            {"@timestamp": "2025-06-22T13:57:32+00:00", "status": 200, "url": "/api/context/", "request_method": "GET", "response_time": 0.024},
            {"@timestamp": "2025-06-22T13:57:32+00:00", "status": 200, "url": "/api/homeworks/", "request_method": "GET", "response_time": 0.06},
            {"@timestamp": "2025-06-23T13:57:32+00:00", "status": 200, "url": "/api/context/", "request_method": "GET", "response_time": 0.02}
        ]
        for log in logs:
            f.write(json.dumps(log) + '\n')
        f.flush()
        yield f.name
    Path(f.name).unlink()

def test_parse_logs(temp_log_file):
    logs = parse_logs([temp_log_file])
    assert len(logs) == 3
    assert logs[0]["url"] == "/api/context/"
    assert logs[1]["response_time"] == 0.06

def test_parse_logs_with_date_filter(temp_log_file):
    logs = parse_logs([temp_log_file], date_filter="2025-06-22")
    assert len(logs) == 2
    assert all(log["@timestamp"].startswith("2025-06-22") for log in logs)

def test_parse_logs_invalid_file():
    logs = parse_logs(["nonexistent.log"])
    assert len(logs) == 0

def test_generate_average_report():
    logs = [
        {"url": "/api/context/", "request_method": "GET", "response_time": 0.024},
        {"url": "/api/context/", "request_method": "GET", "response_time": 0.02},
        {"url": "/api/homeworks/", "request_method": "GET", "response_time": 0.06}
    ]
    generator = ReportGenerator()
    report = generator.generate(logs, "average")
    assert len(report) == 2
    assert report[0][0] == "GET /api/context/"
    assert report[0][1] == 2
    assert abs(report[0][2] - 0.022) < 0.001
    assert report[1][0] == "GET /api/homeworks/"
    assert report[1][1] == 1
    assert report[1][2] == 0.06

def test_generate_invalid_report():
    generator = ReportGenerator()
    with pytest.raises(ValueError, match="Unknown report type: invalid"):
        generator.generate([], "invalid")
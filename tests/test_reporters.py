import csv
import json
from rich.console import Console
from reporters import JsonReporter, ConsoleReporter
from reporters import CsvReporter
from reporters import BaseReporter

def test_json_reporter(tmp_path):
    filename = tmp_path / "report.json"
    data = {
        "name": "Bitcoin",
        "price": 95000
    }
    reporter = JsonReporter(filename)
    reporter.report(data)
    with open(filename, "r", encoding="utf-8") as f:
        result = json.load(f)

    assert result == data

def test_csv_reporter(tmp_path, report_data):
    filename = tmp_path / "report.csv"
    reporter = CsvReporter(filename)
    reporter.report(report_data)

    with open(filename, "r", encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))

    assert len(rows) == 5

    assert rows[0] == [
        "category", "name", "symbol", "price",
        "price_change_24h", "volume", "market_cap"
    ]

    assert rows[1] == [
        "top_gainers", "Bitcoin", "BTC", "95000",
        "5.0", "1000000", "2000000"
    ]

def test_console_reporter(capsys, report_data):
    console = Console(width=120, color_system=None)
    reporter = ConsoleReporter(console)
    reporter.report(report_data)

    result = capsys.readouterr()

    assert "Bitcoin" in result.out
    assert "+5.00%" in result.out
    assert "Топ растущих монет" in result.out
    assert "Топ падающих монет" in result.out
    assert "2,000,000.00" in result.out

def test_reporters_polymorphism(tmp_path, report_data):
    reporters = [
        JsonReporter(tmp_path / "report.json"),
        CsvReporter(tmp_path / "report.csv"),
        ConsoleReporter(Console(width=120, color_system=None))
    ]

    for reporter in reporters:
        assert isinstance(reporter, BaseReporter)
        reporter.report(report_data)






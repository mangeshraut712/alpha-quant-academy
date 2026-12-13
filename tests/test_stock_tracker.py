"""Portfolio returns stay finite, including a holding with no cost basis."""

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

pytest.importorskip("pandas")

MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "projects/beginner/stock_portfolio_tracker/stock_tracker.py"
)


def _load():
    for name in ("matplotlib", "matplotlib.pyplot"):
        try:
            importlib.import_module(name)
        except ImportError:
            sys.modules[name] = ModuleType(name)
    spec = importlib.util.spec_from_file_location("stock_tracker_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_long_position_return_is_gain_over_cost():
    tracker = _load()
    tracker.portfolio = {"AAPL": {"shares": 50, "avg_cost": 150.0}}
    tracker.current_prices = {"AAPL": 185.50}

    row = tracker.calculate_portfolio_value().iloc[0]

    assert row["Cost Basis"] == pytest.approx(7500.0)
    assert row["Current Value"] == pytest.approx(9275.0)
    assert row["Gain/Loss"] == pytest.approx(1775.0)
    assert row["Return %"] == pytest.approx(1775.0 / 7500.0 * 100)


def test_missing_price_uses_average_cost_and_zero_return():
    tracker = _load()
    tracker.portfolio = {"MSFT": {"shares": 30, "avg_cost": 350.0}}
    tracker.current_prices = {}

    row = tracker.calculate_portfolio_value().iloc[0]

    assert row["Current Price"] == pytest.approx(350.0)
    assert row["Gain/Loss"] == pytest.approx(0.0)
    assert row["Return %"] == pytest.approx(0.0)


def test_zero_cost_basis_does_not_report_nan(capsys):
    tracker = _load()
    tracker.portfolio = {"GIFT": {"shares": 10, "avg_cost": 0.0}}
    tracker.current_prices = {"GIFT": 25.0}

    frame = tracker.calculate_portfolio_value()
    row = frame.iloc[0]

    assert row["Cost Basis"] == pytest.approx(0.0)
    assert row["Current Value"] == pytest.approx(250.0)
    assert row["Gain/Loss"] == pytest.approx(250.0)
    assert row["Return %"] == pytest.approx(0.0)

    tracker.portfolio_summary(frame)
    report = capsys.readouterr().out
    assert "Total Return:        N/A" in report
    assert "N/A" in next(line for line in report.splitlines() if "GIFT" in line)
    assert "+0.0%" not in report
    assert "nan" not in report.lower()
    assert "inf" not in report.lower()

"""Portfolio returns stay finite, including a holding with no cost basis."""

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

import numpy as np
import pytest

pd = pytest.importorskip("pandas")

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


def test_empty_portfolio_explains_how_to_start_without_plotting(capsys):
    tracker = _load()
    tracker.portfolio = {}
    tracker.plot_allocation = Mock()
    tracker.plot_value_history = Mock()

    tracker.main()

    output = capsys.readouterr().out
    assert "No holdings" in output
    assert "Add a stock" in output
    tracker.plot_allocation.assert_not_called()
    tracker.plot_value_history.assert_not_called()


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


@pytest.mark.parametrize("missing", [None, float("nan"), pd.NA])
def test_missing_quote_is_included_at_cost_in_portfolio_total(missing, capsys):
    tracker = _load()
    tracker.portfolio = {
        "MISSING": {"shares": 2, "avg_cost": 30.0},
        "QUOTED": {"shares": 1, "avg_cost": 20.0},
    }
    tracker.current_prices = {"MISSING": missing, "QUOTED": 25.0}

    frame = tracker.calculate_portfolio_value()
    tracker.portfolio_summary(frame)

    assert "Current Value:       $85.00" in capsys.readouterr().out
    row = frame.set_index("Ticker").loc["MISSING"]
    assert row["Current Price"] == 30.0
    assert row["Gain/Loss"] == 0.0
    assert row["Return %"] == 0.0


def test_explicit_zero_quote_is_not_missing():
    tracker = _load()
    tracker.portfolio = {"ZERO": {"shares": 2, "avg_cost": 30.0}}
    tracker.current_prices = {"ZERO": 0.0}

    row = tracker.calculate_portfolio_value().iloc[0]

    assert row["Current Value"] == 0.0
    assert row["Gain/Loss"] == -60.0
    assert row["Return %"] == -100.0


def test_zero_value_skips_pie_but_shows_loss(monkeypatch):
    tracker = _load()
    tracker.portfolio = {"ZERO": {"shares": 2, "avg_cost": 30.0}}
    tracker.current_prices = {"ZERO": 0.0}
    allocation, returns = _plot_holdings(tracker, monkeypatch)

    allocation.pie.assert_not_called()
    assert "zero" in allocation.text.call_args.args[2].lower()
    assert returns.annotate.call_args.args[0] == "-100.0%"


def test_negative_holding_skips_pie_even_with_positive_total(monkeypatch):
    tracker = _load()
    tracker.portfolio = {
        "LONG": {"shares": 2, "avg_cost": 10.0},
        "SHORT": {"shares": -1, "avg_cost": 5.0},
    }
    tracker.current_prices = {"LONG": 10.0, "SHORT": 5.0}
    allocation, returns = _plot_holdings(tracker, monkeypatch)

    allocation.pie.assert_not_called()
    assert "negative" in allocation.text.call_args.args[2].lower()
    assert list(returns.bar.call_args.args[0]) == ["LONG", "SHORT"]


def test_chart_distinguishes_zero_basis_from_break_even(monkeypatch):
    tracker = _load()
    tracker.portfolio = {
        "GIFT": {"shares": 2, "avg_cost": 0.0},
        "FLAT": {"shares": 1, "avg_cost": 10.0},
    }
    tracker.current_prices = {"GIFT": 12.0, "FLAT": 10.0}
    allocation, returns = _plot_holdings(tracker, monkeypatch)

    allocation.pie.assert_called_once()
    assert [call.args[0] for call in returns.annotate.call_args_list] == ["N/A", "+0.0%"]


def test_plot_value_history_preserves_numpy_random_stream(monkeypatch):
    tracker = _load()
    pyplot = Mock()
    pyplot.subplots.return_value = (Mock(), Mock())
    monkeypatch.setattr(tracker, "plt", pyplot)

    original_state = np.random.get_state()
    try:
        np.random.seed(123)
        tracker.plot_value_history()
        actual = np.random.random(5)
    finally:
        np.random.set_state(original_state)

    np.testing.assert_array_equal(actual, np.random.RandomState(123).random(5))


def _plot_holdings(tracker, monkeypatch):
    axes = (Mock(), Mock())
    pyplot = Mock()
    pyplot.subplots.return_value = (Mock(), axes)
    monkeypatch.setattr(tracker, "plt", pyplot)
    tracker.plot_allocation(tracker.calculate_portfolio_value())
    return axes

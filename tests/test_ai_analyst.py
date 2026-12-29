"""CLI wiring and number formatting in the AI stock analyst."""

import importlib.util
import runpy
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

MODULE_PATH = (
    Path(__file__).resolve().parents[1] / "projects/advanced/ai_stock_analyst/ai_analyst.py"
)


@pytest.fixture(autouse=True)
def stub_plotting_and_market_data(monkeypatch):
    matplotlib = types.ModuleType("matplotlib")
    pyplot = types.ModuleType("matplotlib.pyplot")
    matplotlib.pyplot = pyplot
    monkeypatch.setitem(sys.modules, "matplotlib", matplotlib)
    monkeypatch.setitem(sys.modules, "matplotlib.pyplot", pyplot)
    monkeypatch.setitem(sys.modules, "yfinance", types.ModuleType("yfinance"))


def _analyst():
    spec = importlib.util.spec_from_file_location("ai_analyst", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.AIStockAnalyst.__new__(module.AIStockAnalyst)


def test_cli_runs_a_feature_that_needs_no_ticker_exactly_once(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["ai_analyst.py", "--feature", "6"])

    runpy.run_path(str(MODULE_PATH), run_name="__main__")

    output = capsys.readouterr().out
    assert output.count("Feature 6 coming in next update!") == 1
    assert "under construction" not in output


def test_large_number_formatting_keeps_zero_and_negatives():
    analyst = _analyst()

    assert analyst._format_large_number(0) == "$0"
    assert analyst._format_large_number(2_500_000_000) == "$2.50B"
    assert analyst._format_large_number(-2_500_000_000) == "-$2.50B"
    assert analyst._format_large_number(-1_200_000) == "-$1.20M"
    assert analyst._format_large_number(None) == "N/A"
    assert analyst._format_large_number(float("nan")) == "N/A"


def test_percent_formatting_keeps_zero():
    analyst = _analyst()

    assert analyst._format_percent(0.0) == "0.00%"
    assert analyst._format_percent(0.1234) == "12.34%"
    assert analyst._format_percent(None) == "N/A"


def _analyst_with_info(info):
    analyst = _analyst()
    analyst.ticker = "TEST"
    analyst.stock = SimpleNamespace(info=info)
    return analyst


@pytest.mark.parametrize(
    "value, expected", [(pd.NA, None), (None, None), (0, "0.00%"), (0.02, "2.00%")]
)
def test_fundamental_analysis_dividend_yield(value, expected, capsys):
    _analyst_with_info({"dividendYield": value}).fundamental_analysis()

    output = capsys.readouterr().out
    assert "COMPETITIVE POSITION" in output
    if expected is None:
        assert "DIVIDEND INFORMATION" not in output
    else:
        assert f"Dividend Yield: {expected}" in output


def test_fundamental_analysis_tolerates_none_yahoo_fields(capsys):
    """Yahoo often returns None for uncovered names; Feature 1 must finish."""
    analyst = _analyst_with_info(
        {
            "longName": "Test Co",
            "longBusinessSummary": None,
            "recommendationKey": None,
            "beta": None,
            "trailingPE": None,
        }
    )

    analyst.fundamental_analysis()
    output = capsys.readouterr().out

    assert "Business Summary:" in output
    assert "N/A" in output
    assert "Recommendation" in output
    assert "COMPETITIVE POSITION" in output
    assert "ANALYST SUMMARY" in output
    # A None beta must not be invented as the default 1.00 / Moderate.
    assert "1.00 → Moderate" not in output
    assert "Beta (Market Sensitivity): N/A" in output


def test_fundamental_analysis_does_not_invent_a_missing_beta(capsys):
    """An omitted beta key is missing data, not a fabricated 1.00."""
    analyst = _analyst_with_info(
        {
            "longName": "Uncovered Co",
            "longBusinessSummary": "No analyst coverage.",
            "recommendationKey": "none",
        }
    )

    analyst.fundamental_analysis()
    output = capsys.readouterr().out

    assert "Beta (Market Sensitivity): N/A" in output
    assert "1.00 → Moderate" not in output


def test_fundamental_analysis_still_prints_present_fields(capsys):
    analyst = _analyst_with_info(
        {
            "longName": "Covered Co",
            "longBusinessSummary": "Makes widgets for industrial customers.",
            "recommendationKey": "buy",
            "beta": 1.8,
            "trailingPE": 18.0,
        }
    )

    analyst.fundamental_analysis()
    output = capsys.readouterr().out

    assert "Makes widgets for industrial customers." in output
    assert "BUY" in output
    assert "1.80 → High Volatility" in output
    assert "Fairly Valued" in output

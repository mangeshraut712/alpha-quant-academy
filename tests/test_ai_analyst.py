"""CLI wiring and number formatting in the AI stock analyst."""

import importlib.util
import runpy
import sys
import types
from pathlib import Path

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

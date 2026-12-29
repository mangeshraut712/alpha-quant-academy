"""Regression tests for the ai_analyst.py command line."""

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

MODULE_PATH = Path(__file__).resolve().parents[1] / "projects/advanced/ai_stock_analyst/ai_analyst.py"


def _run_as_script(monkeypatch, argv):
    for name in ("matplotlib", "matplotlib.pyplot", "pandas", "yfinance"):
        monkeypatch.setitem(sys.modules, name, ModuleType(name))  # not needed by the CLI wiring

    calls = []

    def ticker(symbol):
        calls.append(("ticker", symbol))
        return object()

    sys.modules["yfinance"].Ticker = ticker

    class RiskManager:
        def analyze_risk_profile(self, age, risk_tolerance, investment_horizon, goals):
            calls.append(("risk", age, risk_tolerance, investment_horizon, goals))

    class StockScreener:
        def screen_stock(self, symbol, stock):
            calls.append(("screen", symbol))

    class DailyMarketBrain:
        def generate_daily_routine(self):
            calls.append("daily_brain")

    advanced = ModuleType("advanced_features")
    advanced.RiskManager = RiskManager
    advanced.StockScreener = StockScreener
    advanced.DailyMarketBrain = DailyMarketBrain
    monkeypatch.setitem(sys.modules, "advanced_features", advanced)
    monkeypatch.setattr(sys, "argv", ["ai_analyst.py", *argv])

    # Loading under the name "__main__" runs the `if __name__ == "__main__"` guard,
    # the same as `python ai_analyst.py ...`.
    spec = importlib.util.spec_from_file_location("__main__", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return calls


def test_script_runs_daily_market_brain(monkeypatch, capsys):
    # The first `main()` (features 1-3, --stock required) was bound to the script guard
    # above the feature 4-7 integration, so feature 7 could never run from the CLI.
    calls = _run_as_script(monkeypatch, ["--feature", "7"])
    assert calls == ["daily_brain"]
    assert "under construction" not in capsys.readouterr().out


def test_daily_brain_ignores_stock(monkeypatch):
    calls = _run_as_script(monkeypatch, ["--feature", "7", "--stock", "AAPL"])
    assert calls == ["daily_brain"]


def test_screener_creates_one_ticker(monkeypatch):
    calls = _run_as_script(monkeypatch, ["--feature", "5", "--stock", "AAPL"])
    assert calls == [("ticker", "AAPL"), ("screen", "AAPL")]


@pytest.mark.parametrize("feature", ["1", "2", "3", "5"])
def test_script_requires_stock(monkeypatch, capsys, feature):
    with pytest.raises(SystemExit) as exc:
        _run_as_script(monkeypatch, ["--feature", feature])

    assert exc.value.code == 2
    assert "--stock required for this feature" in capsys.readouterr().err


@pytest.mark.parametrize(("answer", "age"), [("42", 42), ("", 35)])
def test_risk_manager_retries_invalid_age(monkeypatch, capsys, answer, age):
    answers = iter(["oops", answer, "1", "3", "House"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    calls = _run_as_script(monkeypatch, ["--feature", "4"])

    assert "Enter your age as an integer" in capsys.readouterr().out
    assert calls == [("risk", age, "conservative", "long", "House")]

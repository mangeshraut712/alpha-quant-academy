"""Win/loss counts in PerformanceAnalytics."""

import importlib.util
import sys
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parents[1] / "projects/advanced/ai_stock_analyst/enhanced_engine.py"


@pytest.fixture
def analytics():
    spec = importlib.util.spec_from_file_location("enhanced_engine_counts", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.PerformanceAnalytics()


def test_breakeven_trades_are_neither_wins_nor_losses(analytics):
    analytics.record_trade(100, 110, "LONG", 1_000, 2)  # win
    analytics.record_trade(100, 100, "LONG", 1_000, 2)  # breakeven
    analytics.record_trade(100, 105, "SHORT", 1_000, 2)  # loss

    metrics = analytics.calculate_metrics()

    assert metrics.total_trades == 3
    assert metrics.winning_trades == 1
    assert metrics.losing_trades == 1
    assert metrics.win_rate == pytest.approx(1 / 3)


def test_short_pnl_sign(analytics):
    analytics.record_trade(100, 90, "SHORT", 1_000, 1)
    metrics = analytics.calculate_metrics()
    assert metrics.total_pnl == pytest.approx(100)
    assert metrics.winning_trades == 1 and metrics.losing_trades == 0


@pytest.mark.parametrize(
    "exit_prices, biggest_win, biggest_loss",
    [
        ([], 0, 0),
        ([100], 0, 0),
        ([105, 110], 100, 0),
        ([95, 90], 0, -100),
        ([105, 110, 100, 95, 90], 100, -100),
    ],
)
def test_extremes_only_include_trades_of_the_matching_sign(
    analytics, exit_prices, biggest_win, biggest_loss
):
    for price in exit_prices:
        analytics.record_trade(100, price, "LONG", 1_000, 1)

    metrics = analytics.calculate_metrics()

    assert metrics.biggest_win == pytest.approx(biggest_win)
    assert metrics.biggest_loss == pytest.approx(biggest_loss)

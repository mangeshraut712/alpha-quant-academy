"""Regression tests for the enhanced trading engine's analytics and sizing."""

import importlib.util
from pathlib import Path

import pytest

MODULE_PATH = (
    Path(__file__).resolve().parents[1] / "projects/advanced/ai_stock_analyst/enhanced_engine.py"
)


@pytest.fixture(scope="module")
def engine():
    spec = importlib.util.spec_from_file_location("enhanced_engine", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    # dataclasses resolve string annotations through sys.modules
    import sys

    sys.modules["enhanced_engine"] = module
    spec.loader.exec_module(module)
    return module


def test_max_drawdown_counts_a_loss_on_the_first_trade(engine):
    analytics = engine.PerformanceAnalytics()
    analytics.record_trade(100.0, 80.0, "LONG", 1000.0, 1.0)  # -20% return

    assert analytics.calculate_metrics().max_drawdown == pytest.approx(0.20)


def test_max_drawdown_measures_from_the_starting_baseline(engine):
    analytics = engine.PerformanceAnalytics()
    analytics.record_trade(100.0, 90.0, "LONG", 1000.0, 1.0)  # -10%
    analytics.record_trade(100.0, 90.0, "LONG", 1000.0, 1.0)  # -10%

    assert analytics.calculate_metrics().max_drawdown == pytest.approx(0.20)


def test_close_trade_records_the_position_it_was_opened_with(engine):
    analyst = engine.EnhancedAIAnalyst(initial_capital=100000)
    analyst.active_trades.append(
        engine.TradeProposal(
            id="t1",
            ticker="AAPL",
            direction="LONG",
            entry_price=100.0,
            take_profit=120.0,
            stop_loss=90.0,
            size_pct=0.25,
            risk_reward=2.0,
            confidence=0.8,
            signals=[],
        )
    )

    assert analyst.close_trade("t1", 120.0)

    # 25% of 100000 is 25000, up 20%: 5000 (not 5250 from the post-trade capital)
    assert analyst.analytics.calculate_metrics().total_pnl == pytest.approx(5000.0)
    assert analyst.risk_manager.current_capital == pytest.approx(105000.0)


def test_position_size_is_zero_without_a_stop_distance(engine):
    assert engine.RiskModel().calculate_position_size(100000.0, 0.02, 0.0) == 0.0


def test_no_proposal_when_the_stop_distance_is_zero(engine):
    multi = engine.MultiModelEngine()
    multi.analyze = lambda data: {
        "actionable": True,
        "consensus": {"direction": "LONG", "confidence": 0.9},
        "signals": {},
    }

    assert multi.generate_proposal("AAPL", {"price": 100.0, "atr": 0.0}) is None

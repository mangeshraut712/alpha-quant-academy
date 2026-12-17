"""IntelligentRiskManager guards, sizing and status."""

import importlib.util
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parents[1] / "projects/advanced/ai_stock_analyst/enhanced_engine.py"


@pytest.fixture(scope="module")
def engine():
    spec = importlib.util.spec_from_file_location("enhanced_engine_risk", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def risk(engine):
    return engine.IntelligentRiskManager(initial_capital=100_000)


def _past_cooldown(risk):
    risk.last_trade_time = datetime.now() - timedelta(seconds=risk.cooldown_seconds + 1)


def test_fresh_account_may_trade(risk):
    assert risk.check_trading_allowed() == (True, "Trading allowed")
    status = risk.get_risk_status()
    assert status["risk_level"] == "LOW"
    assert status["drawdown"] == 0


def test_cooldown_blocks_an_immediate_second_trade(risk):
    risk.record_trade(100)
    allowed, reason = risk.check_trading_allowed()
    assert not allowed and reason.startswith("Cooldown Active")
    _past_cooldown(risk)
    assert risk.check_trading_allowed()[0]


def test_daily_loss_limit_blocks_at_three_percent(risk):
    risk.record_trade(-2_900)
    _past_cooldown(risk)
    assert risk.check_trading_allowed()[0]
    risk.record_trade(-100)
    _past_cooldown(risk)
    allowed, reason = risk.check_trading_allowed()
    assert not allowed and reason.startswith("Daily Loss Limit")


def test_drawdown_shield_measures_from_the_peak(risk):
    risk.record_trade(20_000)  # peak 120k
    risk.reset_daily_stats()
    risk.record_trade(-11_000)  # 109k is 9.2% below the peak
    risk.reset_daily_stats()
    _past_cooldown(risk)
    assert risk.check_trading_allowed()[0]
    risk.record_trade(-1_000)  # 108k is exactly 10% below the peak
    risk.reset_daily_stats()
    _past_cooldown(risk)
    allowed, reason = risk.check_trading_allowed()
    assert not allowed and reason.startswith("Drawdown Shield")
    assert risk.peak_capital == 120_000
    assert risk.get_risk_status()["risk_level"] == "HIGH"


def test_max_trades_per_day_and_reset(risk):
    for _ in range(risk.max_trades_per_day):
        risk.record_trade(1)
    _past_cooldown(risk)
    allowed, reason = risk.check_trading_allowed()
    assert not allowed and reason.startswith("Max Trades Reached")
    risk.reset_daily_stats()
    assert risk.check_trading_allowed()[0]


def test_position_size_shrinks_with_volatility_up_to_half(risk):
    assert risk.adjust_position_size(1_000, 0.05) == 1_000
    assert risk.adjust_position_size(1_000, 0.06) == pytest.approx(800)
    assert risk.adjust_position_size(1_000, 0.50) == pytest.approx(500)


def test_position_size_shrinks_after_daily_losses(risk):
    risk.daily_pnl = -1_500  # half of the 3% daily limit
    assert risk.adjust_position_size(1_000, 0.01) == pytest.approx(1_000 * (1 - 0.15))
    risk.daily_pnl = -50_000
    assert risk.adjust_position_size(1_000, 0.01) == pytest.approx(500)


def test_trade_history_tracks_running_capital(risk):
    risk.record_trade(500)
    risk.record_trade(-200)
    assert [t["capital"] for t in risk.trade_history] == [100_500, 100_300]
    assert risk.current_capital == 100_300
    assert risk.peak_capital == 100_500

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


def _assert_same_signal(actual, expected):
    assert actual.direction == expected.direction
    assert actual.confidence == expected.confidence
    assert actual.reasoning == expected.reasoning


def test_none_rsi_scores_like_the_default(engine):
    model = engine.TechnicalModel()
    _assert_same_signal(model.analyze({"rsi": None}), model.analyze({"rsi": 50}))


def test_none_pe_ratio_scores_like_the_default(engine):
    model = engine.FundamentalModel()
    _assert_same_signal(model.analyze({"pe_ratio": None}), model.analyze({"pe_ratio": 20}))


def test_none_roe_scores_like_the_default(engine):
    model = engine.FundamentalModel()
    _assert_same_signal(model.analyze({"roe": None}), model.analyze({"roe": 0.15}))


def test_zero_pe_stays_unscored(engine):
    signal = engine.FundamentalModel().analyze(
        {"pe_ratio": 0, "roe": 0.05, "debt_equity": 1.0, "revenue_growth": 0.02}
    )
    assert "Zero P/E (unscored)" in signal.reasoning
    assert "Undervalued" not in signal.reasoning
    assert "Negative earnings" not in signal.reasoning
    assert signal.direction == "NEUTRAL"


def test_negative_pe_is_penalized(engine):
    signal = engine.FundamentalModel().analyze(
        {"pe_ratio": -8, "roe": 0.05, "debt_equity": 1.0, "revenue_growth": 0.02}
    )
    assert "Negative earnings" in signal.reasoning
    assert "Undervalued" not in signal.reasoning
    assert signal.direction == "NEUTRAL"


ACTIONABLE = {
    "rsi": 25,
    "macd": 1.0,
    "pe_ratio": 12,
    "roe": 0.25,
    "debt_equity": 0.2,
    "revenue_growth": 0.2,
    "news_sentiment": 0.5,
    "social_sentiment": 0.5,
    "analyst_rating": "buy",
    "insider_activity": "buying",
}


def test_none_price_proposal_uses_the_default_price(engine):
    proposal = engine.MultiModelEngine().generate_proposal(
        "AAPL", {**ACTIONABLE, "price": None}
    )
    default_proposal = engine.MultiModelEngine().generate_proposal(
        "AAPL", {**ACTIONABLE, "price": 100}
    )

    assert proposal is not None
    assert default_proposal is not None
    assert proposal.entry_price == default_proposal.entry_price == 100
    assert proposal.stop_loss == default_proposal.stop_loss
    assert proposal.take_profit == default_proposal.take_profit
    assert proposal.size_pct == default_proposal.size_pct


def test_nan_price_proposal_uses_the_default_price(engine):
    proposal = engine.MultiModelEngine().generate_proposal(
        "AAPL", {**ACTIONABLE, "price": float("nan")}
    )
    default_proposal = engine.MultiModelEngine().generate_proposal(
        "AAPL", {**ACTIONABLE, "price": 100}
    )

    assert proposal is not None
    assert default_proposal is not None
    assert proposal.entry_price == default_proposal.entry_price == 100
    assert proposal.stop_loss == default_proposal.stop_loss
    assert proposal.take_profit == default_proposal.take_profit


@pytest.mark.parametrize("order", ["AB", "BA"])
def test_overlapping_trades_keep_execution_size(engine, order):
    analyst = engine.EnhancedAIAnalyst(initial_capital=100_000)
    proposals = {}
    for symbol in "AB":
        proposal = analyst.generate_trade_proposal(symbol, dict(ACTIONABLE, price=100))
        proposal.direction = "LONG" if symbol == "A" else "SHORT"
        proposal.size_pct = 0.25
        assert analyst.approve_proposal(proposal.id)
        proposals[symbol] = proposal

    for symbol in order:
        assert analyst.close_trade(proposals[symbol].id, {"A": 120, "B": 110}[symbol])
        trade = analyst.analytics.trades[-1]
        assert trade["size"] == pytest.approx(25_000)
        assert trade["pnl"] == pytest.approx({"A": 5_000, "B": -2_500}[symbol])

    assert analyst.risk_manager.current_capital == pytest.approx(102_500)


@pytest.mark.parametrize("delay", [0, 6])
def test_duration_starts_at_execution(engine, delay):
    from datetime import timedelta
    from unittest.mock import patch

    analyst = engine.EnhancedAIAnalyst()
    proposal = analyst.generate_trade_proposal("TEST", dict(ACTIONABLE, price=100))
    created = proposal.created_at
    with patch.object(engine, "datetime") as clock:
        clock.now.return_value = created + timedelta(hours=delay)
        assert analyst.approve_proposal(proposal.id)
        clock.now.return_value += timedelta(hours=1)
        assert analyst.close_trade(proposal.id, 110)

    assert proposal.created_at == created
    assert analyst.analytics.calculate_metrics().avg_trade_duration == pytest.approx(1)


def test_execution_uses_capital_at_approval(engine):
    analyst = engine.EnhancedAIAnalyst(initial_capital=100_000)
    proposal = analyst.generate_trade_proposal("TEST", dict(ACTIONABLE, price=100))
    proposal.size_pct = 0.25
    analyst.risk_manager.cooldown_seconds = 0
    analyst.risk_manager.record_trade(4_000)
    assert analyst.approve_proposal(proposal.id)
    analyst.risk_manager.record_trade(2_000)
    assert analyst.close_trade(proposal.id, 100)
    assert analyst.analytics.trades[-1]["size"] == pytest.approx(26_000)


def test_pending_proposal_waits_for_cooldown_before_execution(engine):
    from datetime import timedelta
    from unittest.mock import patch

    analyst = engine.EnhancedAIAnalyst()
    first, waiting = [
        analyst.generate_trade_proposal(symbol, dict(ACTIONABLE, price=100))
        for symbol in "AB"
    ]
    assert analyst.approve_proposal(first.id)
    assert analyst.close_trade(first.id, 100)
    risk = analyst.risk_manager
    expires = risk.last_trade_time + timedelta(seconds=risk.cooldown_seconds)
    with patch.object(engine, "datetime") as clock:
        clock.now.return_value = expires - timedelta(seconds=1)
        assert not analyst.approve_proposal(waiting.id)
        assert waiting.status == "pending"
        assert waiting.executed_at is None
        assert waiting.executed_size is None
        assert analyst.pending_proposals == [waiting]
        assert analyst.active_trades == []

        clock.now.return_value = expires
        assert analyst.approve_proposal(waiting.id)
        assert waiting.executed_at == expires
        assert analyst.pending_proposals == []
        assert analyst.active_trades == [waiting]


def test_approval_rechecks_daily_limit_even_without_cooldown(engine):
    analyst = engine.EnhancedAIAnalyst()
    proposal = analyst.generate_trade_proposal("TEST", dict(ACTIONABLE, price=100))
    risk = analyst.risk_manager
    risk.trade_count_today = risk.max_trades_per_day
    assert not analyst.approve_proposal(proposal.id)
    assert proposal.status == "pending"
    assert analyst.pending_proposals == [proposal]
    assert analyst.active_trades == []


@pytest.mark.parametrize("field", ["atr", "volatility"])
@pytest.mark.parametrize("missing", [None, float("nan"), float("inf"), -float("inf")])
def test_optional_risk_inputs_match_omission_in_pending_queue(engine, field, missing):
    inputs = dict(ACTIONABLE, price=100)
    baseline = engine.EnhancedAIAnalyst().generate_trade_proposal("TEST", inputs)
    analyst = engine.EnhancedAIAnalyst()
    result = analyst.generate_trade_proposal("TEST", {**inputs, field: missing})
    assert result is not None
    assert analyst.pending_proposals == [result]
    assert result.stop_loss == baseline.stop_loss
    assert result.take_profit == baseline.take_profit
    assert result.size_pct == baseline.size_pct

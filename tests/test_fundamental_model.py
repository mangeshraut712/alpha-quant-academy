"""FundamentalModel scoring, including loss-making and negative-equity companies."""

import importlib.util
import sys
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parents[1] / "projects/advanced/ai_stock_analyst/enhanced_engine.py"


@pytest.fixture(scope="module")
def model():
    spec = importlib.util.spec_from_file_location("enhanced_engine_fundamental", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.FundamentalModel()


NEUTRAL = {"pe_ratio": 20, "roe": 0.05, "debt_equity": 1.0, "revenue_growth": 0.02}


def test_a_healthy_cheap_grower_is_long(model):
    signal = model.analyze({"pe_ratio": 12, "roe": 0.25, "debt_equity": 0.2, "revenue_growth": 0.2})
    assert signal.direction == "LONG"
    assert signal.confidence == pytest.approx(0.85)  # capped
    assert "Undervalued P/E (12.0)" in signal.reasoning


def test_neutral_inputs_are_neutral(model):
    signal = model.analyze(NEUTRAL)
    assert (signal.direction, signal.confidence) == ("NEUTRAL", 0.4)


def test_negative_pe_is_not_read_as_undervalued(model):
    signal = model.analyze({**NEUTRAL, "pe_ratio": -8})
    assert "Undervalued" not in signal.reasoning
    assert "Negative earnings" in signal.reasoning
    assert signal.direction == "NEUTRAL"


def test_negative_equity_is_not_read_as_low_debt(model):
    signal = model.analyze({**NEUTRAL, "debt_equity": -3})
    assert "Low debt" not in signal.reasoning
    assert "Negative equity" in signal.reasoning


def test_a_loss_making_company_with_negative_equity_is_short(model):
    signal = model.analyze({"pe_ratio": -5, "roe": 0.05, "debt_equity": -2, "revenue_growth": 0.02})
    assert signal.direction == "SHORT"


def test_declining_unprofitable_company_is_short(model):
    signal = model.analyze({"pe_ratio": 40, "roe": -0.1, "debt_equity": 3, "revenue_growth": -0.1})
    assert signal.direction == "SHORT"
    assert signal.confidence == pytest.approx(0.85)  # 0.5 + 5 * 0.08, capped


def test_zero_pe_does_not_amplify_negative_equity(model):
    signal = model.analyze({**NEUTRAL, "pe_ratio": 0, "debt_equity": -3})
    assert signal.direction == "NEUTRAL"
    assert "Negative earnings" not in signal.reasoning
    assert "Undervalued" not in signal.reasoning
    assert "Negative equity (D/E -3.0)" in signal.reasoning


def test_zero_pe_does_not_boost_a_marginal_score(model):
    signal = model.analyze({**NEUTRAL, "pe_ratio": 0, "roe": 0.25})
    assert signal.direction == "NEUTRAL"
    assert "Undervalued" not in signal.reasoning

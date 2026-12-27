"""Regression tests for StockScreener's overall score."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

MODULE_PATH = Path(__file__).resolve().parents[1] / "projects/advanced/ai_stock_analyst/advanced_features.py"


def _screener():
    spec = importlib.util.spec_from_file_location("advanced_features", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    screener = module.StockScreener()
    screener._score_valuation = lambda info: 100.0
    screener._score_growth = lambda info: 0.0
    screener._score_financial_health = lambda info: 0.0
    screener._score_profitability = lambda info: 0.0
    screener._score_momentum = lambda info: 0.0
    return screener


def _screener_with_real_scorers():
    spec = importlib.util.spec_from_file_location("advanced_features", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.StockScreener()


def test_overall_score_applies_the_configured_weights(capsys):
    screener = _screener()

    total = screener.screen_stock("TEST", SimpleNamespace(info={}))

    # Only Valuation scores, and its configured weight is 0.25 (not an equal 0.20).
    assert total == pytest.approx(25.0)
    assert "OVERALL QUALITY SCORE" in capsys.readouterr().out


def test_a_new_category_is_weighted_from_one_table(capsys):
    """A category is one row: display name, weight key and scorer together.

    Regression: the weights were copied key by key into a renamed dict, so a
    category added to ``scoring_weights`` and ``scores`` but not to that copy
    raised ``KeyError`` in the middle of a screening.
    """
    screener = _screener()
    screener.scoring_weights["sentiment"] = 0.5
    screener._score_sentiment = lambda info: 100.0
    screener._score_valuation = lambda info: 0.0

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            screener,
            "categories",
            screener.categories + (("Sentiment", "sentiment", "_score_sentiment"),),
        )
        total = screener.screen_stock("TEST", SimpleNamespace(info={}))

    # Sentiment scores 100 at weight 0.5; every other category scores 0.
    assert total == pytest.approx(50.0)
    assert "Sentiment" in capsys.readouterr().out


def test_every_category_has_a_weight_and_a_scorer():
    """The category table and ``scoring_weights`` must not drift apart."""
    screener = _screener()

    for display_name, weight_key, scorer_name in screener.categories:
        assert weight_key in screener.scoring_weights, f"{display_name}: no weight for {weight_key!r}"
        assert callable(getattr(screener, scorer_name, None)), f"{display_name}: no scorer {scorer_name!r}"


def test_financial_health_treats_reported_zeros_as_values():
    screener = _screener_with_real_scorers()

    assert screener._score_financial_health({}) == 50
    # A debt-free company must not score below one with a little debt
    assert screener._score_financial_health({"debtToEquity": 0}) == 65
    assert screener._score_financial_health({"debtToEquity": 1}) == 65
    # A current ratio of 0 is worse than 0.1, not the same as "missing"
    assert screener._score_financial_health({"currentRatio": 0}) == 30
    assert screener._score_financial_health({"currentRatio": 0.1}) == 30


def test_financial_health_penalises_negative_equity():
    screener = _screener_with_real_scorers()

    assert screener._score_financial_health({"debtToEquity": -80}) == 35


def test_negative_price_to_book_is_not_rewarded_as_cheap():
    screener = _screener_with_real_scorers()

    assert screener._score_valuation({}) == 50
    assert screener._score_valuation({"priceToBook": 1.5}) == 65
    # Negative book equity must not earn the "cheap P/B" bonus
    assert screener._score_valuation({"priceToBook": -3}) == 50
    assert screener._score_valuation({"priceToBook": 6}) == 40


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("strong_buy", 75),
        ("buy", 75),
        ("BUY", 75),
        ("hold", 50),
        ("none", 50),
        (None, 50),
        ("sell", 25),
        ("strong_sell", 25),
        ("underperform", 25),
    ],
)
def test_momentum_uses_every_analyst_recommendation_key(key, expected):
    screener = _screener_with_real_scorers()

    assert screener._score_momentum({"recommendationKey": key}) == expected


def test_momentum_without_a_recommendation_is_neutral():
    assert _screener_with_real_scorers()._score_momentum({}) == 50


@pytest.mark.parametrize(
    "info, score, grade, category",
    [
        ({"trailingPE": 10}, 56.25, "C", "MIXED"),
        ({"trailingPE": 20, "revenueGrowth": 0.1, "currentRatio": 3}, 59.5, "C", "MIXED"),
        ({"revenueGrowth": 0.2, "currentRatio": 3}, 60.0, "B", "GOOD"),
    ],
)
def test_overall_row_preserves_weighted_score(capsys, info, score, grade, category):
    screener = _screener_with_real_scorers()
    total = screener.screen_stock("TEST", SimpleNamespace(info=info))

    output = capsys.readouterr().out
    row = next(line for line in output.splitlines() if line.startswith("OVERALL QUALITY SCORE"))
    assert total == pytest.approx(score)
    assert row.split()[-2:] == [f"{score:.2f}", grade]
    assert f"{category} QUALITY" in output

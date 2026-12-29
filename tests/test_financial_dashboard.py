"""Dashboard metrics stay finite, and generated OHLC bars stay internally consistent."""

import datetime
import importlib.util
import json
import math
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from types import ModuleType

import pytest

pd = pytest.importorskip("pandas")
np = pytest.importorskip("numpy")

MODULE_PATH = (
    Path(__file__).resolve().parents[1] / "projects/intermediate/financial_dashboard/app.py"
)


class _Widget:
    """Stand-in for Streamlit/Plotly objects touched while importing the app."""

    def __call__(self, *args, **kwargs):
        return self

    def __getattr__(self, name):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _load(period="1Y", indicators=False, portfolio=100_000, pie=None, cache=None):
    """Import the dashboard module without starting Streamlit or Plotly."""
    plotly = ModuleType("plotly")
    plotly.__path__ = []
    plotly.__package__ = "plotly"
    express = ModuleType("plotly.express")
    graph_objects = ModuleType("plotly.graph_objects")
    for name, module in (
        ("Figure", graph_objects),
        ("Candlestick", graph_objects),
        ("Scatter", graph_objects),
        ("Bar", graph_objects),
    ):
        setattr(graph_objects, name, _Widget())
    express.pie = pie or _Widget()
    express.histogram = _Widget()
    express.colors = _Widget()

    streamlit = ModuleType("streamlit")

    def cache_data(func=None, **kwargs):
        if func is not None:
            return func
        return lambda wrapped: wrapped

    def columns(spec):
        count = spec if isinstance(spec, int) else len(spec)
        return tuple(_Widget() for _ in range(count))

    class _Sidebar:
        def selectbox(self, *args, **kwargs):
            return "AAPL"

        def radio(self, *args, **kwargs):
            return period

        def checkbox(self, *args, **kwargs):
            return indicators

        def number_input(self, *args, **kwargs):
            return portfolio

        def __getattr__(self, name):
            return _Widget()

    streamlit.cache_data = cache or cache_data
    streamlit.columns = columns
    streamlit.sidebar = _Sidebar()
    streamlit.set_page_config = _Widget()
    streamlit.markdown = _Widget()
    streamlit.metric = _Widget()
    streamlit.plotly_chart = _Widget()
    streamlit.dataframe = _Widget()

    saved = {}
    installed = {
        "plotly": plotly,
        "plotly.express": express,
        "plotly.graph_objects": graph_objects,
        "streamlit": streamlit,
    }
    for name, module in installed.items():
        saved[name] = sys.modules.get(name)
        sys.modules[name] = module
    try:
        spec = importlib.util.spec_from_file_location("financial_dashboard_app", MODULE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        for name, previous in saved.items():
            if previous is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = previous


def _metrics(closes):
    return _load().calculate_metrics(pd.DataFrame({"Close": closes}))


@pytest.mark.parametrize(
    "closes",
    [
        [100.0, 150.0, 225.0],  # constant +50% return -> +Infinity
        [100.0, 50.0, 25.0],  # constant -50% return -> -Infinity
        [100.0, 100.0, 100.0],  # flat prices -> NaN (0/0)
        [80.0, 80.0],  # one observation, sample volatility is NaN
    ],
)
def test_sharpe_is_finite_when_volatility_is_zero(closes):
    metrics = _metrics(closes)
    assert math.isfinite(metrics["sharpe"])
    assert metrics["sharpe"] == 0.0
    # The dashboard prints this value with a two-decimal format.
    assert f"{metrics['sharpe']:.2f}" == "0.00"


def test_sharpe_is_return_over_volatility_when_prices_vary():
    closes = [100.0, 110.0, 90.0, 120.0]
    metrics = _metrics(closes)
    returns = pd.Series(closes).pct_change().dropna()
    volatility = returns.std() * np.sqrt(252)
    expected = (returns.mean() * 252) / volatility

    assert volatility > 0
    assert metrics["volatility"] == pytest.approx(volatility)
    assert metrics["annual_return"] == pytest.approx(returns.mean() * 252)
    assert metrics["sharpe"] == pytest.approx(expected)
    assert math.isfinite(metrics["sharpe"])


def _assert_ohlc_brackets_open_and_close(df):
    top = np.maximum(df["Open"].to_numpy(), df["Close"].to_numpy())
    bottom = np.minimum(df["Open"].to_numpy(), df["Close"].to_numpy())
    above = df["High"].to_numpy() + 1e-8 < top
    below = df["Low"].to_numpy() - 1e-8 > bottom
    assert not above.any(), f"{int(above.sum())} bars have High below Open or Close"
    assert not below.any(), f"{int(below.sum())} bars have Low above Open or Close"
    assert (df["High"] >= df["Low"]).all(), "High is below Low"


def test_ticker_bars_are_stable_across_python_restarts(tmp_path):
    script = """
import json
import sys
from pathlib import Path
from test_financial_dashboard import _load

app = _load()
bars = {ticker: app.generate_stock_data(ticker, 21).to_numpy().tolist()
        for ticker in ("AAPL", "MSFT")}
Path(sys.argv[1]).write_text(json.dumps(bars))
"""

    def paths(seed):
        output = tmp_path / f"bars-{seed}.json"
        subprocess.run(
            [sys.executable, "-c", script, str(output)],
            cwd=Path(__file__).parent,
            env={**os.environ, "PYTHONHASHSEED": seed},
            check=True,
        )
        return json.loads(output.read_text())

    first = paths("1")
    assert first == paths("2")
    assert first["AAPL"] != first["MSFT"]


def test_cached_bars_roll_forward_after_weekend(monkeypatch):
    class ClockDate(datetime.date):
        @classmethod
        def today(cls):
            return current

    current = ClockDate(2026, 1, 4)  # Sunday
    monkeypatch.setattr(datetime, "date", ClockDate)
    app = _load(cache=lru_cache(maxsize=None))
    assert app.df.index[-1] == pd.Timestamp("2026-01-02")

    current = ClockDate(2026, 1, 5)
    expected = pd.bdate_range(end=current, periods=302, name="Date")
    for ticker in ("AAPL", "SPY"):
        refreshed = app.generate_stock_data(ticker, 302)
        assert refreshed.index.equals(expected)


def test_generate_stock_data_preserves_numpy_random_stream():
    original_state = np.random.get_state()
    try:
        app = _load()
        np.random.seed(123)
        np.random.random()
        app.generate_stock_data("TEST", days=5)
        actual = np.random.random(5)
    finally:
        np.random.set_state(original_state)

    np.testing.assert_array_equal(actual, np.random.RandomState(123).random(6)[1:])


@pytest.mark.parametrize("ticker", ["AAPL", "GOOGL", "MSFT", "AMZN", "META", "TSLA", "NVDA"])
@pytest.mark.parametrize("days", [21, 252])
def test_generated_dashboard_bars_keep_high_and_low_around_open_and_close(ticker, days):
    """The candlestick chart plots these synthetic bars; High/Low must contain Open and Close."""
    df = _load().generate_stock_data(ticker, days=days)
    assert len(df) == days
    _assert_ohlc_brackets_open_and_close(df)


@pytest.mark.parametrize("period, days", [("1M", 21), ("3M", 63), ("6M", 126), ("1Y", 252)])
def test_period_selection_keeps_the_same_recent_prices_and_volume(period, days):
    year = _load("1Y")
    selected = _load(period)

    assert len(year.df) == len(year.benchmark) == 252
    for full, window in [(year.df, selected.df), (year.benchmark, selected.benchmark)]:
        pd.testing.assert_frame_equal(window, full.tail(days))
    pd.testing.assert_index_equal(selected.df.index, selected.benchmark.index)
    assert selected.metrics["current_price"] == year.metrics["current_price"]


@pytest.mark.parametrize("period", ["1M", "3M", "6M", "1Y"])
def test_zoom_keeps_annual_statistics_and_indicator_history(period):
    app = _load(period, indicators=True)
    history = app.generate_stock_data("AAPL", 302)
    close = history["Close"]
    annual = history.loc[history.index > history.index[-1] - pd.Timedelta(weeks=52)]
    prior = close[close.index.year < close.index[-1].year].iloc[-1]
    stats = app.stats_df.set_index("Metric")["Value"]
    assert stats["52-Week High"] == f"${annual['High'].max():.2f}"
    assert stats["52-Week Low"] == f"${annual['Low'].min():.2f}"
    assert stats["YTD Return"] == f"{close.iloc[-1] / prior - 1:.1%}"
    for actual, expected in [
        (app.sma_20, close.rolling(20).mean()),
        (app.sma_50, close.rolling(50).mean()),
        (app.bb_mid, close.rolling(20).mean()),
        (app.bb_std, close.rolling(20).std()),
    ]:
        assert actual.index.equals(app.df.index)
        assert actual.notna().all()
        np.testing.assert_allclose(actual, expected.tail(len(app.df)))


def test_annual_statistics_use_prior_close_and_exclude_old_extremes():
    history = pd.DataFrame(
        {
            "Close": [80, 100, 105, 110],
            "High": [200, 103, 108, 115],
            "Low": [10, 95, 101, 104],
        },
        index=pd.to_datetime(["2025-01-03", "2025-12-31", "2026-01-01", "2026-01-02"]),
    )
    stats = _load().annual_statistics(history)
    assert stats["high_52w"] == 115
    assert stats["low_52w"] == 95
    assert stats["ytd_return"] == pytest.approx(0.1)


def test_allocation_hover_scales_with_portfolio_without_changing_weights():
    calls = []

    def capture(frame, **kwargs):
        calls.append((frame, kwargs))
        return _Widget()

    for amount in (100_000, 200_000):
        _load(portfolio=amount, pie=capture)
    assert len(calls) == 2
    for (frame, options), multiplier in zip(calls, [1, 2]):
        assert options["hover_data"]["Value"] == ":$,.2f"
        assert frame[options["values"]].tolist() == [0.60, 0.25, 0.10, 0.05]
        assert frame["Value"].tolist() == [multiplier * v for v in [60000, 25000, 10000, 5000]]

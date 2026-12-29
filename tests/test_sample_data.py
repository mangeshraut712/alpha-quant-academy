"""Generated prices and option quotes must be internally consistent."""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pd = pytest.importorskip("pandas")
np = pytest.importorskip("numpy")

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "generate_sample_data.py"
COMMITTED_PRICES = ROOT / "data" / "sample_stock_prices.csv"
COMMITTED_OPTIONS = ROOT / "data" / "sample_options_chain.csv"


def _assert_ohlc_brackets_open_and_close(df):
    top = np.maximum(df["Open"].to_numpy(), df["Close"].to_numpy())
    bottom = np.minimum(df["Open"].to_numpy(), df["Close"].to_numpy())
    above = df["High"].to_numpy() + 1e-8 < top
    below = df["Low"].to_numpy() - 1e-8 > bottom
    assert not above.any(), f"{int(above.sum())} bars have High below Open or Close"
    assert not below.any(), f"{int(below.sum())} bars have Low above Open or Close"
    assert (df["High"] >= df["Low"]).all(), "High is below Low"


def _copy_generator(project):
    scripts = project / "scripts"
    scripts.mkdir(parents=True)
    (project / "data").mkdir()
    return Path(shutil.copy2(MODULE_PATH, scripts))


def _load(tmp_path, monkeypatch):
    script = _copy_generator(tmp_path)
    monkeypatch.chdir(script.parent)
    spec = importlib.util.spec_from_file_location("generate_sample_data_under_test", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_stock_prices_keep_high_and_low_around_open_and_close(tmp_path, monkeypatch):
    module = _load(tmp_path, monkeypatch)
    np.random.seed(0)
    df = module.generate_stock_prices("TEST", periods=400)

    _assert_ohlc_brackets_open_and_close(df)


def test_generated_option_bid_does_not_exceed_ask(tmp_path):
    script = _copy_generator(tmp_path)
    subprocess.run([sys.executable, str(script)], cwd=script.parent, check=True)

    options = pd.read_csv(tmp_path / "data" / "sample_options_chain.csv")
    crossed = options.loc[options["Bid"] > options["Ask"], ["Type", "Strike", "Bid", "Ask"]]
    assert crossed.empty, "bid above ask:\n" + crossed.to_string(index=False)


def test_committed_stock_prices_keep_high_and_low_around_open_and_close():
    """Learners load data/sample_stock_prices.csv directly; those bars must be valid."""
    df = pd.read_csv(COMMITTED_PRICES)
    assert not df.empty
    _assert_ohlc_brackets_open_and_close(df)


def test_committed_option_bid_does_not_exceed_ask():
    """Learners load data/sample_options_chain.csv directly; quotes must not be crossed."""
    options = pd.read_csv(COMMITTED_OPTIONS)
    assert not options.empty
    crossed = options.loc[options["Bid"] > options["Ask"], ["Type", "Strike", "Bid", "Ask"]]
    assert crossed.empty, "bid above ask:\n" + crossed.to_string(index=False)


def test_economic_indicators_cover_every_calendar_month_end(tmp_path, monkeypatch):
    from calendar import monthrange
    from datetime import date

    _load(tmp_path, monkeypatch)
    indicators = pd.read_csv(tmp_path / "data" / "economic_indicators.csv")
    assert indicators["Date"].tolist() == [
        date(year, month, monthrange(year, month)[1]).isoformat()
        for year in range(2020, 2025)
        for month in range(1, 13)
    ]


def test_root_invocation_keeps_csvs_in_the_project(tmp_path):
    project = tmp_path / "academy"
    script = _copy_generator(project)
    neighbor = tmp_path / "data"
    neighbor.mkdir()
    sentinel = neighbor / "sample_stock_prices.csv"
    sentinel.write_bytes(b"neighbor data\n")

    subprocess.run([sys.executable, str(script)], cwd=project, check=True)

    assert sentinel.read_bytes() == b"neighbor data\n"
    assert list(neighbor.iterdir()) == [sentinel]
    assert {path.name for path in (project / "data").glob("*.csv")} == {
        "sample_stock_prices.csv", "sample_portfolio.csv", "financial_ratios.csv",
        "sample_options_chain.csv", "economic_indicators.csv", "transaction_history.csv",
    }

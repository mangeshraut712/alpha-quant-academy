"""Generated prices and option quotes must be internally consistent."""

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

pd = pytest.importorskip("pandas")
np = pytest.importorskip("numpy")

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "generate_sample_data.py"


def _load(tmp_path, monkeypatch):
    # Importing the script writes CSVs next to the working directory.
    work = tmp_path / "scripts"
    work.mkdir()
    (tmp_path / "data").mkdir()
    monkeypatch.chdir(work)
    spec = importlib.util.spec_from_file_location("generate_sample_data_under_test", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_stock_prices_keep_high_and_low_around_open_and_close(tmp_path, monkeypatch):
    module = _load(tmp_path, monkeypatch)
    np.random.seed(0)
    df = module.generate_stock_prices("TEST", periods=400)

    top = np.maximum(df["Open"].to_numpy(), df["Close"].to_numpy())
    bottom = np.minimum(df["Open"].to_numpy(), df["Close"].to_numpy())
    above = df["High"].to_numpy() + 1e-8 < top
    below = df["Low"].to_numpy() - 1e-8 > bottom
    assert not above.any(), f"{int(above.sum())} bars have High below Open or Close"
    assert not below.any(), f"{int(below.sum())} bars have Low above Open or Close"


def test_generated_option_bid_does_not_exceed_ask(tmp_path):
    work = tmp_path / "scripts"
    work.mkdir()
    (tmp_path / "data").mkdir()
    subprocess.run([sys.executable, str(MODULE_PATH)], cwd=work, check=True)

    options = pd.read_csv(tmp_path / "data" / "sample_options_chain.csv")
    crossed = options.loc[options["Bid"] > options["Ask"], ["Type", "Strike", "Bid", "Ask"]]
    assert crossed.empty, "bid above ask:\n" + crossed.to_string(index=False)

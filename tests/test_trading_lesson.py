"""Exercise the actual performance table in the trading lesson."""
import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest


@pytest.fixture(scope="module")
def metrics(tmp_path_factory):
    notebook = (
        Path(__file__).resolve().parents[1]
        / "curriculum/05-machine-learning/04-algorithmic-trading/01_algorithmic_trading.ipynb"
    )
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    source = next(
        "".join(cell["source"]) for cell in cells
        if cell["cell_type"] == "code" and "".join(cell["source"]).startswith("def calculate_metrics(")
    )
    script = tmp_path_factory.mktemp("lesson") / "metrics.py"
    script.write_text(source, encoding="utf-8")
    df = pd.DataFrame({"Strategy_Returns": [-0.2, 0.1], "Returns": [0.1, -0.2]})
    return runpy.run_path(str(script), init_globals={"np": np, "pd": pd, "df": df})["calculate_metrics"]


@pytest.mark.parametrize("returns, expected", [
    ([-0.20, 0.10], "-20.00%"),
    ([-0.10, -0.20], "-28.00%"),
    ([0.10, -0.20], "-20.00%"),
    ([0.10, 0.20], "0.00%"),
    ([-1.0, 0.10], "-100.00%"),
])
def test_drawdown_includes_starting_wealth(metrics, returns, expected):
    assert metrics(pd.Series(returns))["Max Drawdown"] == expected
    assert metrics(pd.Series([0.0, *returns]))["Max Drawdown"] == expected


def test_initial_wealth_is_not_a_trading_day(metrics):
    result = metrics(pd.Series([np.nan, -0.2, 0.1]))
    assert result["Win Rate"] == "50.00%"
    assert result["Annual Return"] == "-1260.00%"
    assert result["Max Drawdown"] == "-20.00%"

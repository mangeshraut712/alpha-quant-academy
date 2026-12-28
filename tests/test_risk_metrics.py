"""Run the risk lesson's published calculations with synthetic daily returns."""
import json
import runpy
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture(scope="module")
def conditional_var(tmp_path_factory):
    notebook = (
        Path(__file__).resolve().parents[1]
        / "curriculum/04-financial-analysis/04-risk-metrics/01_risk_metrics.ipynb"
    )
    lesson = {"np": np, "returns": np.arange(-5, 95) / 1000, "portfolio_value": 1000}
    cells = []
    for cell in json.loads(notebook.read_text(encoding="utf-8"))["cells"]:
        source = "".join(cell["source"])
        if cell["cell_type"] == "code" and source.startswith(
            ("def historical_var(", "def conditional_var(")
        ):
            cells.append(source)
    script = tmp_path_factory.mktemp("lesson") / "risk_metrics.py"
    script.write_text("\n".join(cells), encoding="utf-8")
    return runpy.run_path(str(script), init_globals=lesson)["conditional_var"]


def test_ties_fill_only_the_five_worst_days(conditional_var):
    days = np.r_[-0.10, np.zeros(99)]
    for sample in (days, days[::-1]):
        assert conditional_var(sample) == pytest.approx(-0.02)


def test_distinct_days_keep_the_existing_result(conditional_var):
    assert conditional_var(np.arange(-5, 95) / 1000) == pytest.approx(-0.003)


def test_fractional_tail_weights_the_next_day(conditional_var):
    days = np.array([0.01, -0.06, 0.02, -0.03, 0.03, 0.04])
    assert conditional_var(days, 0.75) == pytest.approx((-0.06 - 0.03 * 0.5) / 1.5)
    assert conditional_var(days, 0.95) == pytest.approx(-0.06)


def test_confidence_boundaries(conditional_var):
    days = np.array([-0.05, 0.01])
    assert conditional_var(days, 0) == pytest.approx(-0.02)
    assert conditional_var(days, 1) == pytest.approx(-0.05)
    with pytest.raises(ValueError):
        conditional_var(days, 1.1)

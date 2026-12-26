"""Exercise the published Python examples with small, offline lesson inputs."""
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest


def run_solution(tmp_path, module, **lesson):
    path = Path(__file__).resolve().parents[1] / "exercises/solutions/ALL_SOLUTIONS.md"
    section = path.read_text(encoding="utf-8").split(f"## Module {module}:", 1)[1]
    code = section.split("```python", 1)[1].split("```", 1)[0]
    example = tmp_path / "example.py"
    example.write_text(code, encoding="utf-8")
    return runpy.run_path(str(example), init_globals=lesson)


def test_allocation_uses_the_lessons_initial_vector(tmp_path):
    pytest.importorskip("scipy.optimize")
    result = run_solution(
        tmp_path, "4.3", assets=["A", "B", "C"], n_assets=3, initial=np.full(3, 1 / 3),
        expected_returns=np.array([0.1, 0.2, 0.6]), cov_matrix=np.eye(3),
        sharpe_ratio=lambda w, r, cov: w @ r / np.sqrt(w @ cov @ w),
    )["result"]
    assert result.success
    assert result.x.sum() == pytest.approx(1)
    assert max(result.x) == pytest.approx(0.5)


def test_fold_report_shows_the_observed_extremes(tmp_path, monkeypatch, capsys):
    selection = pytest.importorskip("sklearn.model_selection")
    scores = np.array([0., 1., 1., 1., 1.])
    monkeypatch.setattr(selection, "cross_val_score", lambda *args, **kwargs: scores)
    run_solution(tmp_path, "5.1", X_train_c_scaled=np.eye(10), y_train_c=np.arange(10) % 2)
    report = capsys.readouterr().out
    assert "Observed range: [0.0000, 1.0000]" in report
    assert "95% CI" not in report


def test_rolling_forecasts_keep_the_held_out_business_dates(tmp_path, monkeypatch):
    arima = pytest.importorskip("statsmodels.tsa.arima.model")
    ts = pd.Series(np.arange(20.), index=pd.bdate_range("2025-01-01", periods=20))

    class LastObservation:
        def __init__(self, train, order):
            self.train = train

        def fit(self):
            return self

        def forecast(self, steps):
            date = self.train.index[-1] + pd.offsets.BDay()
            return pd.Series([self.train.iloc[-1]], index=[date])

    monkeypatch.setattr(arima, "ARIMA", LastObservation)
    lesson = run_solution(tmp_path, "5.2", ts=ts)
    pd.testing.assert_series_equal(lesson["predictions"], ts.shift(1).iloc[16:])
    assert lesson["mae"] == 1

"""Deterministic state contracts for the synthetic engine, with no market data."""
import copy
import importlib.util
import sys
from datetime import datetime
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

import pytest

MODULE_PATH = Path(__file__).resolve().parents[1] / 'projects/advanced/ai_stock_analyst/enhanced_engine.py'


def load_engine():
    name = 'enhanced_engine_state_contract'
    spec = importlib.util.spec_from_file_location(name, MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    # These contracts exercise state ownership and IDs, not numerical models.
    # Keep the CI suite independent of the optional NumPy runtime.
    with patch.dict(sys.modules, {name: module, 'numpy': ModuleType('numpy')}):
        spec.loader.exec_module(module)
    return module


class FakeAnalyst:
    def __init__(self, fail=None):
        self.risk_manager = SimpleNamespace(cooldown_seconds=7, max_trades_per_day=2,
                                            current_capital=1000, trade_history=[])
        self.analytics = SimpleNamespace(trades=['existing'])
        self.pending_proposals = ['existing-pending']
        self.active_trades = ['existing-active']
        self.calls = 0
        self.fail = fail

    def analyze_stock(self, ticker, data):
        self.calls += 1
        if self.fail == 'analysis':
            raise RuntimeError('synthetic analysis failure')

    def generate_trade_proposal(self, ticker, data):
        proposal = SimpleNamespace(id=f'sim-{self.calls}', confidence=0.5,
                                   take_profit=2.0, stop_loss=1.0)
        self.pending_proposals.append(proposal.id)
        return proposal

    def approve_proposal(self, proposal_id):
        self.pending_proposals.remove(proposal_id)
        self.active_trades.append(proposal_id)

    def close_trade(self, proposal_id, exit_price):
        self.risk_manager.current_capital += exit_price
        self.risk_manager.trade_history.append(exit_price)
        self.analytics.trades.append(proposal_id)
        self.active_trades.remove(proposal_id)
        if self.fail == 'close':
            raise RuntimeError('synthetic close failure')

    def get_performance_report(self):
        assert self.risk_manager.cooldown_seconds == 7
        assert self.risk_manager.max_trades_per_day == 2
        return f'Synthetic trades={len(self.analytics.trades)}'


def test_simulation_operates_on_a_copy_and_keeps_the_supplied_snapshot(capsys):
    module = load_engine()
    original = FakeAnalyst()
    before = copy.deepcopy(original.__dict__)
    runner = module.MarketBacktester(original)
    runner.run_simulation('TEST', iterations=2)
    assert original.__dict__ == before
    assert runner.analyst is original
    assert 'Synthetic trades=3' in capsys.readouterr().out


@pytest.mark.parametrize('stage', ['analysis', 'close'])
def test_failed_simulation_keeps_original_state_and_risk_configuration(stage):
    module = load_engine()
    original = FakeAnalyst(fail=stage)
    before = copy.deepcopy(original.__dict__)
    with pytest.raises(RuntimeError, match='synthetic'):
        module.MarketBacktester(original).run_simulation('TEST', iterations=2)
    assert original.__dict__ == before


def test_proposals_generated_in_the_same_second_have_distinct_ids(monkeypatch):
    module = load_engine()

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls):
            return cls(2026, 12, 14, 12, 0, 0)

    monkeypatch.setattr(module, 'datetime', FrozenDateTime)
    engine = module.MultiModelEngine()
    monkeypatch.setattr(engine, 'analyze', lambda data: {
        'actionable': True, 'consensus': {'direction': 'LONG', 'confidence': 0.9},
        'signals': {},
    })
    first = engine.generate_proposal('TEST', {'price': 100.0, 'atr': 2.0})
    second = engine.generate_proposal('TEST', {'price': 100.0, 'atr': 2.0})
    assert first.id != second.id
    assert first.id.startswith('prop_TEST_20261214120000_')
    assert second.id.startswith('prop_TEST_20261214120000_')



def test_real_analyst_constructor_graph_stays_isolated_during_simulation(monkeypatch, capsys):
    module = load_engine()
    monkeypatch.setattr(module.MultiModelEngine, 'analyze', lambda self, data: {
        'actionable': True,
        'consensus': {'direction': 'LONG', 'confidence': 0.9},
        'signals': {},
    })
    # Exercise actual proposals, approval, closure and risk recording, while
    # excluding numerical reporting/model quality from this ownership contract.
    monkeypatch.setattr(module.PerformanceAnalytics, 'generate_report',
                        lambda self: f'Actual synthetic trades={len(self.trades)}')
    original = module.EnhancedAIAnalyst()
    before = copy.deepcopy((original.risk_manager.__dict__, original.analytics.__dict__,
                            original.pending_proposals, original.active_trades))
    risk_manager = original.risk_manager
    module.MarketBacktester(original).run_simulation('TEST', iterations=2)
    after = (original.risk_manager.__dict__, original.analytics.__dict__,
             original.pending_proposals, original.active_trades)
    assert after == before
    assert original.risk_manager is risk_manager
    assert 'Actual synthetic trades=2' in capsys.readouterr().out

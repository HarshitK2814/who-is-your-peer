from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from peerrel import backtest as v1
from peerrel.portfolio import OptConfig
from peerrel.v2 import runner as v2
from peerrel.v2 import stylemodel


@pytest.mark.parametrize('version', [1, 2])
def test_execution_day_shock_cannot_change_decision(monkeypatch, tmp_path, version):
    dates = pd.to_datetime(['2020-01-31', '2020-02-29'])
    months = pd.DataFrame({'date': dates, 'signal_day': pd.to_datetime(['2020-01-31', '2020-02-28']),
                           'exec_day': pd.to_datetime(['2020-02-03', '2020-03-02'])})
    idx = pd.MultiIndex.from_product([dates, [1, 2]], names=['date', 'cik'])
    panel = pd.DataFrame({'ticker': ['A', 'B'] * 2, 'raw_close': 10., 'n_obs': 300,
                          'adv_63d': 1e8, 'mcap': [2e9, 1e9] * 2, 'sic': 2000,
                          'spread': .002, 'vol_63d': .02, 'ret_fwd': 0.}, index=idx)
    days = pd.to_datetime(['2020-01-31', '2020-02-03', '2020-02-28', '2020-03-02'])
    daily = pd.DataFrame(0., index=days, columns=['A', 'B'])
    daily.loc['2020-02-28', 'A'] = .1
    factors = pd.DataFrame({'Mkt-RF': 0., 'RF': 0.}, index=days)
    monthly = pd.DataFrame({'RF': [0., 0.]}, index=pd.to_datetime(['2020-02-29', '2020-03-31']))
    groups = pd.DataFrame({s: [1, 1] for s in v1.PEER_SCHEMES if s != 'RCLUST'}, index=[1, 2])
    model = SimpleNamespace(tickers=pd.Index(['A', 'B']), beta=np.ones(2), L=np.zeros((2, 1)), d=np.ones(2) * .0001)
    monkeypatch.setattr(v1.risk, 'estimate', lambda *args: model)
    monkeypatch.setattr(v1.Backtest, '_cluster_labels', lambda *args: pd.Series(dtype=float))
    monkeypatch.setattr(v1, 'theme_scores', lambda x, _: pd.DataFrame(1., index=x.index, columns=['a', 'b', 'c']))
    monkeypatch.setattr(v2, 'theme_scores', v1.theme_scores)
    monkeypatch.setattr(v1, 'book_signal', lambda b, x, labels: (pd.Series([1., -1.], index=x.index), None))
    monkeypatch.setattr(v2, 'book_signal', v1.book_signal)
    monkeypatch.setattr(v1, 'resolve_small_groups', lambda groups, s: pd.Series('X', index=groups.index))
    monkeypatch.setattr(v2, 'resolve_small_groups', v1.resolve_small_groups)
    monkeypatch.setattr(stylemodel, 'model_at', lambda *args: (_ for _ in ()).throw(ValueError()))
    seen = []

    def opt(*args, **kwargs):
        seen.append(args[4].copy())
        w = np.array([.2, -.2]) if len(seen) % 2 else args[4].copy()
        return (w, {'failed': False, 'fallback': False}) if version == 2 else w

    monkeypatch.setattr(v2 if version == 2 else v1, 'optimise_v2' if version == 2 else 'optimise', opt)
    cfg = v1.BacktestConfig(books=['C_ALL'])
    optcfg = OptConfig(risk_aversion=1.)
    expo = pd.DataFrame([{'date': d, 'ticker': ticker, **{s: 0. for s in stylemodel.STYLES}}
                         for d in dates for ticker in ['A', 'B']])
    v2cfg = {'borrow_tiers_bps': [25], 'borrow_tier_cuts': [], 'style_tol': .05, 'turnover_cap': 1.}

    def run(shock, path, capped=False):
        dr = daily.copy()
        dr.loc['2020-03-02', 'A'] = shock
        p = panel.copy()
        p.loc[(dates[0], 1), 'ret_fwd'] = (1.1 * (1 + shock) - 1)
        bt_cls = v2.BacktestV2 if version == 2 else v1.Backtest
        bt = bt_cls(p, dr, factors, monthly, months, groups, optcfg, cfg)
        if version == 2:
            spec = {'C_ALL': dict(signal='C_ALL', neutral=None, style=False, turnover=capped, borrow='flat')}
            return bt.run_v2(list(dates), path, spec, v2cfg, expo, None)
        return bt.run(list(dates), path)

    base = run(0., tmp_path / 'base')
    shock = run(.5, tmp_path / 'shock')
    np.testing.assert_allclose(seen[1], seen[3])
    assert shock.iloc[1].turnover > base.iloc[1].turnover
    a = pd.read_parquet(tmp_path / 'base' / 'weights.parquet')
    b = pd.read_parquet(tmp_path / 'shock' / 'weights.parquet')
    pd.testing.assert_frame_equal(a, b)
    if version == 2:
        v2cfg['turnover_cap'] = .2
        run(0., tmp_path / 'within_cap', capped=True)
        with pytest.raises(ValueError, match='execution turnover cap exceeded'):
            run(20., tmp_path / 'cap', capped=True)
        assert not (tmp_path / 'cap' / 'returns.parquet').exists()


def test_drift_rejects_missing_held_return():
    from peerrel.accounting import drift_weights
    dates = pd.to_datetime(['2020-01-01', '2020-01-02'])
    with pytest.raises(ValueError, match='missing daily return'):
        drift_weights(pd.Series({'A': .2}), pd.DataFrame({'A': [0., np.nan]}, index=dates), dates[0], dates[1])

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from peerrel.backtest import BacktestConfig
from peerrel.v2 import styledata


def test_paper_record_rejects_missing_held_outcomes(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("pipeline", Path(__file__).parents[1] / "scripts" / "run.py")
    run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run)
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(run, "PROCESSED", tmp_path / "processed")
    t = pd.Timestamp("2020-01-31")
    out = tmp_path / "paper_trading" / "2020-01"
    out.mkdir(parents=True)
    pd.DataFrame({"book": ["B", "B"], "ticker": ["A", "B"], "w": [.2, 0.]}).to_csv(out / "weights.csv", index=False)
    rets = pd.DataFrame({"date": [t], "book": ["B"], "cost": [.01], "borrow": [.001]})
    panel = pd.DataFrame({"ticker": ["A", "B"], "ret_fwd": [np.nan, np.nan]}, index=pd.DatetimeIndex([t, t], name="date"))
    monkeypatch.setattr(run.pd, "read_parquet", lambda path, **kw: panel if "panel.parquet" in str(path) else rets)
    with pytest.raises(ValueError, match="missing forward return"):
        run.step_paper_record("2020-01")
    assert not (out / "realised.csv").exists()
    panel.loc[:, "ret_fwd"] = [.1, np.nan]
    run.step_paper_record("2020-01")
    result = pd.read_csv(out / "realised.csv").iloc[0]
    assert result.gross_ret == pytest.approx(.02)
    assert result.net_ret_before_financing == pytest.approx(.009)


def test_style_cache_rebuilds_for_changed_inputs_and_legacy_cache(tmp_path, monkeypatch):
    p = tmp_path / "data" / "processed"
    p.mkdir(parents=True)
    for name in ("style_expo", "style_fret", "style_resid"):
        pd.DataFrame({"v": [-1]}).to_parquet(p / (name + ".parquet"))
    calls = []
    def build(panel, *args):
        calls.append(1)
        return pd.DataFrame({"v": [panel.iloc[0, 0]]}), {}
    monkeypatch.setattr(styledata, "month_exposures", build)
    monkeypatch.setattr(styledata.sm, "fit_history", lambda *a: SimpleNamespace(fret=pd.DataFrame({"v": [1]}), resid=pd.DataFrame({"v": [2]})))
    panel = pd.DataFrame({"value": [1.]})
    daily = pd.DataFrame({"A": [0.]})
    mkt = pd.Series([0.])
    months = pd.DataFrame({"date": [pd.Timestamp("2020-01-31")], "signal_day": [pd.Timestamp("2020-01-31")]})
    ind = pd.Series([1])
    cfg = BacktestConfig()
    args = (tmp_path, panel, daily, mkt, months, ind, cfg)
    assert styledata.load_or_build(*args)[0].v.iloc[0] == 1
    styledata.load_or_build(*args)
    assert len(calls) == 1
    panel.iloc[0, 0] = 2.
    assert styledata.load_or_build(*args)[0].v.iloc[0] == 2
    daily.iloc[0, 0] = .1
    styledata.load_or_build(*args)
    cfg.min_price = 10
    styledata.load_or_build(*args)
    assert len(calls) == 4

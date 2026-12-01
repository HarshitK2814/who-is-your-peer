import numpy as np
import pandas as pd
import pytest
from peerrel.accounting import industry_exposure
from peerrel.features import panel
from peerrel.features.fundamentals import period_characteristics, point_in_time
from peerrel.data.xbrl import first_reported


@pytest.mark.parametrize('month_end,signal,execution', [
    ('2021-10-31', '2021-10-29', '2021-11-01'),  # Sunday
    ('2021-12-31', '2021-12-30', '2022-01-03'),  # exchange holiday
])
def test_nontrading_month_end_uses_last_trading_day_cutoff(monkeypatch, month_end, signal, execution):
    idx = pd.MultiIndex.from_tuples([(1, 2020 * 12 + 2)], names=['cik', 'm'])
    period = pd.DataFrame({'shares_out': [10.], 'avail_shares_out': pd.to_datetime([signal])}, index=idx)
    cal = pd.to_datetime([signal, execution])
    px = pd.DataFrame({'date': cal})
    mapped = panel.month_end_map(cal, month_end, month_end).iloc[0]
    assert mapped.signal_day == pd.Timestamp(signal)
    assert mapped.exec_day == pd.Timestamp(execution)
    seen = []
    def pit(p, dates, **kwargs):
        seen.extend(dates)
        return point_in_time(p, dates, **kwargs)
    monkeypatch.setattr(panel, 'point_in_time', pit)
    def stop(*args):
        raise RuntimeError('cutoff observed')
    monkeypatch.setattr(panel, 'market_features', stop)
    with pytest.raises(RuntimeError, match='cutoff observed'):
        panel.build_panel(period, px, pd.DataFrame({'cik': [1], 'ticker': ['A']}), month_end, month_end)
    assert seen == [pd.Timestamp(signal)]
    assert np.isnan(point_in_time(period, pd.DatetimeIndex(seen))['shares_out'].iloc[0])


def test_financing_feature_waits_for_all_present_components():
    def fact(concept, start, end, val, filed):
        return dict(cik=1, concept=concept, priority=0, start=start, end=end, val=val, filed=filed,
                    form='10-K', accn=concept+filed, fy=2019, fp='FY')
    facts = first_reported(pd.DataFrame([
        fact('assets', None, '2018-12-31', 100, '2019-02-01'),
        fact('assets', None, '2019-12-31', 120, '2020-02-01'),
        fact('cfo', '2019-01-01', '2019-12-31', 10, '2020-02-01'),
        fact('debt_issued', '2019-01-01', '2019-12-31', 22, '2020-03-20'),
    ]))
    chars = period_characteristics(facts)
    row = chars.loc[[(1, 2020 * 12)]].iloc[0]
    assert row['ext_financing_neg'] == pytest.approx(-.2)
    assert row['avail_ext_financing_neg'] == pd.Timestamp('2020-03-20')
    pit = point_in_time(chars[['ext_financing_neg', 'avail_ext_financing_neg']], pd.to_datetime(['2020-02-29','2020-03-20','2020-03-21']))
    assert pit['ext_financing_neg'].isna().tolist() == [True, True, False]


def test_industry_exposure_shows_cancellation_and_unclassified():
    result = industry_exposure([.2, -.1, -.1, .05], ['A', 'A', 'B', None])
    assert result['industry_net_abs_sum'] == pytest.approx(.25)
    assert result['industry_net_abs_max'] == pytest.approx(.1)
    assert result['industry_unclassified_gross'] == pytest.approx(.05)

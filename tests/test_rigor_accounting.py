import numpy as np
import pytest
from peerrel.accounting import realised_pnl, scaled_cost_inputs
from peerrel.portfolio import OptConfig, trade_cost


@pytest.mark.parametrize('multiplier', [0., .5, 1., 2., 5.])
def test_spread_and_impact_scale_once(multiplier):
    hs, vol = np.array([.001, .002]), np.array([.02, .03])
    adv, dw = np.array([1e7, 2e7]), np.array([.01, -.02])
    cfg = OptConfig(risk_aversion=1)
    a, b = scaled_cost_inputs(hs, vol, multiplier)
    assert trade_cost(dw, a, b, adv, cfg) == pytest.approx(multiplier * trade_cost(dw, hs, vol, adv, cfg))


@pytest.mark.parametrize('weight', [-.1, .1])
def test_missing_held_return_is_not_zero(weight):
    with pytest.raises(ValueError, match='held position'):
        realised_pnl([weight, .2], [np.nan, .1])


def test_unknown_unheld_outcome_and_known_short_loss():
    assert realised_pnl([0, -.2], [np.nan, .1]) == pytest.approx(-.02)


@pytest.mark.parametrize('m', [-1, np.nan, np.inf])
def test_bad_stress_rejected(m):
    with pytest.raises(ValueError):
        scaled_cost_inputs([.01], [.02], m)

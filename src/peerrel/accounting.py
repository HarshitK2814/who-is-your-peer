"""Explicit missing-outcome and cost-scaling contracts for monthly books."""
import numpy as np


def scaled_cost_inputs(half_spread, daily_vol, multiplier):
    if not np.isfinite(multiplier) or multiplier < 0:
        raise ValueError('cost multiplier must be finite and nonnegative')
    return np.asarray(half_spread) * multiplier, np.asarray(daily_vol) * multiplier


def realised_pnl(weights, returns):
    w, r = np.asarray(weights), np.asarray(returns)
    if w.shape != r.shape or not np.isfinite(w).all():
        raise ValueError('aligned finite weights required')
    if np.any((w != 0) & ~np.isfinite(r)):
        raise ValueError('missing forward return on held position; resolve data/delisting first')
    return float(w @ np.where(np.isfinite(r), r, 0.))

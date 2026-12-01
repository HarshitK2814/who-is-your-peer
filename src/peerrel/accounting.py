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


def industry_exposure(weights, groups):
    """Absolute net exposure by original industry; missing classifications remain visible."""
    import pandas as pd
    w = np.asarray(weights, dtype=float)
    labels = np.asarray(groups)
    if w.ndim != 1 or labels.shape != w.shape or not np.isfinite(w).all():
        raise ValueError("aligned finite weights and industry labels required")
    frame = pd.DataFrame({"weight": w, "industry": pd.Series(labels).fillna("UNCLASSIFIED").astype(str)})
    by_group = frame.groupby("industry")["weight"].sum()
    return {"industry_net_abs_sum": float(by_group.abs().sum()),
            "industry_net_abs_max": float(by_group.abs().max()) if len(by_group) else 0.,
            "industry_unclassified_gross": float(frame.loc[frame.industry == "UNCLASSIFIED", "weight"].abs().sum())}

"""Explicit missing-outcome and cost-scaling contracts for monthly books."""
import numpy as np
import pandas as pd


def validate_months(dates):
    dates = pd.DatetimeIndex(dates)
    if dates.empty or not dates.is_unique or not dates.is_monotonic_increasing or not dates.is_month_end.all():
        raise ValueError('dates must be ordered unique month ends')
    if len(dates) > 1 and not all(dates[i] + pd.offsets.MonthEnd(1) == dates[i + 1] for i in range(len(dates) - 1)):
        raise ValueError('backtest months must be consecutive')


def drift_weights(weights, daily_returns, start, end):
    """Drift post-close weights from start close to end close using observed returns."""
    if pd.isna(end) or (start is not None and (pd.isna(start) or end < start)):
        raise ValueError('invalid holdings chronology')
    if weights.empty:
        return weights.copy()
    if start is None or start not in daily_returns.index or end not in daily_returns.index:
        raise ValueError('missing close in daily returns for holdings drift')
    r = daily_returns.loc[(daily_returns.index > start) & (daily_returns.index <= end)].reindex(columns=weights.index)
    if not np.isfinite(r.to_numpy()).all():
        raise ValueError('missing daily return on held position; resolve data/delisting first')
    growth = (1.0 + r).prod()
    nav = 1.0 + float(weights @ (growth - 1.0))
    if not np.isfinite(nav) or nav <= 0:
        raise ValueError('nonpositive or invalid portfolio NAV during holdings drift')
    return weights * growth / nav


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

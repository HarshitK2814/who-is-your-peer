"""Data coverage diagnostic; no changes to any historical run."""
import json
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
p = pd.read_parquet(root / 'data/processed/panel.parquet', columns=['ret_fwd'])
missing = p.ret_fwd.isna().groupby(level='date').agg(['sum', 'count'])
out = root / 'results/rigor'
out.mkdir(exist_ok=True)
missing.to_csv(out / 'forward_return_coverage.csv')
(out / 'diagnostic.json').write_text(json.dumps({
    'status': 'exploratory data coverage, not portfolio PnL',
    'rows': len(p), 'missing_forward_returns': int(p.ret_fwd.isna().sum()),
    'policy': 'new runner fails when a nonzero holding has an unknown outcome',
    'limitations': 'coverage does not resolve survivorship, delistings or borrow availability'}, indent=2) + '\n')

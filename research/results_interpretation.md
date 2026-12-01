# Interpretation of frozen results

The historical reports [v1](results.md) and [v2](results_v2.md), their tables and figures are frozen archival artifacts; their timing and accounting have not been validated after the corrections described in the [README](../README.md). Their historical conclusions require a fresh run and reanalysis; previously observed periods remain seen.

Both reports assume exact decision-day target weights at the next trading close. Achieving those weights requires the future closing prices and portfolio NAV to size orders. This is an idealized mark, not actual fills or evidence of executability. Costs and capacity are model assumptions, not observed execution.

For current v2 capped runs, the cap includes forced exits and initial entry. Execution-day price drift can cause realized turnover to exceed a cap met at the signal close, in which case the entire run fails closed. No result is produced for that run. A successful capped run is conditional on passing this check; aborts must be disclosed when interpreting a series of runs.

Old style caches have no input provenance and are rebuilt. Fingerprints detect changed inputs, but do not establish point-in-time validity of the underlying data. Missing held returns stop paper recording and backtests; unknown delisting proceeds remain unresolved.

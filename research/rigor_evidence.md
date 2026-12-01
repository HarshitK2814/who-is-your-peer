# P1 rigor — 2026-12-01

Base master 5ef5361, initially clean. Refers to the parent workspace `.plans/2026-12-01-literature-audit.md` without upgrading its access claims.

| Source | Actual access | Method implication |
|---|---|---|
| [Gatev et al., February 2006 author manuscript](https://repec.som.yale.edu/icfpub/publications/2573.pdf) | Full PDF accessed; §§3.1–3.4 passages on delayed trades, spread costs and industry composition read. NBER PDF blocked. Not a complete-paper reading. | Next-bar fills and realistic cost sensitivity; pairs trading is contextual evidence, not P1's signal replication. |
| [MSCI Index Policies, June 2019](https://app2.msci.com/eqb/methodology/meth_docs/MSCI_Index_Policies.pdf) | Full PDF accessed; design/replicability and correction/missing-price passages read | Price treatment and history revisions need explicit policies; index carry-forward is not proof of executable liquidation. |
| Asness/Porter/Stevens; French; SEC | Access remains as recorded in literature audit (summary/documentation), no paper-reading claim | Within-peer ranks do not ensure industry-neutral weights; filing timestamps need vintage tests. |

- Fixed double spread scaling in v1/v2 runners; objective and realized spread/impact now each scale once. Multiplier 1 retains prior behavior.
- New `accounting.realised_pnl` rejects unknown outcomes on held long/short positions. Missing unheld returns contribute zero; no future-return filter selects the universe.
- Signals remain month-end t, fills t+1 close. No historical runs/preregs changed.
- `scripts/rigor_diagnostics.py` exports cached-panel coverage to `results/rigor`; this is not a delisting correction.
- Verification: workspace `.venv-rigor`, `PYTHONPATH=src;qcore/src`, `python -m pytest -q`: **44 passed**, four existing warnings (degenerate Sharpe and solver accuracy). Includes local-data v1/v2 parity, causal features, cost scaling and missing-return rejection.
- Remaining: survivorship/delisting history, filing-vintage mutation, explicit industry exposure outputs, forced-exit impact, financing/net-NAV drift and optimizer tolerance audit. No readiness/profitability claim.

- The v1 rank-IC diagnostic now uses observed outcomes only; missing outcomes are not set to zero in that diagnostic. This does not remove selection bias.
- The earlier 2× cost-stress result used the flawed objective and must be rerun before relying on it; historical files remain unchanged.

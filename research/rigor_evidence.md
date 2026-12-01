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


## Industry rigor follow-up — 2026-12-01

- Accessed the advisor report section of the [2020 N-CSR](https://www.sec.gov/Archives/edgar/data/1409957/000110465921029823/tm213573d6_ncsr.htm), the principal strategy/risk and cost sections of the [2026 497K](https://www.sec.gov/Archives/edgar/data/1409957/000140995726000023/f44872d1.htm), and the [SEC API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) on submissions and company facts. Sections inspected, not complete-document reviews. The filings are dated disclosures, not proof of current unchanged implementation.
- Signal-day cutoff corrected for weekends/holidays; financing availability now includes all present debt/equity components. Company Facts gives filed dates in this pipeline, not verified acceptance timestamps; day-after filing is a proxy. It does not incorporate earlier earnings releases. Cached panels must be rebuilt. First-reported data can have incomplete revisions and custom-tag coverage; missing optional financing components are assumed zero, not proven zero. A future component can delay a derived value instead of reconstructing an earlier partial version.
- Both runners now report original FF49 net industry exposure and unclassified gross; this is not the same as pooled-group constraints or realized beta. Forced exits enter turnover and their assumed 20 bp cost scales in stress scenarios; no exit impact model or proof of liquidity. The 2× historic outputs are invalid and have not been rerun.
- No performance was recalculated and no preregistration was edited. Historical numbers, including headline findings, require revalidation after timing and missing-outcome corrections. The past test is already seen; corrected reruns would be descriptive. Full point-in-time delisting-inclusive returns, historical industry classifications, borrow and quote data are unavailable in the present free pipeline.
- Filing-text cosine/Jaccard and nested model comparisons remain unimplemented: the current Company Facts pipeline contains financial facts, not matched full filing sections with validated parsing and acceptance timestamps. No claim of text replication or new out-of-sample evidence.

- Verification: `PYTHONPATH=src;qcore/src` and `python -m pytest -q tests qcore/tests`: 53 passed, four existing numerical/solver warnings. The parity test uses an already cached development-period panel; it does not validate historical output under the corrected timing.

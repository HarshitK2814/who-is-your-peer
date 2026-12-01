# Who Is Your Peer?

### An asset manager says in SEC filings that "sector bets do not add value over the long term". We reconstructed a five-theme peer model from free data; historical results need revalidation.

![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![Data](https://img.shields.io/badge/data-100%25%20free%20(SEC%20XBRL)-2ea44f)
![Pre-registered](https://img.shields.io/badge/hypotheses-pre--registered%20in%20git-8250df)
![Test](https://img.shields.io/badge/test%20period-locked%20in%20code-cf222e)
![Optimiser](https://img.shields.io/badge/portfolio-cvxpy%2C%20beta--neutral-0969da)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

> **TL;DR.** A quantitative equity group ranks stocks on five themes *relative to industry peers* and tells
> investors that sector bets add nothing. We approximated the composite from SEC XBRL data, split it
> into a **within-industry** book and an **industry-bet** book under four peer definitions, and simulated each
> beta-neutral with a risk model, an optimiser and assumed costs. **In the locked 2020-23 test the industry-bet
> book earned a net Sharpe of 0.68 (95% CI -0.31 to 1.67)**, positive under all four peer definitions (0.60-0.71),
> but not significant at 5% after Romano-Wolf adjustment (p = 0.085). A post-hoc audit then found the "beta-neutral"
> book had leaked a 0.19 market beta; hedging it with past data cut the Sharpe to 0.46.

![Industry bets vs stock picks](results/figures/readme_hero.png)

**Interactive explorer:** [`docs/index.html`](docs/index.html) (GitHub Pages ready) recomputes every statistic in the
browser and adds three 3D views: an industry landscape, a 1,000-stock peer map and a regime surface.

---

## Rigor update (2026-12-01)

See [interpretation of the frozen results](research/results_interpretation.md) for execution and turnover limitations.

**Historical results below are archival and not validated under the corrected timing and accounting.** Both v1 and v2 previously used holdings drifted to the next execution close when selecting the prior signal-day portfolio, introducing lookahead. V2's turnover cap also omitted forced exits and could be dropped on infeasibility. The historical weights, returns, costs, turnover, tests, conclusions, figures and explorer therefore require a fresh run and reanalysis; the direction and size of the effect are unknown. A weekend month-end could also admit filings after the signal close, and one financing feature could use a component before its filing date. Cached panels require rebuilding, and the old 2× stress is invalid. The 2020–23 period is now seen, not a fresh test.

The corrected simulation chooses targets at the signal close using holdings drifted only through that close. Trades and costs use holdings at the next trading close; the model assumes exact target weights at that close. Achieving them requires the as-yet unknown close prices and portfolio NAV to size orders; this is an idealized assumption, not actual fills or a demonstrated executable strategy. V2 includes forced exits in its decision-day turnover cap and stops if the cap is infeasible or actual execution turnover exceeds it, including on initial entry. Execution-day price drift can breach the cap even when the decision-day solution satisfies it; the entire run aborts rather than producing capped results. Missing held-name daily returns also stop the run. Weights drift on gross returns without deducting prior costs or borrow from NAV. These are research assumptions, not verified execution. The preregistrations remain sealed; corrected reruns are not new preregistered tests.

**No historical results have been rerun under the corrected accounting.** The 2Ã— cost
stress used the old objective, which scaled the spread twice; its reported Sharpe is historical and
is not a validated result of the corrected stress. At multiplier 1 the objective is unchanged.
The old runners also treated missing forward returns as zero, including for held securities. The
new runners fail on a missing or non-finite return for any nonzero holding; missing outcomes for
unheld securities do not affect PnL. The v1 rank-IC diagnostic now excludes missing outcomes rather
than treating them as zero. It can still be affected by selection into observed outcomes.

The spread and volatility inputs to both optimizers now scale once with the cost multiplier, so
both spread and square-root impact in the objective match the multiplier applied to realized trading
cost. The separate forced-exit charge is 20 bp times the cost multiplier; it remains a flat assumption with no impact estimate. The current diagnostic
covers the cached panel: 580,660 rows and 4,489 missing forward returns; this is all panel rows,
not the count of missing held positions or delistings. Of these, 4,455 are in the final
cached signal month (August 2026), whose next-month outcomes are unavailable in this panel;
the remaining 34 occur earlier. Reproduce it with
`python scripts/rigor_diagnostics.py`; see [`results/rigor/`](results/rigor/) and
[`research/rigor_evidence.md`](research/rigor_evidence.md). This check does not calculate PnL.

**Seen data and independence.** V1 development and validation (2012â€“2019) were examined before its
freeze; the 2020â€“2023 test was computed after that freeze but has since been seen. The v1 recent
results through 2026-07 were also seen. V2 explicitly treats 2012â€“2019 as design data and
2020â€“2026-07 as seen and descriptive; only prospective tracking from the November 2026 signal was
identified as unseen at the v2 freeze. A frozen protocol does not make an already observed period
fresh evidence for subsequent changes. No new out-of-sample performance is claimed here.

**Timing and limitations.** Features use information through the last trading day of month t;
filings are usable on the calendar day after the filed date and must be available by the actual signal trading day. The API filed date is a proxy, not an independently verified acceptance timestamp or earlier earnings release. The idealized target-weight mark is the close of the
first trading day after month-end, and returns run to the corresponding next-month close. The
look-ahead tests cover selected transformations, not every data vintage or execution assumption.
The price universe excludes many delisted firms; missing-return rejection cannot recover delisting
proceeds or correct survivorship. Static classifications may not represent historical industries.
Turnover now includes forced exits; their flat cost still omits impact. Portfolio
weights drift using gross PnL rather than net NAV, and the monthly risk-free and borrow conventions
are approximations. Borrow availability, recalls, fees and execution capacity are assumed, not
observed; optimizer tolerances and fallback behavior need further audit. Industry-relative scores
do not guarantee industry-neutral positions. These limits affect the historical results too.

**Method context.** [Gatev, Goetzmann and Rouwenhorst](https://repec.som.yale.edu/icfpub/publications/2573.pdf)
examine delayed trading and transaction costs in pairs trading; that is context, not a replication
of this stock-selection strategy. The [SEC's EDGAR API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
explains the changing XBRL data sources; the availability convention is not itself proof of a
point-in-time vintage. [MSCI's index policies](https://app2.msci.com/eqb/methodology/meth_docs/MSCI_Index_Policies.pdf)
discuss price and index maintenance policies, which do not establish an executable delisting price.
See the evidence note for which source passages were actually read.


## Current reconstruction and boundaries

The [2020 N-CSR advisor report](https://www.sec.gov/Archives/edgar/data/1409957/000110465921029823/tm213573d6_ncsr.htm) states five themes—growth, quality, management decisions, sentiment and valuation—industry-relative selection, long high/short low, and an aim of sector neutrality **at that time**. The [April 2026 summary prospectus](https://www.sec.gov/Archives/edgar/data/1409957/000140995726000023/f44872d1.htm) defines neutrality in terms of general market risk, describes peer-relative growth and valuation, and permits industry emphasis. Neither discloses our formulas, weights, optimizer, borrow assumptions or trading rules. The 2020 aim is not a current sector-neutral mandate; beta-only and industry-neutral books are separate research variants. The industry-neutral constraint uses pooled peer labels, not a literal disclosed sector classification.

Our implementation ranks 15 proxies within peers and averages available theme scores; it is a reconstruction. It uses month-end signal close and the next trading day's close as an idealized exact target-weight mark, with a 63-day spread proxy, square-root impact, 25 bp/year flat short borrow, $100m NAV and 5% ADV position cap in the base config. Exit cost is assumed 20 bp per dollar traded, scaled with the stress multiplier. Borrow availability, recalls, financing, market impact at exits and true capacity are not observed. Assumed close fills are not executable quotes. Long and short portfolio returns are simulations, not real-money results.

V1 development is 2012-01–2016-12, validation 2017-01–2019-12, historical test 2020-01–2023-12, and recent 2024-01 onward. V2 design is 2012-01–2019-12, seen periods are 2020-01–2026-10, and its prospective forward starts 2026-11. All previously run periods are seen. Frozen preregistrations and output files remain unchanged; implementation corrections are not a newly preregistered test.

Style cache reuse now requires matching fingerprints of the panel, returns, market factor, calendar, classifications, configuration and relevant code; legacy caches rebuild. This does not validate the panel's historical data quality. A rebuilt panel is required to apply timing changes: old cached data do not update themselves. SEC Company Facts is a current aggregation, not a complete historical snapshot: original acceptance times, corrections, custom tags, early earnings releases, historical classifications, delisting-inclusive returns and borrow are not fully supplied by this pipeline. First-reported values and a one-calendar-day delay are conservative conventions, not proof of a true data vintage. A missing held return now fails the run; it cannot repair missing delisting proceeds or survivorship. New return output reports FF49 net absolute sum, maximum absolute industry net weight, and unclassified gross exposure; these are ex-ante positions, not realized factor exposures. See [rigor evidence](research/rigor_evidence.md) for source access and outstanding work.

## 1. The research: what the filings say

| Filing | Quote (verbatim) |
|---|---|
| N-CSR, filed 2021-03-01 | the model evaluates stocks on growth, quality, management decisions, sentiment and valuation, **relative to industry peers**, and *"sector bets do not add value over the long term"* |
| 497K, 2026 | defines market neutrality in terms of general market risk (beta); it may emphasize industries |

Every quote, accession number and what we take from it: [`research/institutional_methodology.md`](research/institutional_methodology.md).

## 2. The gap

| What is missing | Why it matters |
|---|---|
| **The claim has never been tested in the open.** It is a stated belief in a regulatory filing. | It drives a real design choice: rank within industries, ignore industry tilts. |
| **"Peer" is undefined.** SIC codes, Fama-French 12 or 49 industries and statistical return clusters can disagree sharply: 44% of our return clusters have no sector with a 60% majority. | If the answer depends on the peer definition, so does the model. |
| **Point-in-time fundamentals cost money.** Compustat/CRSP are standard; free SEC XBRL data is messy (YTD reporting, restatements, share-count scale errors). | Without exact filing dates, every fundamental backtest leaks the future. |
| **Neutrality is constrained, rarely verified.** Optimisers impose beta = 0 with estimated betas. | A book can be neutral on paper and not in reality. |

## 3. Our solution

```mermaid
flowchart LR
    A["SEC filings<br/>5 themes, peer-relative"] --> B["SEC XBRL bulk data<br/>as-first-reported, filed + 1 day"]
    B --> C["15 characteristics<br/>YTD -> quarter -> TTM"]
    C --> D["Peer scores<br/>FF12 / FF49 / SIC3 / return clusters"]
    D --> E["S = W + B<br/>within-industry + industry-bet"]
    E --> F["cvxpy optimiser<br/>beta = 0, PCA risk, impact costs"]
    F --> G["Pre-register in git<br/>prereg: freeze"]
    G --> H["Locked test 2020-23<br/>HAC, Romano-Wolf, spanning"]
```

| Step | What we did |
|---|---|
| Point-in-time data | as-first-reported XBRL values available from filing date + 1; YTD flows differenced to quarters; Ã—1000 share-scale errors detected and fixed |
| Signals | rank-Gaussian scores within peers for 15 characteristics in 5 themes; composite split exactly into within (W) and between (B) parts |
| Peers | Fama-French 12 and 49, SIC 3-digit, and Ward clusters on residual returns refitted each December |
| Portfolio | beta-neutral long/short, gross â‰¤ 200%, 1% name cap, ADV cap, spread + square-root impact, 25 bp borrow, $100M NAV |
| Inference | HAC Sharpe-difference tests, Romano-Wolf step-down, Holm, FF5+UMD spanning regressions, deflated Sharpe |

## 4. Results (locked test 2020-23, 48 months, net of costs)

| | Hypothesis | Result | Verdict |
|---|---|---|---|
| **H1** | Industry bets earn a positive premium (against the filing) | B_FF49 Sharpe **0.68** [-0.31, 1.67]; Romano-Wolf p = 0.085 (0.080-0.109 across schemes) | Filing's claim not contradicted at 5%; point estimate positive |
| **H2** | The peer definition matters | SIC3 - FF49 = -0.23 (Holm p 0.14); clusters - FF49 = +0.10 (p 0.60) | Not detected |
| **H3** | Explicit industry neutrality matters | +0.01 (p 0.96) | Not detected |

![Peer definitions](results/figures/readme_peers.png)

* **Historical sensitivity:** test Sharpe 0.63-0.70 across 2Ã— costs, a top-500 universe and a no-momentum composite (the 2Ã— cost objective had the scaling bug described above); in the top 500
  it is significant (p = 0.004), labelled as a robustness check, not the primary test.
* **Turn-taking:** industry bets won in 2020-23, stock picking within industries won in 2024-26 (-0.35 for B).
* **The full composite has no reliable net alpha over 2012-26** (Sharpe â‰ˆ 0): a value-tilted multi-factor that lost
  in the 2017-19 value drawdown.

## 5. What we learned (including post-hoc audits, labelled as such)

1. **Neutral on paper is not neutral.** The beta-neutral book had a realised market beta of 0.19 (t 3.9): about a
   third of its 2020-23 return was leaked market exposure. A past-data hedge cuts its Sharpe from 0.68 to 0.46; in the
   top 500 there is no leak and the premium survives (0.68).
2. **It is not industry momentum.** Spanning on a Moskowitz-Grinblatt industry-momentum factor leaves the alpha.
3. **Sentiment drives it.** Industry-level earnings surprises and momentum, plus management decisions in 2020-23;
   industry-level quality is a drag, and the leaked beta sits in the valuation theme.

![Post-hoc industry momentum check](results/figures/posthoc_industry_momentum.png)

## 6. How we kept it honest

* Hypotheses frozen in git (commit `prereg: freeze`, hash `3838565b5aca`) **before** the test period was computed;
  `qcore.splits.guard` refuses to load test months without the hash.
* Every run, including the data bugs found and fixed, is in [`research/experiment_log.md`](research/experiment_log.md).
* Look-ahead shift test, point-in-time tests, scoring and statistics tests in `tests/`.
* **Survivorship is measured, not ignored:** free prices cover currently listed firms only; coverage of the large
  firms listed at the time was 54% (2012), 82% (2020), 93% (2023). Survivorship can bias results; its direction and effect on comparisons are not established.
  The books share the same selected universe, which does not remove the bias.

## 7. Reproduce

```bash
pip install -e ./qcore -e .
echo "SEC_USER_AGENT=Your Name your@email" > .env     # SEC fair-access policy
python scripts/run.py download                        # ~3 GB SEC bulk + Yahoo + Ken French (free)
python scripts/run.py build
python scripts/run.py calibrate
python scripts/run.py backtest --period development,validation --tag devval
export PREREG_HASH=$(python -c "from qcore.splits import file_hash; print(file_hash('research/preregistration.md'))")
python scripts/run.py backtest --period development,validation,test,recent --tag full_main
python scripts/readme_figures.py
pytest -q
```

## 8. Repository map

```
src/peerrel/data/        SEC/Yahoo/French downloads, XBRL parsing (as-first-reported), company metadata
src/peerrel/features/    point-in-time fundamentals, monthly panel
src/peerrel/signals/     peer groups, rank-Gaussian scores, themes, composite, within/between split
src/peerrel/risk.py      252-day beta + PCA risk model
src/peerrel/portfolio.py cvxpy beta-neutral optimiser with spread + sqrt-impact costs
src/peerrel/backtest.py  monthly walk-forward engine (signal at month-end close, trade next close)
src/peerrel/stats.py     HAC Sharpe tests, Romano-Wolf, spanning, deflated Sharpe
research/                methodology, pre-registration, experiment log, results, robustness, post-hoc, paper.md
docs/                    interactive explorer with 3D views (GitHub Pages)
paper_trading/           monthly simulated-live portfolios (not real money)
```

**Limitations** ([full list](research/limitations.md)): survivorship (measured above); current SIC codes; modelled
costs; theme variables are our reconstruction; nothing here describes the manager's fund performance.

**Sources:** N-CSR acc. 0001104659-21-029823 Â· 497K acc. 0001409957-26-000023 Â· N-CSR acc. 0001104659-19-068932.
Literature: [`research/literature_review.md`](research/literature_review.md).

*Research artifact, not investment advice.*

## 9. v2: industry-grade upgrade (pre-registered 2026-11-09)

v1 stays sealed. v2 adds what a buy-side desk would ask for, tested against a second frozen pre-registration
([`research/preregistration_v2.md`](research/preregistration_v2.md), hash `b83921d49b3c`). Evidence and decisions:
[`research/evidence_v2.md`](research/evidence_v2.md). Every number: [`research/results_v2.md`](research/results_v2.md),
generated from `results/v2/` files by `scripts/v2/make_results_v2.py`.

```mermaid
flowchart LR
    E["Evidence file<br/>peers, Barra-style models, borrow, turnover"] --> P["Pre-registration v2<br/>frozen first"]
    P --> M["Style risk model<br/>FF49 + 8 styles from free data"]
    M --> O["Optimiser v2<br/>style/industry neutral, turnover cap, tiered borrow"]
    O --> T["H1-H4 + borrow, capacity, SHAP"]
    T --> F["Forward paper tracking<br/>from 2026-11 (only unseen data)"]
```

**Timing.** Signal at month-end close t; assume exact target weights at the next trading close, hold one month. This requires future close prices and NAV and is not an actual fill. **Costs on every number:** $100M NAV,
half-spread + square-root impact, 20 bp forced exits, borrow 25/50/150 bp/yr by market-cap rank (assumption, swept 25-400 bp),
excess over T-bills. **Evidence labels:** the 2012-2019 design period has 96 signals and is not out-of-sample for the v1 signal;
2020-2026 is the *seen period (v1 reported it)*; only the forward test is unseen.

| Hypothesis (design period 2012-2019) | Result | Verdict |
|---|---|---|
| H1 industry+style-neutral composite has positive net return | Sharpe -0.43 [-1.19, 0.31], Romano-Wolf p 0.91 | **Not supported** |
| H2 Barra-like style model forecasts risk better than the PCA-10 model | QLIKE gap 0.15, 95% CI [-0.05, 0.46] | **Not supported** (positive but not detectable) |
| H3 a 10% turnover cap raises net Sharpe | Sharpe -0.14 vs uncapped, p 0.19; cost 34 vs 50 bp/yr | **Not supported** (cheaper, not better) |
| H4 v1 books not overfit (PBO < 0.5, DSR > 0.90) | PBO 0.36, DSR of C_FF49 0.009 | **Not supported** (all books weak in-sample) |

Lessons, stated plainly: the v1 composite earned no reliable net return in 2012-2019 (Sharpe -0.49, CI spans zero); removing
its style and industry exposure did not change that. The unconstrained book carries large exposure to profitability and
leverage (the style model puts about 61% of its ex-ante variance in style factors); the neutral books drive that to about 4%
with no measurable gain or loss in return. Borrow cost matters: in the seen period the book's breakeven flat fee is a few hundred
bp. Capacity is cost-limited well before it is ADV-limited. Not done: text-based (Hoberg-Phillips) peers, any CRSP replication.
Optimiser cross-checked against skfolio MeanRisk (weight correlation above 0.99999 on sampled months).

Reproduce v2 (needs the v1 data under `data/`):

```bash
pip install -e ./qcore -e ".[dev,v2]"
python scripts/v2/build_style.py && python scripts/v2/run_books.py
for s in h1_neutral h2_riskmodel h3_turnover overfit_audit borrow_capacity shap_signal skfolio_check; do python scripts/v2/$s.py; done
python scripts/v2/make_results_v2.py
python scripts/v2/forward.py          # monthly, from the 2026-11 signal; commit results/v2/forward/ at once
pytest -q
```

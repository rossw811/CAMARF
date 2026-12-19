# Claims registry

Every claim this project makes in a paper or summary is registered here BEFORE it is cited. A claim is citable only
when its status is **REPLICATED** on the current data. Anyone may attack any entry — see
`.github/ISSUE_TEMPLATE/find_a_hole.md`; every report is verified, then fixed or disclosed, and the outcome is logged
under the entry and in the errata (docs/archive/audits/CODE_REVIEW_2026-09-26.md, docs/archive/audits/INCONSISTENCY_SWEEP_2026-09-27.md).

**Fields:** claim · hypothesis / falsification test (what result would refute it) · data & universe snapshot ·
exact parameters · how to reproduce (script, command, output path) · lineage seed or commit · status · history ·
**market-structure reading** (what about market structure would make the claim fail; Ross 2026-10-20).
**Statuses:** REGISTERED (stated, not yet re-derived on current data) · REPLICATED (re-derived on current data by
the reproduce command, numbers below) · CORRECTED (re-derivation changed the claim; old and new kept) ·
WITHDRAWN (refuted or unsupportable) · PENDING-DATA (waits on a data fix or run in progress).
**Data note for outside reviewers:** CRSP / Compustat / TAQ licences forbid redistributing the data. The code,
queries, lineage manifests and derived statistics are public; replication needs your own WRDS access. Claims on
free data (yfinance, FRED, CFTC, Binance) are fully reproducible without it.

---

## Every cited claim: status table (2026-10-07, plan W4.3 / S20)

`docs/claims_table.csv` (built by `scripts/build_claims_table.py`, check `debug/_verify_build_claims_table.py`) lists
every claim row of the section-by-section scrutiny (`docs/archive/audits/PAPER_SCRUTINY_2026-09-27.md`, sections 2-3) with a status:

| Scrutiny verdict | Registry status | Meaning |
|---|---|---|
| WITHDRAW | WITHDRAWN | rests on a confirmed defect; not citable. Plan S34 may move a thesis-central claim back to fix-and-re-derive |
| REPLACE | CORRECTED | a committed corrected value exists (CR-1..CR-7); cite it with its stated scope |
| STANDS / QUALIFY / UNVERIFIED | REGISTERED | stated, not yet re-derived on current data -- nothing is REPLICATED until it is |

Counts (455 claim rows; 2026-10-07 build): PAPER.md 313 = 107 WITHDRAWN, 11 CORRECTED, 195 REGISTERED;
PAPER_MAGNITUDE.md 142 = 52 WITHDRAWN, 0 CORRECTED, 90 REGISTERED. **Current counts:** run `python scripts/build_claims_table.py` (prints them); not hand-copied here, so they
cannot go stale.
455 (the summary was not updated as rows were added) -- the table counts are the ones used here.
Since the scrutiny (2026-09-27) more defects were confirmed (2026-10-07 bug recheck, docs/bug_recheck/): e.g. S5 (the
Reality Check p-values), S6 (the Gold/Silver/Bronze tiers), the engine-level dollar P&L gap and A5/A7/A8 (the
coint-fraction override). REGISTERED rows that cite those results move to WITHDRAWN when the paper is redrafted.
The C-entries below are claims re-derived one by one on current data.

## C-001 — Full-sample cointegration can be stale: NTRS/STT
- **Claim:** Northern Trust / State Street pass a full-sample Engle-Granger test with p = 0.000046 over 10,098
  overlapping trading days (1985-12-03 to 2025-12-31), but fail the identical test on the last five years
  (p = 0.561, 1,256 days). A full-sample screen cannot tell a deployment whether the relationship is current.
- **2026-10-19 (claims evaluation, D13):** current rules give last-5y p = 0.599 (10,097 d); at the full-sample effect the
  5-year test has power 0.18 (Gaussian) / 0.34 (real blocks) and P(p >= 0.599) = 0.07 / 0.20 -- weak evidence either
  way. The claim stands as 'cannot vouch for the present', not 'has broken'. Controls: XOM/CVX shows the pattern
  (0.0415 / 0.3769); JPM/BAC (0.8955), KO/PEP (0.1124), SHW/UNP (0.0606) detect no full-sample effect, so they are
  not controls for losing one.
- **Falsification:** the full-sample p ≥ 0.05, or the recent-window p < 0.05, on the same data and test.
- **Data:** CRSP daily `close_total_return` (WRDS cache, labels verified against the CIZ v2 security master after
  the D17 relabel: NTRS = permno 58246, STT = permno 72726). Controls: XOM/CVX, JPM/BAC, KO/PEP, SHW/UNP.
- **Parameters:** `analysis._eg_worker` (production; both legs aligned on common dates, longest gap-free run),
  constant trend, autolag AIC; recent window = last 5 calendar years.
- **Reproduce:** `python research/durability_vs_currency_wrds.py` → `output/research/durability_vs_currency_wrds.parquet`.
- **Status:** **CORRECTED → REPLICATED (2026-10-02).** p-values reproduce exactly. The previously stated sample
  ("13,373 daily obs since 1972", PAPER.md:130-137) was wrong: the script counted calendar rows, including the years
  before either stock has a price. Fixed in the script (commit in this registry's history); JPM/BAC was likewise
  overstated (11,741 days from 1979, not 13,373 from 1972). Caveat that travels with the claim: the recent window
  has ~8× fewer observations, so part of the gap may be power (P-075 / R8.12) — the universe-wide deep dive
  (docs/archive/audits/SCRUTINY_WHAT_HELD_UP_2026-09-28.md #1) is designed to separate the two.
- **Controls (same run):** XOM/CVX 0.082 / 0.482 (26,301 d); JPM/BAC 0.935 / 0.881 (11,741 d); KO/PEP 0.105 / 0.963
  (26,301 d); SHW/UNP 0.061 / 0.054 (14,238 d).

- **Re-derivation 2026-10-10 (S34, central): CORRECTED.** `python research/rederive_durability_claims.py` →
  `output/research/rederive_durability_claims.parquet`, two arms on the same CRSP files. *as_published* (A-on-B only,
  `max_lag=None` → statsmodels picks the lag, ~48 at n≈26k, by AIC; no-trade days kept) reproduces every number above
  exactly. *current_rules* = the test discovery actually runs: S35 no-trade mask, max p over both directions,
  `max_lag = Config.ANALYSIS.EG_MAX_LAG = 10`. Full p / last-5y p:
  NTRS/STT 0.000039 / 0.599 (10,097 d) -- **claim holds**; the recent p is 0.599 (the B-on-A direction), not 0.561.
  XOM/CVX **0.041** / 0.377 (26,291 d) -- **now shows the NTRS/STT pattern**, so "none of the negative controls show
  the pattern" (PAPER.md §4.2) is false under the production test. JPM/BAC 0.895 / 0.881. KO/PEP 0.112 / 0.963
  (24,671 d). SHW/UNP 0.061 / 0.054 (directions: UNP-on-SHW 0.044 / 0.003 -- the published one-direction reading
  depended on leg order). Also corrected: §4.2 says the demo used production `_eg_worker` "unmodified: same test";
  the parameters were not production's (lag, direction). Caveat (independent review): "since 1985-12-03" is when the
  WRDS cache has prices for both legs; NTRS and STT have positive volume from 1982-11-01 with no price on 772 / 413
  days -- not checked against WRDS whether CRSP has returns for those days. "50+ years" in the NTRS/STT paragraph
  (PAPER.md §4.2) should read ~40. Checked by an independent adversarial review (2026-10-10), which found the lag
  error in the first version of the re-derivation script; fixed and re-run.
- **Market-structure reading:** fails if the recent-window loss of cointegration is a structural change in the two custody banks' businesses (an economic break the market priced), not test staleness; and at power 0.18-0.34 the last-5-years p = 0.599 cannot separate the two.

## C-002 — Calendar-padding artifact in rolling z-scores
- **Claim:** a z-score over a window padded with calendar (non-trading) rows is bounded by (n−1)/√n
  (= 15.81 at n = 252), producing spurious extreme z at the market open.
- **Falsification:** a counterexample exceeding the bound, or the bound not being attained by the construction.
- **Reproduce:** `python debug/_verify_calendar_padding_bound.py` (3/3, 2026-10-05).
- **Status:** analytic part **REPLICATED (2026-10-05)**: attained exactly by n-1 equal values whatever the move size
  (15.8115 at n = 252; pandas rolling z reproduces it) and never exceeded over 200,000 random windows. It is
  **Samuelson's inequality** (Samuelson 1968, "How deviant can you be?", JASA 63) for the sample standard deviation
  (ddof = 1) -- cite it as such, not as a new result; the contribution is the padding mechanism that attains it.
  The empirical "4 of 32 examples |z| > 10" (PAPER.md:803-812) is still REGISTERED: re-derive on current intraday data.
- **Market-structure reading:** fails if none for the bound itself (arithmetic); its relevance needs calendar mismatch in production paths (legs on exchanges with different holidays), which the common-calendar alignment may already remove.

## C-003 — Purged ML predicts z-convergence, not profitability
- **Claim:** with purged + 1%-embargoed CV, AUC ≈ 0.61 (RF 0.6085 [0.600, 0.616]) for z-convergence after a
  |z| = 1.5 crossing (74,732 events / 1,301 pairs); AUC 0.47-0.54 for the strategy's own trades' dollar profit.
- **Falsification:** purged AUC ≤ 0.5 within its CI on the convergence label.
- **Reproduce:** `python research/ml_model_comparison_purged.py` → `output/research/ml_model_comparison_purged.parquet`
  (+ `_trials.json`).
- **Status:** PENDING-DATA — computed before the D13-D19 data fixes (labels, identities, FX, total return).
- **Re-derived 2026-10-20 (N10; REGISTERED pending review, CORRECTED value).** `research/ml_model_comparison_purged.py`
  on the fixed chain: ml.build(pit_safe=True) on the k2 PIT pool, 21,695 events (109 dropped by the sealed holdout),
  positive (converged) rate 0.616; purged + 1% embargo split (R2.3 now also in ml.py): train 11,768 / val 2,654 / test
  3,766, test boundary 2016-06-03 (test ends 2025-12-31). Test AUC [bootstrap 95% CI]: random forest 0.587 [0.572,
  0.603], XGBoost 0.576 [0.562, 0.591], logistic L2 0.575 [0.559, 0.590], kNN 0.584, LightGBM 0.571, SVM 0.567, MLP 0.555.
  The claim's shape holds (above-chance prediction of z-convergence; profitability not addressed); the value is lower
  than the pre-fix 0.61. Log logs/ml_n10_20261020.log (CachyOS).
  Re-derive on the re-run pools.
- **Market-structure reading:** fails if the AUC comes from mechanical convergence -- stale or nonsynchronous prices in thin legs, bid-ask bounce at intraday bars -- rather than information; that would make 'predicts convergence' an artifact of quoting, not of the pairs.

## C-004 — The engine executes its rules; the rules are defective
- **Claim:** 0 rule violations in 101,700 trades; 54-68% of entries at or past the stop; 32-40% stopped after a
  favourable move; 19-38% re-entry within one bar of a stop.
- **Reproduce:** `python research/strategy_rule_invariants.py` → `output/research/strategy_rule_invariants.parquet`
  (reads `output/backtest/trades_layer1*storm_*gate_pairsoverride.parquet`).
- **Status:** PENDING-DATA (pre-fix pools); the invariant code (`research/strategy_rule_invariants.py`) is unchanged.
- **Market-structure reading:** fails if entries at or past the stop are caused by price discreteness (overnight gaps, opening jumps, limit moves) that any stop rule faces, so the defect is the market's, not the rules'.

## C-005 — Entry clustering
- **Claim:** entries per business day are negative binomial (mean 1.90, variance 5.15), so iid nulls are misspecified.
- **Reproduce:** `python research/distribution_fits.py` → `output/research/distribution_fits.parquet` (default trades
  `output/backtest/trades_layer1_storm_momgate_pairsoverride.parquet`).
- **Status:** PENDING-DATA (pre-fix pools). Basis for the planned Hawkes null.
- **Market-structure reading:** fails if the clustering is a common market-wide volatility shock hitting every spread at once; if conditioning on market volatility removes it, a volatility-conditioned iid null suffices and the Hawkes null is unneeded.

## C-006 — Pre-registered strategy search: no robust signal (first pass)
- **Claim:** no configuration met the pre-registered criterion (holdout > 0, DSR ≥ 0.95, PBO < 0.20 in all four
  splits) in either pool.
- **Reproduce:** `python research/strategy_search.py run` then `python research/strategy_search.py eval` →
  `output/research/strategy_search/` (pools `output/research/purity_pairs_pit_k{1,2}_clean.parquet`).
- **Status:** REGISTERED for the first pass only (docs/PREREGISTRATION_STRATEGY_SEARCH_2026-09-27.md). The second
  pass (Amendment 3) ran 2026-10-14: 0 of 8 cells passed (holdout Sharpes k=1 -0.48/-0.14/+0.50/-0.15, k=2
  +0.08/+0.91/+0.33/+0.71). Independent review: verdict held, "k = 2 is a lead" overstated (98 of 216 configs
  positive in all splits; nested holdouts; SPY/VOO in the k = 2 pool; clustered pool). That pass is SUPERSEDED by
  BUG-D118 (Compustat Global price breaks; 29% of the k = 2 pool affected) and is being re-run under Amendment 4
  (committed 27b7d4a7 before any result). Disclosed evaluation deviations (kept for comparability): the DSR uses the
  selected configuration's unconstrained development Sharpe, and Var[SR] is over 216 trials while N = 432.
- **Amendment 4 result (2026-10-20, sealed; REGISTERED pending independent review).** Re-run chain on the fixed code
  (PIT pools, PIT spread fix 89ececc4, strict engine; HEAD bae863a9 for the run, eval re-run on 6b7f7d0a). Pools: k1 416
  clean pairs (411 1D + 5 1h), k2 48 (1D); 216 configurations x 2 pools x 4 splits = 1,728 trials (N = 432 per split).
  The first eval used trades to 2026-08-11 (Compustat Global runs past CRSP's end; the 2026-01-01 seal was never
  enforced -- ERRATA); it is kept as superseded (`output/research/strategy_search/_SUPERSEDED_unsealed_20261020/`) and
  the eval was re-run with every trade exiting on/after 2026-01-01 dropped (`strategy_search.seal_trades`). **Result: no
  selection passes in either pool.** Dev-selected configuration per split (holdout capital-sim Sharpe / DSR / PBO):
  k1 0.5 -0.353 / 0.000 / 0.60; 0.6 +0.428 / 0.011 / 0.52; 0.7 -0.015 / 0.034 / 0.28; 0.8 -0.135 / 0.000 / 0.17;
  k2 0.5 +0.284 / 0.000 / 0.31; 0.6 +0.314 / 0.000 / 0.92; 0.7 +0.436 / 0.069 / 0.84; 0.8 +0.438 / 0.215 / 0.64.
  Reported regardless (not significant): 80.3% of all 1,728 trials have a positive holdout Sharpe (median 0.303, best
  1.036 = k1 0.7 e2.0_legacy45_rearm0_x0.5_mh1_momentum, post hoc); k2 89-97% positive in every split, k1 58-74%. **Independent review (2026-10-21) --
  verdict QUALIFY, the "pool-level effect" reading REFUTED:** k2's near-universal positivity is one Compustat Global pair
  (GVKEY010137_01W / GVKEY015736_01W), mostly one trade carried through an 810-day hole in leg B's prices (no valid
  close_total_return 2023-09-29 -> 2025-12-17; total return 175.88 -> 11.56) and booked at exit_reason `data_gap` for
  +$21,958 per $10k (e2.5_legacy45_rearm1_x0.5_mh3_none; re-checked by hand). Without the top 5 pairs the share of k2
  configurations with a positive summed holdout falls from 84.3% to 1.4% (split 0.8) and from 96.3% to 10.2% (split 0.5);
  k1 82.4% -> 65.7%. Holdout P&L is NEGATIVELY correlated with the market (k2 -0.09 to -0.14; k1 split 0.8 -0.38); costs
  are applied ($0.005/share + 5 bps per side). Straddling trades dropped by the seal do not change the reading
  (marked at 2025-12-31 and added back: k2 positive shares 0.968/0.977/0.935/0.880). Two defects behind it (BUG-D119,
  BUG-D120, ERRATA): trades booked across multi-year price holes, and pool MEMBERSHIP set by a whole-history BH cutoff
  (only the eligibility DATE is point-in-time). The verdict "no robust signal" stands; both defects inflate, not hide. Output `output/research/strategy_search/{summary,all_trials}.parquet` (CachyOS, 2026-10-20 21:54).
- **Amendment 5 result (2026-10-23, CachyOS chain `debug/_tmp_chain_a5_20261021.sh`; code range 4496aa2c..e0bb7f9f --
  CachyOS fast-forwarded during discovery, only data_wrds.resolve_symbol_canonicalization gained an optional path;
  REVIEWED 2026-10-24: verdict HOLDS, descriptions corrected below).** Fixes: BUG-D119 unrealizable trades excluded and counted (holes
  in each market's trading days), BUG-D118 rule on consecutive valid prices (15,082 labels re-segmented), BUG-D120 pool
  = the point-in-time-eligible set, sealed holdout at the data layer. Pools: k1 759 clean pairs (753 1D + 6 1h; arms
  547 US-US gated / 153 international / 53 mixed / 6 intraday), k2 64 (1D; 43 / 15 / 6). 432 fresh backtests.
  **Result: no robust signal in either pool; 0 of 8 cells pass.** Holdout capital-sim Sharpe / DSR / PBO of the
  dev-selected configuration: k1 0.5 -0.326 / 0.000 / 0.46; 0.6 -0.228 / 0.000 / 0.65; 0.7 +0.047 / 0.006 / 0.61;
  0.8 -0.668 / 0.000 / 0.04; k2 0.5 +0.076 / 0.004 / 0.37; 0.6 -0.110 / 0.031 / 0.84; 0.7 +0.300 / 0.125 / 0.83;
  0.8 +0.546 / 0.327 / 0.78. Positive-holdout share of trials: k1 53.0% (median +0.04), k2 63.5% (median +0.09);
  Amendment 4: k1 66.9%, k2 93.75%. The k2 drop happened on the SAME pairs (46 pairs common to both pools: 63.5%
  positive; the 18 new pairs 73%) -- consistent with the BUG-D119 trade's removal plus the data/calendar changes, not
  separated. Trades dropped by the P&L basis: 0 in both pools (all 432 dropped logs empty) -- real: the reviewer read all
  483 1D legs' raw files, every hole > 5 trading days ends before its pair's eligible_from, and no trade exits at
  `data_gap`; the drop logging itself was exercised only by the synthetic test. The BUG-D119 pair now trades on the
  pre-hole segment (`GVKEY010137_01W / GVKEY015736_01W_seg2`, 2004-02-19 .. 2023-09-29): the 2023 -> 2025-12-17 trade
  cannot exist. Seal: every 1D eligibility and trade before 2026; 5 of the 6 1h pairs become eligible 2026-08-31
  (intraday seal 2026-10-21) and contribute no evaluated trade (the 1h arm is effectively CMS/PPL). **Disclosed
  properties of the pre-registered pool rule ("k rejections at some month-end", never removed):** (a) the pool forms in
  a burst -- 474 of 759 k1 pairs become eligible in 2018 (H2 2018 windows add many tiny p-values and loosen the as-of BH
  cutoff from 2.0e-5 to 5.9e-5), so splits 0.5/0.6 are developed on ~120-170 pre-2018 pairs; seven pairs become
  eligible after a leg's data ended (never trade); (b) pairs stay after they stop being confirmed -- under the 2025-12
  family 338 of 759 k1 pairs have zero rejected windows and 36 of 64 k2 pairs fewer than 2 -- and with ~260 monthly looks
  the pool's FDR is not 5%. Both dilute: read the verdict as "no signal under this pool rule". Every cell fails DSR >=
  0.95 (max 0.327); k1 0.8 alone passes PBO (0.037) with a holdout of -0.67. Amendment 4 outputs kept in
  `output/research/_superseded_a4_20261020/`.
- **Amendment 6 result (sensitivity arm, 2026-10-25, CachyOS `debug/_tmp_chain_a6_20261025.sh`, code 8b44e622;
  REVIEWED 2026-10-25: claim HOLDS, reading QUALIFIED as below).** Same pairs, cleaning, spreads, grid, splits and criterion as Amendment 5;
  membership re-decided monthly (a pair may open trades only in the month after a month-end at which >= k of its windows
  are rejected under the as-of BH family). 432 fresh backtests (216 per pool, guard passed). **Result: 0 of 8 cells
  pass.** Holdout capital-sim Sharpe / DSR / DSR at N = 864 / PBO of the dev-selected configuration: k1 0.5 +0.120 /
  0.000 / 0.000 / 0.39; 0.6 +0.031 / 0.001 / 0.000 / 0.59; 0.7 +0.031 / 0.015 / 0.011 / 0.54; 0.8 -0.090 / 0.000 /
  0.000 / 0.05; k2 0.5 +0.222 / 0.001 / 0.000 / 0.52; 0.6 +0.534 / 0.003 / 0.002 / 0.85; 0.7 +0.481 / 0.005 / 0.003 /
  0.89; 0.8 -0.042 / 0.071 / 0.054 / 0.80. Reported regardless (not a test; trials are strongly dependent):
  positive-holdout share of trials k1 81.0 / 70.4 / 65.3 / 63.9% by split (Amendment 5: 60.2 / 48.6 / 52.3 / 50.9%),
  k2 68.5 / 71.8 / 75.9 / 43.1% (Amendment 5: 73.6 / 59.3 / 66.7 / 54.6%); overall 67.5% of 1,728 (Amendment 5:
  58.3%; 1,166 vs 1,007 trials). **Review reading:** (i) a k1 effect -- k2 fell at splits 0.5 and 0.8, and k2's
  removed trades were net winners (losses concentrated in 5 pairs); (ii) in k1 the gate removes ~28% of holdout
  trades, which lose on average (reviewer, averaged over configurations: -$56.6 per removed trade vs +$49.5 kept, split
  0.5; removed P&L negative in 93.5% of configurations; spread over 317 pairs and 9 of 11 entry years; one configuration
  re-checked by hand: 1,248 of 4,515 removed, -$42.2 vs +$10.3) -- broad, not a few pairs; (iii) k1 holdout P&L
  correlates about -0.31 with SPY in both arms and its gain comes from down-market months, so the positive holdout
  depends on market declines; (iv) post hoc: the arm was designed after a review that used the 2025-12 family, i.e. the
  same holdout span, so the rise is not out-of-sample evidence for the rule. The dev-selected k1 configuration ranks
  151.5 / 147.5 / 137.5 / 153.5 of 216 (Amendment 5: 202.5 / 156.5 / 103.5 / 205.0); development PBO does not predict
  it (k1 0.8: PBO 0.054, rank 153.5). k2 0.6/0.7 select near the top (rank 1.5 / 7.5) with PBO 0.85 / 0.89.
  Disclosed: the DSR at N = 864 uses the across-trial Sharpe variance of the pool's 216 configurations only (not all
  864); every DSR <= 0.071, so the verdict is unaffected. Checked on real data: 0 of 566,528 entries fall in an inactive
  month; 97.3-99.7% of the arm's trades equal an Amendment 5 trade (pair, entry, side, exit); first active month =
  eligible_from for all 823 pairs; the engine gate (backtest.py, inline) has no synthetic test of its own beyond
  `_verify_eligible_from_gate` check 5. Trades dropped by the P&L basis: 0 (all rows `ok`). Outputs `output/research/strategy_search/
  {pit_k1_dyn,pit_k2_dyn}/`, `summary_dyn.parquet`, `all_trials_dyn.parquet`, `trials_dyn.json`.
  **SUPERSEDED 2026-12-13 by the re-run below** (outputs kept in `output/research/_superseded_a6_20261025/`); the
  verdict is unchanged, readings (i)-(iii) are withdrawn.
- **Amendment 6 re-run on the current pools and code (2026-12-13, CachyOS `debug/_tmp_chain_a6_rerun_20261213.sh`, code
  9e0bf473; Ross 2026-12-13: "run the rerun"; REVIEWED 2026-12-17: verdict HOLDS, wording QUALIFIED -- corrections below adopted after re-derivation).** Same rule, grid, splits and criterion; inputs
  are the A8 pools (k1 797 / k2 69 pairs; the chain asserts the rebuilt dyn pools equal the A8 clean pools in pairs and
  eligible_from: True / True). Seal audit 0 live files with sealed rows before and during; 216 fresh trade files per
  pool (run 2,327 s); P&L status all `ok` (k1 680,240 rows, k2 59,302), 0 configs with an unrealizable_gap trade.
  **Result: 0 of 8 cells pass** ("no robust signal found", both pools). Holdout capital-sim Sharpe / DSR at N = 432 (one pass,
  both pools; across-trial variance from the pool's 216 configurations) / DSR at N = 2,592 / PBO of the dev-selected configuration: k1 0.5 -0.272 / 0.000 / 0.000 / 0.17; 0.6 -0.340 / 0.000 /
  0.000 / 0.13; 0.7 +0.349 / 0.000 / 0.000 / 0.22; 0.8 +0.400 / 0.000 / 0.000 / 0.005; k2 0.5 -0.614 / 0.010 / 0.003 /
  0.45; 0.6 +0.043 / 0.001 / 0.000 / 0.81; 0.7 -0.179 / 0.002 / 0.001 / 0.82; 0.8 +0.030 / 0.077 / 0.038 / 0.84.
  N = 2,592 is a conservative mixed-unit count (A8 primary 1,728 rows = 216 x 2 pools x 4 splits, plus hlbc and this
  arm at 432 per split); it is NOT all trials run on these pools (A7 also ran on them; >= 6,912 rows) -- DSR only falls
  as N grows, so the verdict is unaffected. Positive-holdout share of trials (not a test): k1 23.6 / 31.9 / 27.8 / 50.9%, k2 42.1 /
  50.5 / 44.0 / 25.9% by split; overall 37.1% (641 of 1,728) vs the A8 primary arm 38.3% (662 of 1,728,
  `strategy_search/all_trials.parquet`). **Reading:** the October rise (67.5% vs 58.3%) and readings (i)-(iii) built on
  it do not reproduce on the current inputs. The rule removes 24.4% of k1 and 35.3% of k2 trade rows (0 of 739,542 dyn
  rows enter in an inactive month; 99.0% / 97.7% of dyn rows equal a primary trade) but has no consistent direction:
  paired per-configuration holdout difference (dyn - primary), median by split, k1 +0.056 / +0.057 / +0.077 / -0.047,
  k2 +0.022 / +0.108 / +0.028 / -0.220; dyn better in 52.0% of 1,728 trials; cell-level positive-share differences
  -29.6 (k2 0.8) to +18.1 (k2 0.6) points. Dev-selected k1 0.7 / 0.8 holdouts +0.349 / +0.400 vs primary -0.214 / +0.018
  (k1 0.8 PBO 0.005; fails on DSR only). Not re-tested on the new run: the October removed-trade and SPY-correlation
  analyses. PBO: no divide-by-zero in this run (the warning seen was in a 2026-10-19 log); the reviewer's independent
  CSCV recomputation reproduces all 8 PBOs with 0 infinite logits. Latent (not triggered): if every out-of-sample Sharpe
  in a CSCV combination is NaN, `cscv_pbo` gave rank = 1 (logit +inf) and scored it "not overfit". FIXED 2026-12-18
  (b704fd3b, Ross approved): such combinations are skipped; verify 15/16 on the old code -> 16/16. Real-data check that
  no cited PBO changes (A8 primary, hlbc, dyn): PENDING (CachyOS unreachable 2026-12-18). Unchanged and disclosed: a
  winner with an undefined out-of-sample Sharpe while others are defined (no OOS trades) is ranked lowest (1 of 12,870
  combinations in dyn k2 0.5). Baseline checks (review): A8 pool fingerprints unchanged since Nov 12; no rule/pricing code changed between
  b9e45ecc and 9e0bf473; matched trades price identically in both arms; latest dyn exit 2025-12-31 (seal 2026-01-01).
  **Disclosed property of the registered rule (review side finding, re-derived):** in sparse folds the fold Sharpe is
  degenerate -- a fold whose P&L falls on one exit day scores sqrt(252/n) regardless of size (e.g. 0.608760 =
  sqrt(252/680) recurs 208 times among dyn fold scores); the selected k2 0.5 configuration has fold1 = fold2 = 0.60876
  from 10 development trades, and the "fewer trades" tie-break favours the least-tested configuration. Affects how
  early k2 cells read in every amendment; not 0 of 8. In the paper's limitations since 2026-12-18 (Ross approved).
  "Both arms" (primary k2 0.5 fold1 = fold2 = 0.60876 from 15 trades) is the reviewer's; re-derive on CachyOS. Outputs `output/research/strategy_search/{pit_k1_dyn,pit_k2_dyn}/`,
  `summary_dyn.parquet`, `all_trials_dyn.parquet`; stdout `output/research/_stdout_a6r_*.log`; chain log
  `logs/latest/latest_run_a6_rerun_20261213.log` (all on CachyOS).
- **Amendment 7 result (2026-11-04, CachyOS, code fb8929e3 throughout; REPLICATED: an independent adversarial review
  re-derived every figure on CachyOS and broke none).** Re-run after BUG-D122 (the ADV gate read past NaN to a stale ADV)
  and BUG-D121 (commission); same grid, splits and criterion. **Result: 0 of 8 cells pass, same as Amendment 5.** Best cell
  pit_k2 0.7: holdout capital-sim Sharpe 0.388, DSR 0.11, PBO 0.98. Positive-holdout share of the 864 trials per pool:
  k1 53.36% (A5 53.01%), k2 63.89% (A5 63.54%). Pools: k1 797 pairs (A5 759; 744 shared, 51 with a changed
  eligible_from), k2 69 (A5 64; 61 shared, 9 changed). Discovery: the change is the ADV gate alone (same symbols,
  candidates and p-values on every shared window; ADV skips fell by 55,857 Tier 2 / 173,946 Tier 3 windows, equal to the
  net window change); turnover goes both ways (80,812 / 289,833 windows added, 24,955 / 115,887 removed); 45 of 53 new
  Tier 2 pairs and 51 of 59 new Tier 3 pairs have an international leg. **Not attributable to BUG-D122 alone:** the search
  also includes the BUG-D121 fix, so changes in holdout share or selected configurations mix both. `--adv-missing zero`
  arm: discovery only (Tier 2 330 vs 328, Tier 3 499 vs 493), not carried into pools or search, so it does not test the
  verdict. Still open: dates with no row at all are invisible to the gap rule (BUG-D122 review qualification b).
  Disclosed, unchanged: DSR uses N = 432 across seven-plus sequential passes made with earlier outcomes known. Reports
  `output/research/compare_a7_vs_a5.md`, `compare_a7_advzero.md` (CachyOS); write-up DEVELOPMENT.md "Session 2026-11-04".
- **Amendment 8 result -- CURRENT (2026-11-12, CachyOS, code b9e45ecc; REPLICATED: independent review re-derived every
  table figure from the parquet files).** Re-run after BUG-D123 (rolling half-life: hedge from before each window,
  failed refresh -> NaN); same pools as A7 (k1 797, k2 69), grid, splits and criterion. **0 of 8 cells pass in the
  primary arm, and 0 of 8 in the pre-registered hlbc comparison arm (bias-corrected half-life, Kendall).** Primary
  holdout Sharpe k1 -0.217 / -0.216 / -0.214 / +0.018, k2 -0.480 / +0.137 / -0.083 / +0.156 (splits 0.5-0.8); largest DSR
  anywhere 0.152 (hlbc k2 0.8); k1 cells have PBO < 0.20 but DSR <= 5.4e-6. Arm k2 holdouts positive in 4/4 splits
  (0.07-0.31) with DSR <= 0.15, PBO 0.23-0.64 -- not evidence of skill. **Travels with it:** the registered MAX_HOLD
  multipliers were not re-sized to the ~4x shorter corrected half-lives (deliberate, pre-registered; Ross 2026-11-12:
  re-sizing would be a new pre-registered family), so A8 is mostly time-stopped (k1 time-stop exits 26.6% -> 61.9%):
  "the fix does not rescue the strategy" holds for the registered grid, not for a re-sized one (untested).
  unrealizable_gap trades 72 per pool (A7) -> 0. DSR N per family 432; combined N 1,728 / 2,160 passed on the CLI. Outputs
  `output/research/strategy_search/summary{,_hlbc}.parquet` (CachyOS); A7 kept in `_superseded_a7_20261111/`. Write-up
  DEVELOPMENT.md "Session 2026-11-12: A8 result".
- **Market-structure reading:** fails if the cost and execution model is wrong for the pool: too harsh for liquid US large caps (a hidden signal), or too lenient for thin Compustat Global legs, borrow-constrained shorts and non-synchronous home-market closes (a hidden loss).

## C-007 — Code and arithmetic claims (S34 central; re-derived 2026-10-10)
- **Reproduce:** `python research/rederive_code_claims.py` → `output/research/rederive_code_claims.parquet` (production
  code on synthetic input with known answers, or production constants). Independent adversarial review 2026-10-10
  (its corrections are folded in below).
- **P-087 — CORRECTED.** `coint_fraction_rolling` is the fraction of rolling windows (default 252 bars, step 21) with
  p < 0.05 and MIN_COINT_FRAC = 0.70 -- as stated. Omitted by the paper: (1) the test is ONE direction (a on b) at a
  fixed lag of 1 (`_batched_eg_fixed_lag_tstat`, analysis.py:1832-1838), not discovery's max over both directions at
  max lag 10, so a borderline pair's fraction can depend on leg order; (2) a pair whose gap-free history is shorter
  than window+step gets NaN / `insufficient_history` and is KEPT as `untestable_kept` (analysis.py:1926-1933, 6338) --
  it never faces the 0.70 threshold; (3) for shallow timeframes the window is shrunk once per batch from the first
  pair's grid length (analysis.py:2271-2278).
- **P-088 — CORRECTED.** The override also requires n_overlap >= `_MIN_BARS_FOR_SECONDARY_EVIDENCE` = 756 bars
  (BUG-D68; analysis.py:6324, 6379-6380), which the paper omits. The FANG/OXY worked example (P-089) was verified
  2026-06-23, before BUG-D68 and A5, and must be re-checked against the 756-bar rule before it is cited.
- **P-091 — REPLICATED.** Production `SpreadModel.rolling_zscore` (ddof=1) gives 15.81151378755267 = 251/√252 at a
  252-bar window. Caveat: today's window is adaptive (8 × half-life, clipped to [30, 252]; since 2026-10-19 the half-life comes from
  the pair's formation bars on point-in-time paths); the artifact is
  (w-1)/√w at window w, and 15.8115 only at the 252 cap. "Matched to 10 significant digits in observed output" is
  not re-checkable here.
- **M-038 — CORRECTED.** `chunked_pearson_candidate_pairs` returns the same pair set as the direct call (1,800/1,800;
  1,843/1,843 with 30% NaNs) with correlations agreeing to ~1e-15 (floating-point summation order) -- equivalent,
  not "bit-exact". A pair could flip only within ~1e-15 of the threshold; none of 7,140 test pairs was within 1e-12.
- **M-039 — CORRECTED.** Same max-over-directions rule as `CointScanner.scan`, but the discovery scan dropped
  crashed tests from BH's m until BUG-D115 (fixed 2026-10-10). Effect measured, matching ERRATA: zero crashed tests
  on the 2026-10-12 re-run, and again on the 2026-10-20 1D discovery (CachyOS
  `logs/latest/latest_run_wrds_deep_history_episodic_scan.log`: Tier 1 `n_crashed_counted_p1: 0` of 1,058,994, Tier 2
  and Tier 3 "counted as p=1.0 in BH's m: 0"). The intraday scans do not log the count (not measured there).
- **M-040 — REPLICATED.** `_benjamini_hochberg` matches statsmodels `fdr_bh` exactly (20 × 500 p-values; ties,
  p = 0/1, p = kα/m). FDR_ALPHA = 0.05. Shared caveat: a NaN p-value makes every adjusted p-value NaN in both.
- **M-041 — CORRECTED.** EPISODIC_WINDOW_BARS = 2520 and STEP = 252 are right, but "unioning each window's
  qualifying pairs" describes only Tier 3's correlation prefilter. Confirmation is one BH correction over the whole
  (pair × window) family, a pair confirmed if at least one window survives (`episodic_bhfdr_confirm`; its docstring
  says it is not point-in-time safe -- the pools use the as-of version, S32).
- **Market-structure reading:** fails if none: statements about code and arithmetic.


## C-008 — Size of the production EG screen under the null (D11, 2026-10-18/19)
- **Claim:** on random pairs (full WRDS-merged universe at 1D/1M; the ~1,580-symbol yfinance cache at 15m/1h), the production two-direction EG screen (max p) rejects at or
  below nominal 5%: 15m 1.50% [0.55, 3.24], 1h 1.75% [0.71, 3.57], 1D 3.00% [1.56, 5.18], 1M 3.25% [1.74, 5.49]
  (400 pairs each, Clopper-Pearson). One direction alone rejects 6.75% / 6.75% / 7.75% / 8.75%. Replaces the
  pre-WRDS "7.75-12.75%, EG correctly guarding" result (PAPER.md §4.2.1, README), which paired series by row position,
  sampled the yfinance cache at 1D/1M and ran one direction.
- **Falsification:** a re-run on the same path rejecting materially above 5% (lower CI bound > 5%), or the
  synthetic check failing to recover a date-aligned cointegrated pair.
- **Data:** `load_full_universe(tf, columns=["close"])` (WRDS priority, IBKR off), `align_to_common_calendar` 10 years;
  1D 46,352 symbols (CachyOS 2026-10-19); 1M 2,858 symbols (WRDS monthly subset); 1h 1,581 and 15m 1,578 (yfinance).
- **Parameters:** `eg_pvalue_pair` both directions, max p; overlap floor max(`MIN_OVERLAP_BY_TF`, 60); pairs without
  repetition; seed 20260713.
- **Reproduce:** exactly `python research/eg_null_calibration_montecarlo.py --tf 1h 1M 15m --n-pairs 400` (Surface) and
  `--tf 1D --n-pairs 400` (CachyOS). One random generator runs through the `--tf` list in order, so running the
  timeframes one at a time gives different draws; each call overwrites
  `output/research/eg_null_calibration_montecarlo.parquet` (the 1D row exists only in the CachyOS copy). Check
  `debug/_verify_eg_null_calibration_d11.py`.
- **Code state:** 2ec0c521's script (Surface parquet written 2026-10-18 12:26, just before the commit; 6c2de4f9's later
  loader change affects mixed-frequency calls, not these single-TF runs); CachyOS 1D run on HEAD 7ae0f551
  (a HANDOFF-only commit on top of the same script).
- **Status:** **REPLICATED (2026-10-19)** for the stated scope: size on random pairs. Not measured: the screen's
  behaviour on the |corr| >= 0.6 candidate population (needs a correlation-matched null and a power study). CIs treat
  pairs as independent (legs reused, median 2, max 7, in the 1h review), so they are somewhat too narrow.
- **Market-structure reading:** fails if random pairs understate size on the real candidate set: cross-sectional dependence (industry and factor co-movement) among |corr| >= 0.6 pairs, and non-synchronous closes across exchanges, can inflate rejection there (N14 measures it).

## C-009 — Edge accounting: no corner of the error factorial shows an edge (2026-11-04)
- **Claim (descriptive, development data only; never a decision input):** in the 2 x 2 x 2 factorial of the three
  identified errors (S pair selection whole-history vs point-in-time, P P&L basis legacy spread units vs dollar at entry
  hedge, X trades across > 5-day holes kept vs dropped), every cell's same-era (2005-05-16..2025-12-31) equal-notional
  Sharpe is <= 0. The corrections move a loss toward zero rather than revealing or removing an edge; the P&L basis moves
  it most. There is no edge for the decomposition to explain.
  **QUALIFIED by the 2026-12-01 council (docs/reviews/COUNCIL_2026-12-01_paper_draft.md, finding 1-2; re-derived):**
  citable only as "under the backtester's default configuration (ENTRY_ZSCORE_MAX None, config.py:778; not the
  registered grid's entry cap, strategy_search.py:76; 78-81% stop-outs), S and P made a losing book look worse". Not
  citable: "no edge to account for", "none of the errors hid or created an edge" -- X created the Amendment 4 k2 edge
  (C-006 above) and is not estimable in this factorial.
  **CAPPED-ENTRY ARM (run 2026-12-07; reviewed 2026-12-07 QUALIFY, adopted):** `edge_accounting.py run --entry-cap` / `eval --entry-cap`
  (ENTRY_ZSCORE_MAX = STOP_ZSCORE 3.5, config.py:783; code 296fe1ac, run at bbf0e4dc; logs/edge_cap_eval_20261202.log;
  outputs edge_accounting_{k,shapley_k,capsim_k,trades_*_k}{1,2}_cap.parquet). Every capped entry |z| in [3.0, 3.5]
  (max 3.500 k1, 3.498 k2). Stop exits 0.797 -> 0.379 (k1), 0.761 -> 0.328 (k2); median hold 1 -> 34 / 41 bars.
  Same-era cells (old,P-only,S-only,all corrected): k1 -1.99 / -0.64 / -1.50 / **+0.06**; k2 -0.46 / -0.33 / -0.62 /
  -0.09. Shapley P 1.46 [0.82, 2.07] k1, 0.32 [-0.19, 0.80] k2; S 0.59 [0.26, 0.90], 0.04 [-0.27, 0.33]; X 0.
  Capital-sim pit same era: k1 -0.04 (667 of 2,299 taken), k2 -0.09 (192 of 228).
  **The falsification line below is met for the capped arm on BOTH clauses: k1's all-corrected cell is +0.06 > 0, and
  k2's P Shapley interval [-0.19, 0.80] includes 0.** Review 2026-12-07 (adversarial-reviewer) QUALIFY, adopted after
  re-deriving (now committed: edge_accounting_cap_robustness.py, d92e6022; capital-sim figures from the eval log): P-S joint bootstrap k1 [+0.20, +1.59] (ordering holds), k2
  [-0.30, +0.82] (not established); +0.057 cell: 49 eod trades give +0.80 of +1.15 total return, without them +0.017,
  without MGM/PRU +0.014, without top 3 pairs -0.067; P k1 2.42 -> 1.46 (~40% smaller); capital-sim pit k1 -0.08 (own
  span) to -0.04 (same era), same dates, 2,300 vs 2,299 trades offered; the cap changes the trade set (pit k1 2,300 vs
  7,100), so capped S is not the uncapped S. Cap applied in both arms, all cells; same pools/spreads; seal intact. Stationary block
  bootstrap with the module's own functions (span_table, joint_bootstrap_sharpes, Politis-White block;
  `research/edge_accounting_cap_robustness.py`, d92e6022, check 5/5, output edge_accounting_cap_robustness.parquet, log
  logs/edge_accounting_cap_robustness_20261207.log): k1 +0.057, 95% [-0.51, +0.61] (block 31; [-0.53, +0.59] at the headline block 16); k2
  -0.095 [-0.57, +0.30]. Zero within noise. Citable for the
  capped arm: "with entries capped at the stop, the corrected book is about zero (+0.06 / -0.09), not profitable; in k1
  the P&L basis still moves results most, by about 40% less; in k2 neither factor is distinguishable from zero". Not
  citable for it: "every cell <= 0", "ordering unchanged" (k2), any sign change at +0.06.
- **Falsification:** any cell with a same-era Sharpe > 0, or a Shapley interval for P that includes 0, on the same
  pools, configuration and spans.
- **CURRENT numbers (re-run on the A8 code, post BUG-D123 rolling half-life; 2026-12-01; REPLICATED -- independent
  review QUALIFY, every figure re-derived):** same era, S P X: k1 000 -3.372, 010 -0.983, 100 -2.661, 110 -0.217, 111
  -0.217 (x0 = x1 in every cell); k2 -0.882 / -0.435 / -0.969 / -0.123 / -0.123. Trades S0 / S1: k1 10,338 / 7,100, k2
  750 / 645. Shapley: k1 S 0.739 [0.336, 1.118], P 2.417 [1.751, 3.108], X 0 (block 20); k2 S 0.113 [-0.182, 0.397],
  P 0.646 [0.170, 1.131], X 0 (block 1). Capital-sim same era: wh k1 -0.44 (2,008 taken), PIT k1 -0.27 (1,703), wh k2
  -0.41 (697), PIT k2 -0.07 (521). Run 48ffe201 (chain debug/_tmp_chain_edge_a8_cachyos_20261201.sh); outputs as below,
  11-04 run kept in output/research/_superseded_edge_20261104/. **Travels with it:** the larger loss vs 11-04 comes from
  the default configuration's time stop (2 x half-life) NOT being re-sized to ~2.2x shorter corrected half-lives (471
  signal exits became time-stop exits; winners cut early) -- not a property of the corrected estimate; fewer trades
  because a failed half-life refresh is NaN and blocks entry (967 of 1,111 vanished PIT k1 trades; NaN on 13.4% of
  |z| >= 3 bars vs 2.9% overall); the default configuration is mostly stop churn (78-81% of trades exit at the stop,
  median hold 1 bar; entries can start beyond the 3.5 stop, ENTRY_ZSCORE_MAX None), so those trades set every cell's
  sign and S partly counts churn trades; X now touches 0 same-era trades (was 1); bootstrap blocks differ from 11-04, so
  interval widths are not comparable run to run. Development.md "Session 2026-12-01 (cont.): edge accounting re-run".
  The 11-04 numbers below are history.
- **Numbers, 11-04 run (history; cells S P X, 1 = corrected):** k1 000 -2.640, 001 -2.639, 010 -0.636, 011 -0.634, 100 -2.042, 101 -2.041,
  110 -0.028, 111 -0.025; k2 -0.549 / -0.545 / -0.198 / -0.189 / -0.861 / -0.857 / -0.061 / -0.053. Shapley (joint
  stationary block bootstrap): k1 S 0.603 [0.077, 1.077], P 2.010 [1.042, 2.973], X 0.002 (block 57); k2 S -0.087
  [-0.420, 0.274], P 0.578 [0.072, 1.087], X 0.006 (block 9). Capital-sim corners (same era, fresh book of in-era
  trades): whole-history k1 -0.21 (1,977 trades), k2 -0.40 (645); PIT k1 -0.10 (1,619), k2 -0.22 (487).
- **Data and pools:** Amendment 7 PIT pools (k1 797, k2 69 pairs) and whole-history pools cleaned by the same rules
  (k1 457, k2 30 pairs; CachyOS files read 2026-11-04); sealed rows never read. One production configuration (Config.BACKTEST defaults, OLS).
- **Reproduce:** `python research/edge_accounting.py pools`, then `spreads`, `run`, `eval` (CachyOS) →
  `output/research/edge_accounting_k{1,2}.parquet`, `edge_accounting_shapley_k{1,2}.parquet`,
  `edge_accounting_capsim_k{1,2}.parquet`. Design committed before any result: docs/EDGE_ACCOUNTING_DESIGN_2026-10-25.md.
  Check `debug/_verify_edge_accounting.py` (9/9).
- **Code state:** run on fb8929e3; same-era capital-sim fixed in 53e2e459, capital-sim file added in df678e1b.
- **Status:** **REPLICATED (cells, Shapley; independent review 2026-11-04) / CORRECTED (same-era capital-sim).** The
  first same-era capital-sim fed every trade since 1931 into a replay that carries cash, so the era started with ~$2.7k
  (e.g. whole-history k1 read -0.33 on "2,088" trades, actually 74 taken); corrected figures above come from the fixed
  module run read-only on CachyOS and match the reviewer's independent replay. `edge_accounting_capsim_k{1,2}.parquet`
  does not exist yet on disk: the next `eval` run writes it.
- **Disclosures that travel with the claim:** (1) S partly measures trade count, not selection: the equal-notional book
  sums trade returns per exit day, so a losing book's Sharpe shrinks toward 0 with fewer trades (legacy k1: PIT loses
  more per trade, -0.0892 vs -0.0783, yet has the higher Sharpe on 7,959 vs 12,049 trades). (2) X touches one trade per
  arm in the era: not estimable, rather than shown negligible. (3) k2 has no spread files of its own; 68 of 69 pairs use
  k1's spreads, formed from an earlier eligible_from (no future data, but less data than k2's decision date allows).
  (4) The dollar-P&L change against the 10-25 run is the BUG-D121 commission fix alone on every matched trade (verified
  2026-11-04: both versions reproduced to $0.00, gross identical; debug/_tmp_edge_d121_commission_diff.py); the other
  differences are the A7 pools (new pairs and moved eligible_from dates).
- **Market-structure reading:** fails if the cost model sets the sign: every book loses after $0.005/share + 5 bps per
  side, so a cheaper execution venue for liquid US legs could flip the corrected corners positive and turn "no edge" into
  "an edge eaten by costs", which would make the attribution a different question.

## C-010 — Full-sample screen vs point-in-time pools, like for like (N2, 2026-11-04)
- **Claim (descriptive; wording allowed by the independent review):** restricted to the 76,406 pairs that pass the
  point-in-time liquidity / membership / candidacy gates in at least one window, and cleaned identically, a full-sample
  Engle-Granger BH screen confirms 60 pairs and the point-in-time k1 pool contains 268 daily-data pairs from the same set;
  6 are in both (k2: 25 in the set, 2 shared). The 54 full-sample-only pairs are marginal full-sample survivors (median p
  1.7e-5 against a cutoff of 5.5e-5) whose best 10-year window has median p 0.012, far from the point-in-time cutoffs of
  2-8e-5. The full-sample test uses about twice as much data as the gated windows, so these pairs show weak evidence
  within any decade, not relationship breakdown. Of the point-in-time-only pairs, 82% are not significant even at
  p < 0.05 over the full sample, consistent with transient relationships. **Not** a multiple-testing effect.
- **Replaces:** the pre-fix "zero pair overlap" (README-047, PAPER.md 7.3.1) and the first cut's "6 of 925 (0.65%)",
  which mostly measured the gates (842 of the 925 never have a gated window) and same-company pairs (925 -> 714 cleaned).
- **Falsification:** a like-for-like re-run with materially higher overlap (e.g. most full-sample pairs confirmed in some
  gated window), or the full-sample-only pairs showing strong window evidence.
- **Data:** Amendment 7 discovery outputs (CachyOS, fb8929e3): Tier 1 (m = 1,070,361, 925 confirmed), Tier 2 / Tier 3
  windows, `purity_pairs_pit_k{1,2}_clean.parquet`; all data before the 2026-01-01 seal.
- **Parameters:** family = Tier 1 pairs with >= 1 Tier 2 window (windows are written only after every gate); BH at
  Config.STATS.FDR_ALPHA 0.05 over the family (cutoff 5.52e-5); `clean_pool_identity_pairs.clean_pool`; unordered label
  matching. PIT pool: a pair counts if eligible at any month-end (the full-sample screen decides once, at the end).
- **Reproduce:** `python research/fullsample_gated_arm.py` → `output/research/fullsample_gated_arm_{pairs,summary}.parquet`
  (CachyOS). Check `debug/_verify_fullsample_gated_arm.py` (9/9).
- **Status:** **REPLICATED (2026-11-04; independent review QUALIFY, corrections adopted, key figures re-checked).**
- **Disclosures:** the 54 are not independent (ICE in 7, GVKEY030581_01W in 4, GVKEY019591_02W in 3); the set is sensitive to
  small changes in the family (they sit just under the cutoff); one 1h PIT pair (CMS/PPL) is in the 269 (daily-only 268 /
  262); the gated windows cover a median 54% of the full-sample-only pairs' windows.
- **Market-structure reading:** fails if the disagreement comes from the gates' coverage rather than time: liquidity and
  index membership change slowly for the same firms whose co-movement is stable, so a screen gated on them samples the
  calmer, more liquid decades of each pair's history.

## C-011 — P2 share-class positive control: the yearly fixed-hedge test finds same-claim share classes above its placebo null (2026-12-01)
- **Scope (2026-12-01 council, finding 3; re-derived):** validates the yearly fixed-slope ADF, not the screen as run (a
  2,520-bar two-direction EG at ~2e-5 that excludes same-company pairs). Not citable as "the screen's test is not
  broken"; the screen's own validation is C-012's planted half-life-5 recovery (190 of 190 tested, ten seeds; 92 of 92
  with five).
- **Claim (pre-registered, docs/PREREGISTRATION_P2_SHARE_CLASS_2026-12-01.md, committed cb891c19 and pushed before any
  real statistic):** on the gated (both legs ADV >= $25M on Dec 31) same-claim share-class family, 2000-2024 (12 pairs,
  92 testable pair-years), the yearly fixed-hedge ADF (slope 1, constant, AIC lags) with BH 5% per year confirms
  **26 pair-years**, against a 199-draw placebo Monte Carlo null of the identical procedure (E1 v2c sampler) with median
  3, 95th pct 6.1, max 8: **MC p = 0.005** (the floor for 199 draws). Kept (ungated) family, descriptive: 302 of 915,
  null max 26, p = 0.005.
- **Falsification:** C_real <= 7 (MC p >= 0.055) on the same family, procedure and null; or a data defect in the legs
  (e.g. two labels reading one series, the 2026-11-13 bug class).
- **Reproduce (CachyOS):** `python research/p2_placebo_power.py --null-draws 199 --tests fixed_adf fixed_adf_schwert`
  (null, output/research/p2_placebo_null_distribution.parquet), then `python research/p2_share_class_real.py`
  (output/research/p2_real_{pairyears,summary}.parquet; log logs/latest/latest_run_p2_share_class_real_20261201.log).
  Check `debug/_verify_p2_share_class_real.py` (5/5: the real-run procedure on placebo seeds reproduces the null's counts
  and, for seed 20261024, all 2,032 per-pair-year p-values exactly; BH-10% mutant caught). Code 0abce740 (committed before
  the run); family re-derivation debug/_tmp_p2_family_rederive_20261130.py.
- **Status: REPLICATED with qualifications** (independent adversarial review 2026-12-01: QUALIFY; no data defect; timing
  clean -- prereg 08:34:34, script 08:45:13, outputs 08:45:49).
- **Travels with every citation (decisions file, Amendment 2026-12-01):** (1) the p-value is against the v2c placebo,
  which carries about half the real spreads' negative lag-1 autocorrelation (median -0.106 vs -0.249; BRK -0.202 vs
  -0.446); a harsher parametric null matched to it (MA(1) theta -0.63, GARCH(1,1) t4, real per-year sizes, BH per year)
  gives max 12-14 confirmed -- 26 still clears; (2) the better-sized Schwert-lag arm confirms only 5 of 92 (p = 0.040);
  (3) BRK.A/B supplies 14 of the 26 (the other 11 pairs 12 of 69, vs ~0.8 expected under the same-family null); (4) 72%
  of same-claim pair-years are not confirmed within one year (power at a 5-day half-life 0.91, 20-day 0.16, 60-120 ~0.03),
  so a one-year non-rejection elsewhere says little; (5) extreme p-values (6.7e-26) are MacKinnon tail extrapolations --
  not quoted.
- **Market-structure reading:** fails as a control if share-class spreads are held together by mechanisms the test is
  not about (conversion rights, index-weight arbitrage by passive funds, buybacks in one class) in a way that makes them
  stationary only in years with heavy arbitrage activity -- then "the test can see a true tie" generalises poorly to
  economically motivated pairs without such a mechanical bound.

## C-012 — E1 end-to-end placebo: what the screen can and cannot find, and how much of what it finds is false (2026-12-01)
- **UPDATE 2026-12-07 -- ten seeds pooled (supersedes the five-seed figures below; reviewed 2026-12-07 QUALIFY, adopted):**
  `research/placebo_e1_pool_seeds.py --batch 20261024-20261028 20261029-20261102` (78465c1e; check
  debug/_verify_placebo_e1_pool_seeds.py 9/9; log logs/placebo_e1_pool_seeds_20261207.log on CachyOS; outputs
  output/research/placebo_e1_pooled_{seeds,summary,recovery}.parquet). The first batch reproduces every five-seed figure
  below exactly (false shares, US range 1.53-5.24e-4, 92/92, 135/136, 21/160, 2/160, 3/240). Ten seeds, 1,760 plants
  (176 per seed), each scored on k1 and k2 separately:
  - recovery (k1): HL5 190/190 found | tested, 190/320 of all (0.59); HL20 264/265, 264/320 (0.83); HL60 48/320 (0.15);
    HL120 2/320; episodic 4/480 (5-year 3, 3-year 1, 2-year 0).
  - false share (mean, between-seed t 95%, 9 df): international 0.446 [0.344, 0.549]; mixed 0.182 [0.071, 0.293];
    US-gated 0.547 [0.360, 0.735]. Real tail rate vs the seeds' placebo rates at the cutoff: international and mixed
    above all 10; US 4.96e-4 vs 0.68-5.24e-4, one seed (20261026, batch 1) at or above -> Monte Carlo p = 2/11 = 0.18.
  - Reading (after review, below; tests from placebo_e1_pool_seeds.arm_tests, d92e6022, output
    placebo_e1_pooled_tests.parquet): in ALL three arms the placebo rejects less than the real screen on average
    (one-sample t of per-seed shares vs 1: international p 6.4e-7, mixed 4.4e-8, US 4.1e-4). US vs international,
    paired by seed: difference 0.10, p 0.24 -- not distinguishable. With 10 seeds the smallest attainable Monte Carlo p
    is 1/11 = 0.09, so the rank result (US 2/11, others 1/11) separates no arm. Not citable: "US indistinguishable from
    the null", "the placebo matches the US rate", any US-vs-international contrast. The estimate counts windows, treats
    every real window as null, and its interval covers seed variation only (not the real count's ~5% Poisson noise).
  - Batches: international 0.360 vs 0.532 (Welch p 0.049, Mann-Whitney 0.056; ~0.15 over three arms; 5 vs 5, low power),
    mixed 0.115 vs 0.249 (0.21), US 0.601 vs 0.494 (0.55). Code states differ by the prefilter CPU recheck and the 12-02
    Tier 2/3 scheduling change (shown selection-identical) AND by two pool-stage changes that do alter selection: fail-
    closed pool cleaning (139d531b) and US plants' own PERMCO (fa8a7abd). The scan does not read company ids, so those
    act on pools (recovery, pool counts) only, not on the Tier-3 windows behind the false share. Recovery by batch (k1,
    found | tested): HL5 92/92 vs 98/98; HL20 135/136 vs 129/129; HL60 21 vs 27 of 160; HL120 2 vs 0. Pooled; s3.2 and
    App. D disclose both.
  - **Review 2026-12-07 (adversarial-reviewer): QUALIFY.** Every figure re-derived (bootstrap US interval [0.40, 0.71]
    vs t [0.36, 0.74]: the t interval is slightly conservative). Findings adopted after re-deriving each: (1) the US vs
    international/mixed split was not supported -- wording replaced in the abstract, intro, s3.2, s4 and s6; (2) App. D
    omitted the two pool-stage changes -- added; (3) five-seed values left in s3.4 ("92 of 92") and below -- fixed or
    marked superseded; (4) abstract lacked the "treats every real window as null" caveat -- added; (5) "agree within
    seed noise" overstated -- replaced.
- **FIVE-SEED VERSION (2026-12-01; superseded by the update above -- figures kept for the record):**
  **Claim (descriptive):** on a placebo universe built from the real data with no long-run ties (E1 v2c, 5 seeds), plus
  planted relationships, the production discovery pipeline (correlation prefilter, rolling 2,520-bar Engle-Granger,
  BH ~2e-5, liquidity and membership gates) (a) finds fast persistent relationships when they pass the prefilter
  (k1, found | tested: half-life 5 1.00, 20 0.99; whole pipeline 0.575 / 0.844, the losses at the prefilter, worse for
  wider spreads); (b) does not detect slow ones at this window and cutoff (HL 60 0.13, HL 120 0.01 of all plants);
  (c) finds almost no episodic (2-5 year) relationships (3 of 240, all 5-year episodes); (d) estimated false share of
  real windows at the cutoff: international 0.36 [0.21, 0.51], mixed 0.115 [0.05, 0.18], US-gated 0.60 [0.23, 0.97] --
  the US-gated arm's real tail rate (4.96e-4) lies inside the placebo seeds' range (1.53-5.24e-4), so its real
  rejections are not distinguishable from the null; international and mixed exceed every seed.
- **Falsification:** a re-score with the plants or placebo rebuilt showing episodic recovery materially above ~1%, or
  the US real tail rate clearly above the placebo seed range with more seeds.
- **Reproduce (CachyOS):** `bash debug/_tmp_chain_e1_v2c_20261112.sh` (seeds 20261024-28; ~11 h discovery each) ->
  ~/CAMARF_e1_runs/v2c_seed<seed>/_e1_score_{recovery,false_share,placebo_rates,pool}.parquet; code
  research/placebo_discovery_e1.py (score() line ~560-621). Seeds ran on 27dd8651c (1-2), 1fcb50e34 (3), 8ac069709
  (4-5); only change sample_paths() split from build() (same RNG order).
- **Status: REPLICATED with corrections, ten seeds (review 2026-12-07 QUALIFY, adopted; see the update above).** The
  five-seed counts that follow are superseded (now 1,760 plants, 9 df): Counts: 880
  plants (176 per seed: 128 persistent, 48 episodic), 703 tested, scored separately for the k1 and k2 pools -- never
  "1,760" [five seeds]. False-share intervals are between-seed (t, 4 df [five seeds]); the estimator treats every real window as null
  (upper-bound style). **Real comparison run's code version -- checked 2026-12-01:** score() reads
  MAIN output/research/wrds_deep_history_episodic_scan_tier3_windows.parquet (chain l.51/60), written 2026-11-03 16:53
  by the A7 discovery (code fb8929e3) and not rewritten since (every seed scored 11-13..11-30). Discovery code changes
  fb8929e3 -> the seed commits: correlation prefilter vectorized + GPU cells within 1e-9 of the threshold recomputed on
  the CPU (selection identical by design; debug/_verify_candidate_pairs_vectorized.py, _verify_chunked_pearson_gpu_exact.py),
  tier2_candidates (A7 review: no result changed), parquet_io (same reader); _eg_worker, BH and gates unchanged. The
  selection identity rests on those synthetic tests, not on a real re-run of the real arm under the later code.
- **Market-structure reading:** fails if the placebo's structure is unrealistic for the arms: it carries less volatility
  clustering and about half the real spreads' negative autocorrelation (C-011 review), both of which raise real-data
  rejection rates under the null -- so the false shares may be understated, most for the arm closest to its limit (US).

## C-013 — N14 v2: the 1D screen's test-level rejection rate vs a correlation-matched null (descriptive)
- **Claim (wording allowed by the 2026-12-01 review):** on a uniform sample of 298 of the 1D 10-year full-universe screen's
  own correlation-prefiltered candidates (5 draws each), a stationary joint block bootstrap null gives the two-direction
  Engle-Granger test a size of 3.15% [2.35, 4.09] (pair-clustered) at nominal 5%. The screen's raw rejection rate is
  5.71% of 66,718 tested pairs, 1.4-2.4x that null; the excess lies entirely between p = 0.01 and 0.05 (real p < 0.01 at
  the null rate), which does not fit a subset of fast true relationships (the power arm puts 75-95% of rejections at
  half-life 10-40 below 0.01). A mild test-level excess, consistent with residual null mis-calibration or very slow ties;
  says nothing about the BH tail (no null draw below 0.001). Descriptive (full-sample 10-year screen).
- **Not citable:** "40 / 32 BH-confirmed pairs" (BUG-D124 leaks; BH cascade), the 7.38% same-pairs rate (sample noise vs
  5.71%), and any by-arm reading as support for C-012.
- **Reproduce (CachyOS):** research/eg_null_correlation_matched_n14.py (v2, b91ac129) -> output/research/
  eg_null_correlation_matched_n14_1D_v2{,_summary}.parquet; check debug/_verify_eg_null_correlation_matched_n14.py.
- **Status: REPLICATED (size, real rates, excess shape -- re-derived 2026-12-01), two reviews QUALIFY (10-25, 12-01).**
  Reviewer-only sensitivity (not re-run): seed 2 size 2.55%; a sign-flip null keeping each pair's volatility path 4.09%
  [3.09, 5.17], against which the excess is ~1.1-1.85x. The bootstrap keeps ~78% of lag-1 spread autocorrelation.
- **Market-structure reading:** fails if the real spreads' volatility path and short-run negative autocorrelation --
  which the bootstrap partly destroys -- account for the remaining excess; then the screen's test-level rate is at the
  null and every BH confirmation rests on the tail alone.

## C-014 — Share-class pairs through the real screen: with gates off it confirms 2 of 9 testable same-claim pairs, as run 0 of 4 (2026-12-02)
- **Claim (descriptive; pre-registered docs/PREREGISTRATION_P2_SCREEN_2026-12-02.md, committed 389fedf9 before any
  p-value):** the 12 P2 gated same-claim share-class pairs, run through the discovery scan's own window code
  (run_rolling_eg_pool: 2,520-bar windows, step 252, two-direction max p) against the A7 Tier 3 BH cutoff 2.0044e-5,
  same-company rule off. **Gates off:** 9 of 12 pairs have a window (UA/UAA, FOX/FOXA, LSXMA/LSXMK have 2,448 / 1,708 /
  2,114 both-priced bars, under 2,520); 2 confirmed in >= 1 window (Berkshire A/B 5 of 20 windows, min p 7.7e-12;
  LBRDA/LBRDK 1 of 2), 1 in >= 2. **As run (ADV + S&P 500 membership gates; Tier 3's candidacy gates not applied):** 4
  testable, 0 confirmed -- the membership gate removes every Berkshire, HEICO and Liberty Broadband window (BRK.A was
  never an S&P 500 member; neither HEICO class nor either Liberty Broadband class ever was).
  **Reading (corrected by the independent review):** the screen does not confirm same-claim share-class pairs whose
  relative price has year-long excursions: yearly mean log price ratios move by 2-30% (HEI/HEI.A 0.35-0.62;
  LBTYA/LBTYK -0.065..+0.074; DISCA/DISCK 0.009-0.153; TFCF/TFCFA -0.036..+0.131), and Berkshire A traded at premia
  over 1,500 B in 1999-2000, 2009 and 2023 -- its 15 unconfirmed windows contain those episodes. Most of these classes
  are voting / non-voting pairs with no conversion holding the ratio; Berkshire's conversion (A into B) bounds one side
  only. So whether the non-confirmations are misses depends on calling such pairs "tied": the screen confirms a
  relationship only when the spread stays tight for a decade. **The pre-registered prediction failed** (>= 2/3 of
  testable pairs; Berkshire in every window). Consistent with C-012: relationships that revert slowly or drift are below
  the screen's detection at this window and cutoff.
- **Robustness:** under the Tier 2 family's BH cutoff (6.607e-5; m = 444,366, 598 rejected) Berkshire confirms in 8 of 20
  windows; the pair count is unchanged (next-lowest pair minima: HEI 1.1e-4, TFCF 0.022, GOOG 0.023). LBRDA/LBRDK rests
  on one window (p 1.4e-6; the other 4.2e-4); no grid-offset arm.
- **Reproduction check (real data):** the A7 run itself tested 7 windows of these pairs (CMCSA/CMCSK, DISCA/DISCK,
  GOOG/GOOGL, TFCF/TFCFA, in Tier 2 and Tier 3); this script reproduces all 7 p-values exactly with identical window end
  dates (re-checked by the reviewer). BH cutoff recomputed over all 1,842,274 Tier 3 windows: identical.
- **Deviations from the pre-registration (disclosed):** prices built with `build_log_prices_and_returns_bounded`
  (lookback 50 years, float32), as the scan's main() does, not `build_log_prices_and_returns` as written; candidacy gates
  not applied in the "as run" arm (no effect here: the real Tier 3 tested the same 7 windows).
- **Reproduce (CachyOS):** `python research/p2_screen.py` -> output/research/p2_screen_{windows,pairs}.parquet; log
  logs/p2_screen_20261202.log; code 3db46911.
- **Status: REPLICATED with qualifications** (independent adversarial review 2026-12-02: QUALIFY; findings re-derived
  by me: ratio ranges, membership spells (0 for HEI 32678, 85945, LBRDA/K, LBTYA/K, Z/ZG, BRK.A 17778; 1 for BRK.B), Tier 2
  cutoff and Berkshire 8/20).
- **Caveats:** 12 pairs; window timing fixed by each pair's first both-priced date; the cutoff is the real family's (12
  pairs' windows not added); Berkshire's legs entered the cache after A7, so the A7 screen never saw that pair; two
  pairs' largest daily log-ratio jumps (DISCA/DISCK 0.18, HEI 0.14) not inspected.
- **Market-structure reading:** the data show the condition that limits the claim: share-class ratios drift with voting
  premia and one-sided conversion bounds, so "the screen misses ties" holds only for a definition of tie that allows
  decade-scale drift.

## C-015 — A8 holdout by discovery arm and before costs (descriptive, POST HOC; 2026-12-02)
- **Claim (descriptive, not a test; arms and gross basis chosen after A8 was known):** on the A8 primary-arm holdouts
  (same trades, dollar P&L, seal, splits and embargo as C-006), across all 216 configurations (equal-notional daily
  Sharpe; median over configurations / share positive): **US-US gated** pairs lose before costs in 7 of 8 pool x split
  cells (gross median -0.48..+0.02; 13-54% of configurations positive) and in every cell after costs; **international**
  (k1) gain before costs (gross median +0.04..+0.16, 54-79% positive) and lose after (net -0.08..-0.24); **mixed
  (US-international)** gain before and after costs in every cell (net median +0.07..+0.35, 56-91% positive); k2
  international is near zero. Dev-selected configurations (capital-sim Sharpe, net): mixed positive in **5** of 8 cells
  (corrected 2026-12-02 from "6", review; log lines 238-245: k1 +0.082 -0.113 -0.205 +0.076, k2 +0.205 +0.032 -0.107
  +0.067), international 5 of 8, US-US 1 of 8; on this basis international beats mixed in 6 of 8 cells and stays
  positive after costs in 3 of 4 k1 cells. Reading allowed (narrowed after review): on the all-configuration
  equal-notional basis, the arms whose real discovery rate exceeds the placebo (C-012: international, mixed) trade
  better than the arm that does not (US-US), and costs remove the international gross gain; on the dev-selected basis
  the arm ordering and the cost statement do not hold. Only "US-US loses" holds on both bases.
- **FIRST caveat -- non-synchronous closes:** a mixed pair compares a US close with a home-market close taken hours
  earlier; stale-price differences mean-revert mechanically, which can produce both excess cointegration and paper P&L
  that is not executable at those closes. Tested 2026-12-04 by the one-day-delayed check below: not the main source of
  the gain. The C-012 placebo's treatment of non-synchronicity is still unchecked.
- **Other caveats:** post hoc (seven-plus looks at the same holdout span); configurations are strongly dependent, so
  "share positive" is not a count of independent results; mixed trade counts are small (median per configuration k1
  116-218, k2 13-36); a capital-sim replay of one arm's trades is not that arm's share of the joint book; no DSR or PBO
  is computed for any arm. Intraday (6 pairs, 8 trades per configuration) negative throughout.
- **Review findings added 2026-12-02 (adversarial review QUALIFY):** (a) the mixed gain is concentrated in a few pairs
  -- reviewer's per-pair repricing (every 3rd configuration, T_end approximated; NOT re-derived by us): k1 split 0.5,
  top 5 of 58 mixed pairs ~ +$19.6k vs a +$10.7k mean total (the rest lose); k2 has 7 mixed pairs, 3 of them
  (KMX/GVKEY222379, OMC/GVKEY015782, TT/GVKEY220426) ~ +$11.3k of +$10.1k; the same pairs lead k1 and k2, so the cells
  and nested splits are not independent and "share positive" in k2 is ~3 pairs seen 216 times. (b) "US" means a CRSP
  identifier, not a US company: US legs of mixed pairs include foreign firms' US listings (BCS, DEO, MUFG, MT, CNI, BN)
  and ETFs (EFA, IWM); arm = count of GVKEY legs (clean_pool_identity_pairs.discovery_arm), deterministic, no
  lookahead. (c) home-market close times vary within the mixed arm (k1 GVKEY legs: EUR 15, SEK 6, CHF 5, GBP 4, AUD 2,
  JPY 1, unknown 25 incl. the top pair), so the non-synchronous-close size is unknown for many pairs. (d) C-012's mixed
  false share is open to the same artifact, so C-012 and C-015 are not independent evidence for the mixed arm. Code
  checks found nothing: gross = net + both-side costs exactly (pnl_dollar.py:309-313), seal/splits/embargo the same
  ss.* functions as C-006, reproduction gate 1e-9 in 8 cells.
- **One-day-delayed execution check (RUN 2026-12-03/04, Ross-approved; descriptive, post hoc):** the same trades, each
  leg priced at its next traded close (same hedge, side, costs, seal, splits, embargo). research/a8_delay_check.py
  (79c8d37c; verify 16/16; reproduction of a8_by_arm_gross_all 0 of 15,552 rows differ; log
  logs/a8_delay_check_20261204.log). Independent adversarial review 2026-12-04: QUALIFY; its defect (home-market
  holiday rows taken as the next close, 253 of 9,034 k1 mixed foreign-leg prices) re-derived and fixed, results
  essentially unchanged. Result: the mixed gain does NOT collapse. Per-trade gross change, unique trades, whole
  sealed-clean period (includes development data), pair-clustered SE: k1 mixed -4.19 +- 6.70 (54 pairs; mean +69.1
  -> +64.9), US-US -5.73 +- 2.99; mixed minus US-US +1.54 +- 7.34. k2 mixed -12.58 (7 pairs; no reliable SE), mixed
  minus US-US -18.3 +- 12.2. Holdout, 216 configurations, median equal-notional net Sharpe of k1 mixed
  0.151/0.105/0.036/0.036 -> 0.097/0.052/-0.019/-0.020 (splits 0.5-0.8; gross falls by about as much as US-US except
  split 0.7, 0.145 -> 0.080); k2 mixed essentially unchanged (0.397/0.307/0.160/0.490 -> 0.402/0.305/0.144/0.429).
  The carrying foreign legs are European (exchange codes 286/194/151/256 identified by the reviewer from holiday
  patterns as Euronext / London / Swiss / Stockholm; close ~4.5 h before the US), so the delay over-corrects the
  staleness; with ~56-day median holds a one-day shift is a weak lever, hence the mixed-minus-US-US comparison.
  Reading allowed: the mixed gain is not mainly a non-synchronous-close artifact; an artifact of up to about a
  quarter of it is not ruled out; in k1 the holdout net gain is ~0 after the delay at splits 0.7-0.8. Unmatched
  trades (51 k1 mixed, mean +449, mostly exiting late 2025) are excluded from both bases.
- **Pair-clustered SEs and concentration from committed code (2026-12-17):** `research/a8_delay_check_robustness.py`
  (26eb2d1d; synthetic check 8/8; CR1 pair-clustered SE, arm difference SE = sqrt(se1^2 + se2^2), top pairs by summed
  same-day gross over matched trades) reproduces every hand-computed figure above and below exactly on CachyOS
  (log logs/a8_delay_check_robustness_20261217.log; output/research/a8_delay_check_robustness.parquet).
- **Concentration (re-derived 2026-12-06 on matched trades; from committed code 2026-12-17, line above):** without its top 5 pairs (KMX/GVKEY222379,
  PARA/GVKEY024578, BN/GVKEY020067, PII/GVKEY100846, OMC/GVKEY015782) k1 mixed averages -25 $/trade (n 4,050); k2
  without its top 3 (KMX, OMC, TT) -97 $/trade (n 402). "The mixed arm's gain" is a 3-5 pair result.
- **Reproduce (CachyOS):** `python research/a8_by_arm_gross.py` (code 3b4d4e8a; stops unless the selected
  configurations' capital-sim net Sharpes reproduce summary.parquet in all 8 cells -- they did) ->
  output/research/a8_by_arm_gross_{selected,all}.parquet; log logs/a8_by_arm_gross_20261202.log.
- **Status: REPLICATED with qualifications** (independent adversarial review 2026-12-02: QUALIFY; the count error and
  the basis dependence re-derived from the log; concentration and the delay check re-derived 2026-12-06; second review
  2026-12-04 QUALIFY, adopted). Not citable as evidence of an edge in any arm.
- **Market-structure reading:** the non-synchronous-close explanation is now unlikely to be the main source (delay
  check); it still fails if the 3-5 carrying pairs are idiosyncratic (one company's story each) or if international
  legs' costs are understated (thin Compustat Global names, borrow, FX).

# CAMARF — Cross-Asset Co-Movement Arbitrage Research Framework

**In plain terms.** I set out to build a statistical-arbitrage strategy that trades pairs of assets whose prices move
together. Along the way I tested the standard way of finding such pairs, a cointegration test run over each pair's full
price history, and found that it gives false confidence: it can certify relationships that had already broken down by
the time a trader could have used them. My own strategy had the same problem. An early backtest reported an
out-of-sample Sharpe ratio of 5.2; once hindsight was removed from how pairs were chosen and errors in the profit
accounting were fixed, the edge was gone, and no strategy configuration passed a test I had registered in advance.
This repository is the full record: every result, every bug and every correction, published so that anyone can check
it or try to break it.

**Where it stands (December 2026).** The project is being written up as one paper, now in draft:
[`docs/drafts/PAPER_DRAFT_2026-12-01.md`](docs/drafts/PAPER_DRAFT_2026-12-01.md). It asks first what a point-in-time
cointegration screen can detect at all, then whether the pairs it selects can be traded. On about 42,000 daily WRDS
series (CRSP and Compustat Global, total return), planting relationships of known speed and duration into a placebo
copy of the data shows that the screen recovers fast, persistent relationships but only 3 of 240 that last two to five
years (C-012); the share of its confirmations that are false is estimated by market, and for US pairs it cannot yet be
told apart from the placebo. Under a pre-registered, point-in-time test with calendar holdouts, 0 of 8 cells pass
(C-006, Amendment 8). Every number in the paper comes from [`docs/CLAIMS_REGISTRY.md`](docs/CLAIMS_REGISTRY.md), with
the caveats that travel with it. `PAPER.md` and `PAPER_MAGNITUDE.md` are earlier drafts, kept for the record and
superseded by the draft above; the 5.2 Sharpe and every other number in them predates the fixes.

*The status notes below are kept as history; their numbers are superseded.*

> **Start here to check our work: [`docs/ERRATA.md`](docs/ERRATA.md)** — one page listing what is fixed, withdrawn
> and still open, with links to the evidence; citable claims only from [`docs/CLAIMS_REGISTRY.md`](docs/CLAIMS_REGISTRY.md).
> Since this banner was written, B2/B3 (dollar P&L, now the default), B4 (`--hedge both` removed) and the Compustat
> currency conversion are fixed (2026-09-28 → 2026-10-03); the P&L numbers below remain withdrawn until re-derived.
>
> **Current status (2026-10-05; test count updated 2026-10-19).** Every logged bug was rechecked (310 items; the full
> test suite is now 402 verification scripts, each fix with a test that fails on the old code) and an independent review attacked the fixes.
> Dollar P&L is now the default, a volume split bias in the CRSP and Compustat data was found and fixed (19% of the
> discovery liquidity gate's passes were reverse-split names), and pair discovery was re-run on the corrected data:
> 891 / 278 / 703 pairs confirmed in Tiers 1 / 2 / 3. These are discovery counts, not results -- the sensitivity run,
> the pools rebuild and the second pre-registered strategy search come first. Open problems and every fix, with
> evidence: [`docs/ERRATA.md`](docs/ERRATA.md); how to contribute and run each script: [`CONTRIBUTING.md`](CONTRIBUTING.md).
>
> **⚠ RESULTS UNDER REVISION — 2026-09-26.** A full code, citation and consistency audit found
> confirmed defects that invalidate every P&L-derived number in this document (Sharpe, DSR,
> capital-sim, luck check, quality admission), several pair-discovery results, and a number of
> statistical claims. Headline numbers below are **retained only for provenance and must not be
> cited** until re-derived. Details, finding IDs and the claim-by-claim verdicts:
> `docs/archive/audits/CODE_REVIEW_2026-09-26.md`, `docs/archive/audits/CONSISTENCY_AUDIT_2026-09-26.md` (MUST-WITHDRAW /
> MUST-QUALIFY table), `docs/archive/audits/CITATION_AUDIT_2026-09-26.md`, `docs/archive/audits/DEV_OPEN_ITEMS_LEDGER_2026-09-26.md`.
> Most consequential: backtest gross P&L includes rolling-hedge-ratio drift (on a real 2,062-trade
> sample, recorded gross +31,865 vs −983 with the hedge ratio held at entry), mixes log-spread units
> with dollar costs, and double-counts OLS/Kalman copies; pairs with different history start dates
> were never cointegration-tested in `analysis.py`'s main path; Compustat Global legs are in local
> currency; the "PIT-safe" Purity pool is selected using windows up to its build date.

**Author:** Ross W.
**Status:** Active research, mid-pivot. The production pipeline (data → analysis → ML →
backtest → statistical validation → walk-forward → report) runs end-to-end, but the
confirmed-pair universe underneath it changed materially in the last several sessions (see
"Current Results" below) and a genuinely new, more novel central thesis — point-in-time-safe
episodic cointegration confirmation vs. the standard static full-sample screen — is actively
being built and is not yet concluded. Read this file's status as "in motion," not settled.

**Update, 2026-08-24 — the episodic/methodology thesis is now promoted to its own lead paper.
Reframed again 2026-09-01 (title/thesis changed, see below) — this note updated to match, not
left stale.** `PAPER_MAGNITUDE.md` (project root) is the **lead paper**: seven independently-
verified cases where a naive full-sample cointegration screen certifies something a
practitioner isn't actually entitled to believe — multiple-testing discipline at real
~10^5-10^6-hypothesis scale, episodic-not-persistent cointegration, pair-discovery lookahead
(the sharpest single case — see that paper's §1.4/§6), SPAC NAV-clustering, jump-diffusion vs.
data-quality flags, calendar-padding artifacts, and when model complexity earns its keep.
Current title/thesis: **"Unwarranted Confidence"** — production-scale statistical arbitrage
research is dominated by unwarranted confidence, not signal discovery (superseding the
2026-08-24 "artifact management" framing, which never fit 2 of the 7 findings; see
`PAPER_MAGNITUDE.md` §11 for the full reasoning and provenance). `PAPER.md` is now the **companion,
secondary paper** — the original single-pair-set backtest writeup, re-scoped as supporting
empirical evidence rather than the sole headline. Separately, the same session found and fixed
a universe-undercount bug (several "full universe" scripts were silently sampling ~1,566-1,730
symbols against the real ~44,700-symbol merged universe) and promoted 27 new full-universe-
screened pairs into production (`output/results/1day/pairs.parquet`), bringing the live
confirmed-pair count from 2 (`KVUE/KMB@3m`, `PNC/ZION@4h`) to **29** — a real ~14.5x expansion.
Both `PAPER_MAGNITUDE.md`'s §4/§5 headline numbers and this promotion are honestly flagged as
partially provisional pending a still-in-progress corrected-scale re-run — see that paper's own
§1.2/§12/§14 for exactly what's settled vs. pending. This note is additive, per this file's own
"superseded, kept for provenance" convention below — the rest of this file has not been rewritten
to match and may still describe pre-2026-08-24 state in places; `PAPER_MAGNITUDE.md`,
`Development.md`, and `docs/HANDOFF.md` are the current sources of truth.

---

## Overview

CAMARF is an institutional-grade quantitative research framework that systematically discovers,
characterizes, and models statistical co-movement relationships across a broad multi-asset
universe, spanning cryptocurrency, foreign exchange, commodities, and futures markets alongside
a merged, near-total U.S. equity universe. (Corrected from "S&P 500" to "S&P Composite 1500" in an
earlier pass, then updated again 2026-09-01: the S&P Composite 1500 is `config.py`'s historical
default screening baseline, but the project's actual standing direction — confirmed directly by
Ross — is to use the full ~44,700-symbol WRDS-merged universe [`universe_loader.load_full_
universe()`: WRDS full US market + international GVKEY-labeled listings + yfinance + IBKR
intraday + Binance crypto] everywhere a script can, not the smaller 1500-constituent baseline.)

Concretely, the framework is built around two related, evolving questions: (1) whether
cross-asset co-movement relationships exhibit regime-dependent, volatility-normalized arbitrage
structure predictable at statistically significant rates, and (2) whether the standard way the
field screens for that structure — a single, static, full-sample cointegration test — is itself
well-calibrated across time and data depth. Question (2) has grown from a secondary finding (the "Strictness Paradox" below)
into the project's current main line of investigation: a **point-in-time-safe episodic
confirmation methodology** (rolling-window cointegration tests, joint BH-FDR corrected across
the full test family, filtered to only information a real deployment date would have had) is
being built and compared directly against the static screen, on the same universe, to measure
how much real structure the static approach misses. As of this writing that comparison is
**not yet complete** — see "Current Results" for exactly what's done vs. in progress.

Daily-and-coarser US equity/ETF data is now sourced primarily from WRDS (CRSP total-return-
adjusted, Compustat Global split-only as a disclosed fallback), which gives this project
decades of clean history instead of yfinance's comparatively short and noisier daily bars —
directly enabling the episodic methodology above. International equities and everything
intraday remain yfinance-sourced. This project serves as a primary portfolio piece for
quantitative finance program applications; the current expectation (see below) is that it
will produce two related but separate papers rather than one — the original cross-asset
backtest work, and the newer episodic-vs-static screening methodology finding.

---

## Headline Finding: The Strictness Paradox

The project's central, citable contribution is not the trading strategy itself but a
diagnosis of a failure mode in the standard cointegration-screening methodology every
prior pairs-trading paper relies on:

This project's own original headline confirmed pair **NTRS/STT** passes the production full-sample Engle-Granger test
(both directions, CRSP total return, 10,097 overlapping days from 1985) with p < 0.0001, while the identical test on
the last five years gives p = 0.599. (SHW/UNP, once quoted beside it, does not pass on CRSP data: full-sample p =
0.0606; corrected 2026-10-19.) Caution on the inference: at the effect the full sample estimates, the 5-year test has
only 18-34% power, so the recent result is weak evidence either way -- it shows a full-sample screen cannot vouch for
the present, not that the relationship has broken (D13, `research/durability_vs_currency_wrds.py`). A full-sample screen over 40–60 years of history
is effectively testing whether two price levels stayed cointegrated across decades of
M&A, sector rotation, and business-model change — a bar a genuinely tradable relationship
can fail today while still reading "confirmed." A companion observation — that full-sample
screens at long horizons (1D, 1M) reject candidate pairs at rates far below their expected
false-positive rate under the null — was initially read as evidence the EG test itself is
statistically over-conservative at those horizons. A first Monte Carlo study appeared to refute that (7.75%-12.75%
false positives vs nominal 5%), but it paired series by position rather than by date, sampled a small yfinance cache
and ran a one-direction test. Rebuilt on the production path (2026-10-19, `research/eg_null_calibration_montecarlo.py`:
full universe, calendar-aligned, both directions, max p), random null pairs are rejected at 1.50% (15m), 1.75% (1h),
3.00% (1D) and 3.25% (1M) -- at or below nominal; a one-direction test gives 6.75-8.75%. So the production screen is
not over-permissive on random pairs; whether it is too strict on real candidates (|corr| >= 0.6) is not yet measured. The durability-vs-currency conflation illustrated by NTRS/STT
is the real, load-bearing failure mode and needed no such correction — reported
here alongside the companion hypothesis (now open, not refuted: §4.2.1) rather than silently dropping it, per this
project's standing verify-before-trusting discipline.

`coint_fraction_rolling` — a scalable rolling-window stability diagnostic — and a
secondary-evidence override (corroborating borderline cases against Zivot-Andrews and
CUSUM structural-break tests) operationalize, at the ~10⁶-pairwise-test scale this
project runs at, a question formal econometrics already has tools for at the
single-pair scale (Gregory & Hansen, 1996; Hansen, 1992; Quintos & Phillips, 1993).

See `PAPER.md` for the full argument, literature review, and empirical results underlying THIS
section's Strictness Paradox finding specifically. **Update, 2026-08-24:** the episodic-vs-static
methodology finding described above is now the central thesis of `PAPER_MAGNITUDE.md` (the new
lead paper — see the top-of-file status note), expanded into a seven-pillar argument rather than
a single in-progress finding. `PAPER.md` remains the companion paper for the Strictness Paradox
and backtest-specific results.

---

## Current Results

**Current state (2026-10-15) — read before any number below.**

- **What can be cited:** only claims marked REPLICATED in `docs/CLAIMS_REGISTRY.md` (index: `docs/ERRATA.md`). On
  2026-10-10 the claims in this document were triaged (S34, Ross): 202 peripheral claims WITHDRAWN, 94 central claims
  kept and REGISTERED pending re-derivation from the rebuilt data (`docs/claims_table.csv`).
- **Data rebuilt, again.** BUG-D118 (2026-10-15): Compustat Global prices are quoted per `qunit` shares and were never
  divided by it; with stitched or redenominated listings, 698 of 15,094 international series had ~1000x one-day level
  jumps. Fixed at fetch and in the cache; remaining > 5x one-day moves now split a series into separate segments
  (commit `a8a853ec`). Earlier in October: a content-verified label → PERMNO map (BUG-D117), and the same-company rule
  extended to ADR / home-listing pairs via CCM and Capital IQ links, dual-listed-company twins and unverified legs.
- **Re-run in progress** (started 2026-10-15 on CachyOS): discovery → intraday → pools → audits → the second
  pre-registered strategy search, under pre-registration Amendment 4 (committed `27b7d4a7` before any result exists).
  The previous second pass (2026-10-14, 0 of 8 pool × split cells met the pre-registered criterion) is superseded by
  BUG-D118 and kept only for provenance.
- **Overfitting accounting** (approved by Ross): every tunable value is listed in `docs/PARAMETER_REGISTRY.csv`
  with its justification and whether it was set after seeing a result (291 still lack a recorded justification after
  the 2026-10-19 row-by-row verification, each tagged "sensitivity test owed"); the strategy search counts all N = 432 trials in its deflated Sharpe and reports PBO; data from
  2026-01-01 onward is a sealed holdout.
- **Endogeneity comparison arms** (approved 2026-10-13; they enter as comparisons, never directly into the pipeline):
  (a) DOLS / FM-OLS hedge ratios and an exactly-sized Johansen test vs OLS + Engle-Granger — validated on synthetic
  data; the real-data comparison is being re-run on the rebuilt pools. (b) Volatility bias in crisis correlations
  (Forbes-Rigobon and an exact factor-rescaled version; ~450 long-lived US CRSP stocks with complete 10-year windows):
  for the 2008 and 2009 window ends most of the jump in the share of pairs passing the prefilter is consistent with
  higher volatility (raw 4.2x / 9.7x vs 2007, 1.9x / 3.4x after rescaling to the full-sample market variance); the
  2019 -> 2020 jump (1.7x) disappears (0.9x). For windows ending 2010-2018, which also span the crisis, the rescaled
  share stays 5-17%, far above the pre-crisis level, so the rise in counts over that period is NOT explained by
  volatility. (c) S&P 500 inclusion (664 additions 1990-2023) is associated with a small rise in co-movement with
  incumbent members relative to size- and SIC2-matched non-members: +0.0118 (event-bootstrap 95% CI 0.0065-0.0172,
  not clustered by time; +0.0099 / +0.0125 with 1 / 5 controls per event). The pre-period trend (about -0.008 over
  the year, p = 0.09) and matching on size alone mean selection on the pre-inclusion run-up is not ruled out (Chen,
  Singal & Whitelaw 2016). Independent review 2026-10-15: (b) QUALIFY, (c) QUALIFY; fixes in progress (a rescaled
  null and reference-volatility sensitivity for (b); control exclusions, pre-period co-movement matching and a
  time-clustered bootstrap for (c)). Neither depends on the Compustat data.
- **Regime-claim tests corrected before re-running** (D1-D4, 2026-10-15): the episode-concentration test now treats
  confirmations that share a stock as one unit (the old test raised a false alarm, p = 0.0001, on synthetic data with
  no effect); crisis-vs-calm is tested by randomization over episodes; the gap-rule sensitivity reports a null per gap.
  Real-data results follow the discovery re-run.


**Superseded, kept for provenance:** an earlier snapshot (Session 28, 2026-07-12) reported 26
confirmed pairs (mostly @1h) and a 5.80/5.22 IS/OOS portfolio Sharpe under a yfinance-primary
daily-and-coarser data source. That entire snapshot is now **stale in a specific, disclosed way**:
switching WRDS to primary for daily-and-coarser US equity/ETF data (Session 29-30) changed the
underlying price series for a large fraction of the universe, not just added coverage, and the
confirmed-pair set it produces is materially different — this is a genuine methodology-driven
change, not a regression, but headline numbers from before this switch should not be quoted as
current. Full historical detail in `Development.md`.

**The static full-history screen's output (as of Session 30, 2026-08-03/04) was 3 pairs** —
`KVUE/KMB@3m`, `PNC/ZION@4h`, `IQV/Q@1D` — a real, large reduction from the pre-WRDS 23-26 pair
sets (PAPER.md §3/§5 carry the full accounting of why: WRDS/CRSP's cleaner, longer daily history
changes which pairs a static full-sample screen confirms, not a data-quality regression). **These 3
pairs are no longer this project's reference set, reframed 2026-08-11 (Session 31)**: they have
ZERO overlap with the PIT-safe episodic-confirmation methodology below, and real, capital-
constrained backtests (`backtest.py --capital-sim`) on them are honestly poor — `IQV/Q@1D`: 40
trades, WR=0%, Sharpe=-13986.57 (BUG-D107's 1D-timeframe fix verified this is a real result, not a
bug — the pair genuinely underperforms at 1D once actually backtestable). Full historical detail
preserved in `Development.md`/`docs/BUG_LOG.md`, not restated as current here.

**Current reference set: the point-in-time-safe episodic confirmation methodology** (WRDS
daily-and-coarser + intraday 1h/4h extensions, rolling windows, joint BH-FDR across the whole test
family) — **182 PIT-safe confirmed pairs** as of the BUG-D112-fixed adapter run, 2026-08-12 (170
WRDS/1D, 6 intraday/1h, 6 intraday/4h; `output/research/episodic_confirmed_pairs_adapter_output.parquet`).
This supersedes an earlier 454-pair count (338 WRDS/1D, 76 intraday/1h, 40 intraday/4h) that was
found to be contaminated by a candidate-generation lookahead bug (BUG-D112 — pairs could be tested,
and flagged FDR-significant, on dates before they would have genuinely qualified as a candidate;
see `docs/BUG_LOG.md`). A static full-history test structurally can't distinguish "cointegrated its
entire life" from "recently coupled" — this is the empirical basis for the episodic-vs-static
methodology thesis described above. A real, capital-constrained portfolio backtest of this
genuinely PIT-safe 182-pair set (`--capital-sim`, $100k fixed sizing): **Purity arm IS Sharpe
-0.679, OOS Sharpe -0.834** — the honest, uncontaminated result is that this universe loses money
under realistic capital constraints, both in- and out-of-sample. The Hybrid arm (mixes in the 3
non-PIT-safe standard pairs) is similarly negative (IS -0.442, OOS -1.125); the Tiered and Baseline
arms both post +1.417 IS / +0.630 OOS, but that outperformance is a capital-efficiency artifact of
which pairs trade at all, not evidence PIT-confidence tier-weighting adds risk-adjusted value (all
3 standard pairs share one tier weight at this snapshot). See `Development.md`'s Session 31
redo-execution entry and `docs/FINDINGS.md` for the full writeup.

**Backtest/statistical-validation numbers from the pre-WRDS 23-26 pair era (IS Sharpe ~5.8-8.5
depending on variant, OOS ~5.2, deflated Sharpe z~9.5 IS/2.9 OOS, distance-method comparison, tail
risk, permutation tests, capital-constrained backtesting) are preserved in full historical detail
in `Development.md` and `docs/BUG_LOG.md` (BUG-D58/59/61/62 and others) but are **not restated
here as current** — they describe a confirmed-pair universe this project no longer uses as its
production default. A fresh backtest re-run against the corrected 3-pair (or eventually
episodic/hybrid/tiered) set, once `backtest.py`'s 1D gap and the pair-source decision above are
both resolved, is the next real "current results" entry for this section — not yet available.

`Development.md`, `docs/FINDINGS.md`, and `docs/HANDOFF.md` are the sources of truth for exact
current numbers, not this file, more so now than usual given how much is actively in flux.

**Update, 2026-08-24 — a separate, DIFFERENT pair set now sits in production alongside the 182-pair
episodic set above.** A full-universe static EG+BH-FDR cascade (`research/
full_universe_eg_confirmation.py`, distinct from the episodic/PIT methodology described above —
this one is the standard static full-sample screen, just finally run against the corrected
~44,700-symbol universe instead of a narrow undercounted one) found 78 raw candidates; a real,
multi-round data-integrity vetting (structural/GVKEY duplicates, WRDS ticker/PERMNO aliases, and
a newly-characterized SPAC NAV-clustering contamination class — see `PAPER_MAGNITUDE.md` §7)
narrowed this to 27, promoted into `output/results/1day/pairs.parquet`.

**UPDATED 2026-09-13**: this 27/29-pair figure is superseded. The correlation-prefilter's own WRDS
ticker↔PERMNO self-pair/alias-duplicate check (previously applied only at promotion time, on an
already-small candidate list) was moved upstream into the correlation stage itself, catching 2,211
alias symbols (32% of all PERMNO-labeled symbols in the ~43,883-symbol universe) BEFORE
correlation — a real, substantial contamination source, not a theoretical one. The re-derived 1D
production manifest, with every same-night fix applied (candidate dedup, `MIN_OVERLAP_BY_TF`
overlap filter, WRDS alias dedup, SPAC exclusion), is now **17 pairs**. Combined with the
pre-existing `KVUE/KMB@3m`/`PNC/ZION@4h` (unaffected by this specific fix, a separate timeframe/
process), CAMARF's production confirmed-pair manifest (`research/pair_source.py`) is now **19
pairs**, not 29 — do not confuse this with the separate 182-pair *episodic* research set above
(itself now also queued for re-derivation against the corrected candidate pool, not yet done),
which is a different methodology and a different file. Full account: `Development.md`'s
2026-09-13 entries.

**UPDATED 2026-09-14/15, reconciled 2026-09-21**: the 182-pair episodic set's own queued
re-derivation above is now done. `research/wrds_deep_history_episodic_scan.py` re-run at corrected
scale (same Tier-3-only, causally point-in-time-safe methodology, against the corrected candidate
universe) produced **1,375 confirmed pairs** (`output/research/purity_pairs.parquet`), replacing
the 182-pair number throughout this section — a scale correction, not a methodology change. The
current, authoritative capital-constrained Purity-arm result on this rebuilt pool: unconstrained
Sharpe **-0.218**, capital-constrained (`--capital-sim`, $100k fixed) Sharpe **-0.7584** —
directionally the same conclusion as the 182-pair result above (negative, both legs) but not the
same number; the 182-pair Sharpes (-0.679 IS / -0.834 OOS) quoted above are superseded. Full
account: `docs/HANDOFF.md` 2026-09-14 21:38 and 2026-09-15 09:17/09:25 entries, `PAPER.md` §7.20's
own correction note.

**UPDATED 2026-09-15/21 — the negative capital-constrained result above is real, but it is not
the whole story.** A found methodology gap (`backtest.py`'s entry gate had no volatility-squeeze
or price-momentum confirmation) was built as 3 STORM comparison arms and validated with this
project's strongest statistical evidence to date: all 3 gates flip the UNCONSTRAINED Sharpe
positive (squeeze/momentum/combined: +0.35/+0.39/+0.43 IS, all confirmed OOS too), and a random-
subsample control puts all 3 gates' real Sharpe at the 100th percentile of 2,000 draws (p≈0.0000).
**A hierarchical, family-scoped Deflated Sharpe Ratio correction confirms this is not a multiple-
testing artifact**: the squeeze/momentum-gate family's own DSR is 0.9676 (n=39 trials), against a
pooled-DSR of 0.0000 across the same trial registry — the one family in this project's whole DSR
investigation where a proper correction flips the verdict. **This does not, on its own, make the
capital-constrained strategy profitable** — a dedicated luck-check tool found `--capital-sim`'s
strictly-chronological trade admission was actively picking WORSE trades than it skipped, across
all 3 gates. Replacing chronological admission with a quality-ranked scheme (rank candidate trades
within each day, admit the best first, using each gate's own empirically-best ranking direction)
fixed a real, substantial share of this: squeeze-gate's capital-constrained result is now a
genuine positive outlier vs. random chance (was the single worst possible outcome), combined-gate
similarly so, momentum-gate moved from actively harmful to neutral. Full account: `docs/
FINDINGS.md` #68-#69, #73, `PAPER.md` §7.21-§7.22.

---

## Architecture — Non-Negotiable Rules

1. **`data.py` fetches, `analysis.py` analyzes — never the reverse.** `analysis.py`
   always calls `builder.build(connect=False)` and never touches yfinance or IBKR
   directly.
2. **WRDS is primary for daily-and-coarser US equity/ETF data; yfinance covers everything
   else (intraday, international) and is the fallback.** `data_wrds.py` (manual, separate)
   fetches CRSP total-return-adjusted daily history for the whole US equity/ETF universe —
   decades deep, directly enabling the episodic PIT-safe confirmation methodology described
   above. `data.py` remains yfinance-only for intraday and international data, ~30–40 minutes.
   IBKR is a further, separate supplemental script: `data_ibkr.py` fetches 10-year deep history
   for *confirmed pairs only* (read from `confirmed_pairs_manifest.json`).
   `ibkr_supplement_reader.py` is a parquet-only reader shared by `data_ibkr.py` and
   `analysis.py` with zero `ib_insync` dependency — this keeps the IBKR fetch boundary
   fully decoupled from the core pipeline. Known exception, queued: `research/aligned_pair_loader.load_aligned_pair`
   still loads yfinance first and WRDS as the fallback.
3. **A seven-code `GapFlag` system governs all gap handling** (`NONE, FILL, NO_ACTIVITY,
   HALT, DATA_GAP, SPARSE, STRUCTURAL`). `DATA_GAP` bars are masked to NaN in every downstream
   correlation/cointegration calculation, never silently forward-filled.
4. **Every rolling-window calculation is strictly causal.** All `.rolling()` windows
   across the codebase use pandas' default trailing/right-aligned convention — no
   `center=True` anywhere — so a "252-bar window" always means the 252 bars leading up
   to and including the current point, never bars centered around it.
5. **Known biases are documented, never silently corrected away.** Current-constituent
   survivorship bias (universe is not point-in-time delisting-inclusive), Kelly-sizing
   lookahead, in-sample stop comparison, and small-n filtering are all logged to
   `output/results/bias_audit.json` with mechanism/remedy/residual-risk fields, not
   quietly patched out of the results.

---

## Pipeline

Run in this order (each stage writes its own `logs/latest/latest_run_*.log`):

```bash
python data.py                    # yfinance fetch, ~1,691 configured assets × 13 TFs, ~30-40 min
python data_wrds.py                # manual, separate: WRDS/CRSP daily-and-coarser US equity/ETF bulk fetch, primary source
python data_ibkr.py                # manual, separate: 10Y deep history for confirmed pairs only
python analysis.py                 # correlation, EG+BH-FDR, hedge ratio, OU spread,
                                    #   eigenportfolio, coint_fraction_rolling + override
python research/wrds_deep_history_episodic_scan.py   # PIT-safe episodic confirmation (WRDS daily+coarser), decades-deep rolling windows
python research/intraday_episodic_scan.py --tf both  # same methodology extended to 1h/4h (Session 31, in progress)
python ml.py                       # meta-labeling Stage 1 (Stage 2 + SHAP deferred)
python backtest.py --holdout       # event-driven Layer 1 baseline
python backtest.py --holdout --risk-parity   # best position-sizing variant
python stats.py                    # 6-section confirmatory validation stack
python wfa.py                      # walk-forward analysis, expanding + rolling
python distance.py                 # Gatev-Goetzmann-Rouwenhorst baseline comparison
python sensitivity.py              # parameter sensitivity grids
python macro.py                    # FRED macro regime context
python report.py                   # LaTeX report generator (main.tex + figures)
python reproduce.py --verify-only  # confirm every PAPER.md finding's output still exists
```

All scripts run via the project's pinned conda environment (`trading`) — see
`requirements.txt` for exact versions (pyarrow 24.0.0 specifically pinned; see
"Reproducibility" below for why this matters).

---

## Reproducibility

How to check a result yourself (updated 2026-10-03; open problems: [`docs/ERRATA.md`](docs/ERRATA.md)).

1. **Which results are citable:** only claims marked REPLICATED in [`docs/CLAIMS_REGISTRY.md`](docs/CLAIMS_REGISTRY.md).
   Each entry gives its data range, universe snapshot, exact parameters and the command that reproduces it.
2. **Environment:** Python with the versions in `requirements.txt` (the author's `trading` conda env:
   pyarrow 24.0.0 — pinned; cross-version pyarrow reads can misreport valid parquet as corrupted — pandas 3.0.3,
   numpy 2.4.6, statsmodels 0.14.6).
3. **Data:** CRSP / Compustat (via WRDS) cannot be redistributed — replication needs your own WRDS access; the code
   and SQL queries are in `data_wrds.py`. Free sources (yfinance, FRED, CFTC, Binance) are re-fetched by `data.py` /
   `macro.py` / `data_crypto.py`. The research universe is the full WRDS-merged pool
   (`universe_loader.load_full_universe()`, ~44,700 symbols: CRSP full US market, Compustat Global listings,
   yfinance, Binance); yfinance fetch windows: 1m/3m → 5 days (3m resampled from 1m), 2m → 55 days,
   5m/15m/30m → 60 days, 1h/4h → 730 days (4h resampled from 1h, session-aligned), 1D/1M → full history.
4. **Lineage:** every stage of the discovery → pools → search chain records a manifest in `output/lineage/<stage>.json`
   (seed = hash of upstream seeds, input fingerprints, code hashes and parameters; plus git commit and output
   fingerprints). `python research/pipeline_stages.py` shows which stages are up to date or stale and why;
   `python lineage.py diff <stage>` shows what changed.
5. **Tests:** `python debug/_run_all_verify.py` runs every `debug/_verify_*.py` (each fix has a test that fails on the
   old code); failing tests' full output is saved to `output/verify_runs/last_failures/`.
6. **Older findings:** `reproduce.py` maps `PAPER.md` findings to the scripts and flags that generated them; P&L-derived
   numbers in PAPER.md are withdrawn until re-derived (see the banner above).

---

## Known Biases and Limitations (documented, not hidden)

- **Survivorship bias:** depends on the path. `data.py`'s default fetch scope is the *current* S&P Composite 1500
  (survivorship-biased); discovery and research use the full WRDS-merged market (`universe_loader.load_full_universe`),
  which includes delisted securities though not completely (ticker-keyed fetches resolve to the latest PERMNO, so an
  older company whose ticker was reused can be missed; coverage is being measured, D6). Each result states which it uses.
- **Point-in-time (PIT) safety of the production pair source — the current headline
  disclosure.** Since 2026-10-19 `backtest.py` and `ml.py` default to the point-in-time pool (k = 2;
  `--full-sample-descriptive` runs the old path, labelled). Results built before that were sourced
  from the standard full-history screen, which is NOT point-in-time-safe (a real deployment at
  any past date would not have discovered or traded that same pair set — a direct PIT re-screen
  found zero pair overlap with the standing set and negative OOS Sharpe in every fold, see
  `PAPER.md` §7.3.1). A genuinely PIT-safe episodic alternative exists and finds far more real
  structure (182 BUG-D112-fixed confirmed pairs vs. 3 — corrected 2026-08-20; an earlier
  454-pair count, and before that a 647-pair count, were both later found contaminated by a
  candidate-generation lookahead bug, see BUG-D112), but is not yet wired into production —
  see "Current Results" above.
  Every research comparison arm built in Session 30 was also found to inherit this same bias
  (sourcing pairs from the same non-PIT screen), disclosed in `docs/FINDINGS.md`.
- **Kelly-sizing lookahead** and **in-sample stop comparison:** flagged explicitly in
  `bias_audit.json`, not corrected away.
- **Small-n filtering** at short timeframes (1m/3m) where limited history constrains
  statistical power — now compounded by `KVUE/KMB@3m`'s cached history being only ~7 weeks deep
  (Yahoo's 1m fetch has a hard 8-day limit; 3m is derived by resampling, so more history can only
  accumulate over real calendar time, not be fetched around).
- **No unified re-audit yet** combining a survivorship-bias-free universe, a properly
  deflated Sharpe ratio (correcting for the number of backtest variants actually run),
  and structural-break-robust cointegration testing simultaneously — an open item, see
  `Development.md`.

---

## File Map

**Production pipeline (root):**
- `data.py` — yfinance fetch pipeline (intraday + international; primary for those, fallback for US daily-and-coarser)
- `data_wrds.py` — WRDS/CRSP bulk fetch, primary source for daily-and-coarser US equity/ETF data (manual, separate)
- `data_ibkr.py` / `ibkr_supplement_reader.py` — supplemental IBKR deep-history fetch
  (manual, separate) and its parquet-only reader
- `analysis.py` — full co-movement/cointegration analysis pipeline
- `ml.py` — meta-labeling spread-resolution classifier (Stage 1)
- `backtest.py` — event-driven backtest engine, Layer 1 baseline + STORM variants
- `stats.py` — six-section statistical validation stack
- `wfa.py` — walk-forward analysis
- `distance.py` — Gatev-Goetzmann-Rouwenhorst distance-method baseline
- `sensitivity.py` — parameter sensitivity grids
- `macro.py` — FRED macro regime context
- `report.py` — LaTeX report generator
- `reproduce.py` — maps every `PAPER.md` finding to its generating script;
  `--show-provenance` prints the data test range this run's numbers are drawn from
- `config.py` — all configuration parameters
- `universe_loader.py` — the canonical `load_full_universe()` merge (WRDS + yfinance + Binance +
  IBKR, ~44,700 symbols); every script claiming universe-wide coverage must route through this,
  not a private loader — see `CONTRIBUTING.md`'s standing project principles
- `seed_sp_caches.py` — standalone S&P 400/600 constituent cache seeder
- `deflated_sharpe.py` — Deflated Sharpe Ratio (Bailey & López de Prado 2014),
  correcting the headline Sharpe for the number of backtest variants actually tried
- `absorption_ratio.py` — Kritzman-Li-Page-Rigobon (2011) rolling systemic-risk
  measure, reusing the eigenportfolio/PCA machinery already built for pair confirmation
- `trial_registry.py` — shared append-only trial log `deflated_sharpe.py` reads from;
  every `backtest.py` run records its own Sharpe here automatically
- `cvar.py` — historical CVaR/Expected Shortfall on portfolio-level daily P&L
- `pit_wfa.py` — point-in-time, portfolio-wide walk-forward analysis
- `portfolio_sim.py` — capital-constrained, mark-to-market portfolio replay; wired into
  `backtest.py` via the opt-in `--capital-sim` flag
- `fresh_holdout_compare.py` — compares candidate mechanisms for a genuinely fresh,
  never-re-examined holdout slice (time-based, pair-based, and combined)
- `survivorship.py` — S&P 500 historical constituent-change scraper
- `gics.py` — GICS sector tag builder
- `earnings.py` — earnings-date fetch/cache for `backtest.py --storm-earnings-blackout`
- `options.py` — options-overlay comparison arm (not part of the core production pipeline)
- `run_storm_grid.py` — full 2⁴ factorial grid over the STORM variant flags
- `run_verify_suite.py` — runs every `debug/_verify_*.py` synthetic test, one pass/fail summary

**`research/`** — standalone diagnostic/comparison scripts, not part of the production
pipeline; each tests exactly one claim with its own synthetic verification under `debug/`.
Includes `filter_ablation.py` (counterfactual backtest of pairs each pipeline filter
excludes, via `backtest.py --pairs-override`), `era_decay_replication.py` (Do & Faff
2010-style era-split replication on CAMARF's own confirmed pairs),
`coint_frac_window_grid.py` (window-length and joint window/threshold grid search over the
rolling-stability diagnostic, with an out-of-sample overfitting guard), and
`cross_session_leadlag.py` (overnight-gap and cross-timezone lead-lag, distinct from the
already-tested and rejected same-session case).

**PIT-safe episodic confirmation family** (Sessions 30-31, the project's current main line of
work — see "Overview"/"Current Results" above): `wrds_deep_history_episodic_scan.py` (WRDS
daily-and-coarser, decades-deep rolling-window EG+joint-BH-FDR confirmation, causal
`episodic_bhfdr_confirm_asof` variant), `intraday_episodic_scan.py` (same methodology extended
to 1h/4h, in progress as of this writing), `intraday_episodic_window_sensitivity.py` (empirical
test of window/step sizing — see `docs/FINDINGS.md` #22 — rather than a guessed constant),
`pit_pair_discovery.py` (drop-in PIT-safe replacement for `ml._discover_confirmed_pairs()`),
`episodic_pairs_adapter.py` (builds `backtest.py --pairs-override`-compatible rows from the
episodic-confirmed set, respecting the same train-only-scalar PIT discipline as `pit_wfa.py`),
`structural_break_onset_detection.py` (per-pair coupling/decoupling onset dates via
Quandt-Andrews/Chow-test break detection, the mechanism behind "recently coupled vs. always
cointegrated").

**`debug/`** — ad-hoc scratch utilities plus `_verify_*.py` synthetic proofs cited
throughout `Development.md`. `synthetic_pair_factory.py` is the shared, reusable
generator underlying most of them — 12 independently-togglable known-ground-truth factors
(cointegration, lead-lag, structural breaks, gaps, contamination, jumps, volatility regime,
episodic/time-varying cointegration schedules, PIT index-membership spells, ADV liquidity
regime, GVKEY/ticker-collision duplicate identities) — write a new synthetic test against this,
not a bespoke one-off generator.

- `logs/latest/latest_run_*.log` — auto-generated structured run summaries, one per script

---

## Documentation Map — which file to read for what

This project keeps several documents with deliberately different jobs. Reading the wrong
one for what you're trying to do is the most common way to end up with a stale or
misleadingly-narrow picture — use this table to pick the right one first:

| Document | Read this when you want... | Kept current how |
|---|---|---|
| **`README.md`** (this file) | A first-pass overview: what the project is, the headline finding, how to run the pipeline. Not the source of truth for exact current numbers — those drift between pipeline runs faster than this file gets touched. | Spot-checked each session, not rewritten each run |
| **`CLAUDE.md`** | Fast orientation for picking the project back up: non-negotiable architecture rules, known-resolved issues (don't re-suggest these), working-style conventions, and a condensed "Current State" pointer to the latest full session in `Development.md`. The file every session should read FIRST. | Updated every session |
| **`PAPER_MAGNITUDE.md`** | **The lead paper** (since the 2026-08-24 two-paper split): "Unwarranted Confidence" — seven independently-verified cases where a naive full-sample cointegration screen certifies something a practitioner isn't actually entitled to believe, at real ~44,700-symbol production scale. §6 (pair-discovery lookahead, a negative PIT-backtest result) is the sharpest single case. | Living draft, updated as findings land; council-reviewed at milestones |
| **`PAPER.md`** | **Companion/secondary paper** (re-scoped 2026-08-24) — the original single-pair-set backtest writeup (durability-vs-currency framing, the Layer 1/2 event-driven backtest, the 5.24 OOS Sharpe headline), a self-contained empirical demonstration that `PAPER_MAGNITUDE.md`'s methodology has teeth, scoped to CAMARF's own confirmed set. Shares machinery with the lead paper by cross-reference, not duplication. | Updated when a finding is verified and belongs in the core narrative |
| **`docs/FINDINGS.md`** | Full-depth writeups of every OTHER verified, honest finding — comparison arms, robustness checks, negative results — that isn't load-bearing for `PAPER.md`'s central claims but is still real, checked work worth citing. Nothing here is hidden; it's organized by relevance to the thesis, not by confidence or quality. | Updated alongside `PAPER.md` §7.15 |
| **`Development.md`** | The canonical, full project memory — every session's log, the complete `BUG-D` registry, design rationale, and the honest record of what was tried and reverted (not just what was kept). The place to look if you need to know *why* something is built the way it is, or whether an idea was already tried and abandoned. | Append-only, every session |
| **`docs/BUG_LOG.md`** | A one-line-per-entry index into `Development.md`'s full bug registry — find a specific `BUG-D`/`BUG-A` number's summary and exact line pointer without reading the full narrative. Pure index; every write-up still lives only in `Development.md`. | Updated alongside each new bug entry |
| **`docs/HANDOFF.md`** | A point-in-time directive written at the end of a specific session, addressed to whichever session picks the project up next — a punch list of what to verify, not a reference document. Expect it to describe a specific past moment, not the current state. | Written once per handoff, not maintained afterward |
| **`CONTRIBUTING.md`** | How to actually run, modify, and validate the codebase — environment setup, the pipeline command sequence, the "STORM variant" pattern for adding a new backtest comparison arm, where bias documentation and synthetic verification tests live. | Updated when the development workflow itself changes |
| **`docs/research/*.md`** | One-off research memos that inform but aren't part of the paper narrative — e.g. a conceptual-framing writeup, a library/tooling survey. Dated filenames; read the specific one relevant to what you're investigating, not as a set. | Written once per research question, not maintained afterward |

If you're only reading one file to get oriented: `CLAUDE.md`. If you're trying to understand
a specific number in `PAPER.md`: `reproduce.py --list` maps it to the script that generated
it; if that number isn't in `PAPER.md` at all, check `docs/FINDINGS.md` before assuming it doesn't
exist.

---

## Dependencies

See `requirements.txt` for exact pinned versions. Core stack: `yfinance`, `wrds` (primary
source for daily-and-coarser US equity/ETF data, Session 29+ — was missing from
`requirements.txt` entirely until 2026-08-08 despite being an active import in
`data_wrds.py`, found and fixed while updating this file), `ib_insync` (supplemental only),
`pandas`/`numpy`, `statsmodels` (EG/Johansen/KPSS), `scikit-learn`, `hmmlearn`, `scipy`,
`pyarrow==24.0.0`, `arch` (GARCH), `xgboost`.

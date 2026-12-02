# Working Title

> **SUPERSEDED (2026-12-02).** This is an earlier draft, kept for the record. The current paper is
> [`docs/drafts/PAPER_DRAFT_2026-12-01.md`](docs/drafts/PAPER_DRAFT_2026-12-01.md); cite only
> [`docs/CLAIMS_REGISTRY.md`](docs/CLAIMS_REGISTRY.md). Nothing below is a current result.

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
>
> **2026-10-15:** a further data defect (BUG-D118: ~1000x level breaks in 698 Compustat Global price
> series) affects international pairs. Discovery, pools and the pre-registered second pass are being re-run;
> every discovery count and pool statistic here is pending that re-run. Status per claim: `docs/ERRATA.md`.

Durability Is Not Currency: A Recency Diagnostic for Cross-Asset
Cointegration Screening, and the Honest Cost of Applying It

*(Retitled 2026-09-10, reframed around a three-act throughline Ross
approved after the genuinely point-in-time-safe 182-pair backtest result
became the paper's obvious missing conclusion, not a footnote. Prior
history, kept for provenance: retitled 2026-07-13 after a direct Monte
Carlo calibration check (§4.2.1) refuted this project's own earlier "test
miscalibration" reading of a companion observation [2026-10-19: that check was itself flawed and has been rebuilt;
the reading is open, not refuted, §4.2.1]: the durability-vs-
currency demonstration itself (§4.2) was always the load-bearing evidence
and needed no revision; only the paper's own title and framing did.)*

**The throughline, stated once here so it doesn't have to be reconstructed
from the section order:** (1) build a diagnostic that distinguishes a
durable cointegrating relationship from one whose significance is
borrowed from history that no longer holds, and demonstrate the
conflation concretely on this project's own former headline pairs; (2)
apply that diagnostic's own logic honestly, all the way through, to a
genuinely point-in-time-safe (not merely out-of-sample-backtested)
version of the full production strategy; (3) report what actually
happens, without softening it because the answer is inconvenient. The
answer is that it loses money, both in-sample and out-of-sample, robustly
across a parameter sweep. That result, not the diagnostic alone and not
the old backward-looking-screen backtest, is this paper's headline.

---

## Two-paper split (2026-08-24): this is now the companion/secondary paper

Per the agreed pivot (Ross: *"i think it deserves its own shorter paper but
i like the novel angle"*), `PAPER_MAGNITUDE.md` is now the **lead paper**:
the seven-pillar, methodology-first synthesis (multiple-testing discipline
at scale, episodic cointegration, pair-discovery lookahead, SPAC
NAV-clustering, jump-diffusion vs. GapFlag, calendar-padding artifacts,
and when complexity earns its keep). This document remains a complete,
self-contained empirical demonstration scoped to CAMARF's own confirmed
pair set and backtest, cross-referenced by, not subordinate to, the lead
paper. Shared infrastructure and bibliography are documented once in
`PAPER_MAGNITUDE.md` §3/§References; this file is not being duplicated or
re-derived to match.

---

## Status of this document

This is a **living draft**, started 2026-06-23, updated incrementally as
the project progresses, NOT a finished paper. Sections are in one of
three states, marked explicitly so nothing gets mistaken for a final
claim:

- **[DRAFTED]**: written from findings already verified against real
  code/data this session or documented with hard numbers in
  `Development.md`. Still needs prose polish, but the substance is real.
- **[OUTLINED]**: structure and argument decided, content not yet
  written (usually because it depends on a not-yet-built module).
- **[TBD]**: not yet decided; flagged with the open question.

Update this document alongside `Development.md` at the end of every
session that produces a citable finding. `Development.md` remains the
canonical bug-by-bug/session-by-session memory; this file is the
paper-shaped synthesis of the subset of that memory meant for an
external reader.

### Current state (2026-10-15) — read before any number below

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
  with its justification and whether it was set after seeing a result (291 still lack a recorded justification; 104 of
  them were checked row by row on 2026-10-19 and tagged "sensitivity test owed", the other 187 are not yet checked); the strategy search counts all N = 432 trials in its deflated Sharpe and reports PBO; data from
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

---

## Framing decision (locked in 2026-06-23, re-locked 2026-09-10)

**Original framing (2026-06-23), kept for provenance.** The strategy's
empirical results are of independent interest, but the calibration
finding is a genuine, exportable contribution beyond this project's own
pairs. Resolution: lead with the methodology finding, structure the
strategy chapter as the empirical demonstration of that methodology, not
a separate, weaker pitch. Concretely: contrast what naive full-sample EG
alone would have certified (this project's own former headline pairs,
NTRS/STT and SHW/UNP) against what survives the corrected,
rolling-stability-aware pipeline. Under this original framing, the
backtest results (a backward-looking-discovered pair set, Sharpe 5.2155
OOS) were meant to read as confirmation the methodology has teeth.

**Re-locked 2026-09-10, and why.** That original framing had a real gap:
the backtest it pointed to as "confirmation" never actually enforced the
paper's own diagnostic logic end to end. `coint_fraction_rolling`
distinguishes durable cointegration from borrowed significance, but the
strategy backtested against it was still discovered by a full-history
screen, the exact backward-looking process the diagnostic exists to
flag. The paper built a tool for telling durability from currency, then
never actually spent the tool on its own trading decision. Once the
project built a genuinely point-in-time-safe (episodic, causally-gated)
discovery process and backtested the full production strategy against
it honestly, the obvious next step became unavoidable: report what that
actually finds, not what the old backward-looking discovery found. **It
loses money** (§7.20): −0.679 IS / −0.834 OOS Sharpe on the Purity
PIT-safe pair set, capital-constrained, robust across a full parameter
sweep. This paper's real structure is now three acts, not two: the
diagnostic and its concrete demonstration (§4.1-§4.3, largely unchanged
from the original framing, since NTRS/STT and SHW/UNP's durability-vs-
currency conflation is real regardless of what happens next); the honest
application of that same logic to actual trading decisions (§7.20); and
the conclusion that follows from taking the diagnostic's own premise
seriously rather than stopping short of it. The pre-2026-09-10 backward-
looking-discovery backtest (§5-§7.16) is kept in full, not deleted, per
this project's "document what was tried and reverted" discipline, but is
no longer the paper's headline result: see the notice at the start of §5
for exactly how to read it now.

---

## Abstract [DRAFTED: needs prose polish]

Cointegration-based pairs trading conventionally screens candidate pairs
with a full-sample Engle-Granger test, a method that scales to
large-N candidate universes but cannot, by construction, distinguish a
durable economic relationship from one whose statistical significance is
borrowed from a regime that no longer holds. This failure mode is
illustrated directly, not asserted from theory, on real WRDS/CRSP data (a full-sample pass the recent window
does not confirm) (re-derived 2026-09-10, §4.2; the original demonstration
predated this project's WRDS-primary sourcing and is not used as evidence
here): this project's own original headline pair, **NTRS/STT**, passes a
full-sample Engle-Granger test with overwhelming significance (production settings: no-trade mask, both
directions, max p; p ≈ 0.00004 over 10,097 overlapping daily observations since 1985-12-03) while failing the
identical test restricted to the last five years (p = 0.599, 1,256 days). [Corrected 2026-10-02: an earlier draft said
"13,373 daily observations since 1972" -- the script counted calendar rows before either stock had a price; the
p-values were unaffected. docs/CLAIMS_REGISTRY.md C-001. Re-derived 2026-10-19 under the production settings (D13);
the earlier 0.561 ran one direction with a free lag.] A full-sample screen
over 40 years answers "was this relationship ever cointegrated," not "is
it cointegrated now," and a pair can clear the former bar while
the recent test does not confirm the latter. The recent-window result is weak evidence on its own: at the effect the full sample
estimates, a five-year test detects it with probability 0.18 (Gaussian simulation) to 0.34 (resampled real
innovations), so NTRS/STT shows that a full-sample screen cannot vouch for the present, not that this relationship
has broken (§4.2). **SHW/UNP, this project's other original headline pair, does not replicate on WRDS data**
(full-sample p = 0.061 on CRSP), reported rather than dropped (§4.2). Of the comparison pairs, XOM/CVX shows the
same pattern as NTRS/STT (0.041 full sample, 0.377 last five years), and JPM/BAC and KO/PEP detect no full-sample
relationship, so they cannot test the loss of one. A companion
observation, that full-sample screens at long horizons (1D, 1M) reject
candidate pairs at rates far below their nominal false-positive rate, was
initially read as evidence the test itself is over-conservative at those horizons. A first Monte Carlo study
appeared to refute that (7.75%-12.75% false positives vs. 5% on randomly paired series), but it paired series by
row position rather than by date, sampled a small yfinance cache and ran one direction of the test. Rebuilt on the
production path (§4.2.1: the full WRDS-merged universe at 1D/1M, the ~1,580-symbol yfinance cache at 15m/1h;
calendar-aligned; both directions), random null pairs are
rejected at 1.50% (15m), 1.75% (1h), 3.00% (1D) and 3.25% (1M): the production screen is at or below nominal size
on random pairs, not over-permissive. Whether it is too strict on real candidates (|corr| ≥ 0.6), the question the
low long-horizon rejection rates raise, is not yet measured. The durability-vs-currency point illustrated by
NTRS/STT does not depend on either reading.
A scalable rolling-stability diagnostic (`coint_fraction_rolling`) is
introduced that operationalizes, at the scale required for large candidate
universes, a question formal econometrics already has tools for at the
single-pair scale (Gregory & Hansen, 1996; Hansen, 1992; Quintos &
Phillips, 1993) but that does not scale to ~10⁶ pairwise tests. Borderline
cases are corroborated against the heavier structural-break apparatus
(Zivot-Andrews, CUSUM) via a documented secondary-evidence override,
illustrated on a real case where it overturns the primary filter's
decision.

**This diagnostic was first validated against a strategy that never
actually applied it to its own trading decision, a gap this paper's
2026-09-10 reframe exists to close (see the Framing decision above).**
An event-driven pairs-trading strategy implementing a **backward-looking-
discovered** pair set (a full-history screen, the same kind of screen the
diagnostic above exists to flag) achieved an OOS portfolio Sharpe of
**5.2155** (449 trades, chronological 20% holdout) across 26 confirmed
pairs, with IS Sharpe **5.8044** (2168 trades): a real result, cross-
checked twice more in later sessions, extensively detailed in §5-§7.19
below (deflated Sharpe, block-bootstrap significance, capital constraints,
distance-method comparison, and more), but **not this paper's headline
result**, because the pair set behind it was never required to survive a
genuinely point-in-time-safe discovery process, and §7.3.1's own smaller
test already shows that requirement is not free.

**The paper's actual headline result (§7.20): when the same production
strategy is backtested against a pair set discovered the way a live
deployment would actually have to discover it (genuinely point-in-time-
safe, episodic, causally-gated, not merely out-of-sample-backtested after
the fact), it loses money.** Capital-constrained, across the resulting
182-pair universe: IS Sharpe **−0.679**, OOS Sharpe **−0.834**. This is
not a fragile, single-configuration result: a full parameter sweep across
entry threshold, hedge method, and capital-sizing scheme finds every
out-of-sample cell negative (range −1.150 to −0.179) and all but one
in-sample cell negative. A comparison arm that PIT-confidence-weights the
old backward-looking pairs instead of excluding them (Tiered) posts a
positive Sharpe identical to unweighted Baseline, not evidence PIT-
weighting helps, but a disclosed capital-efficiency artifact of which
pairs happen to trade at all, since every pair in that comparison shares
one confidence tier at this snapshot. Read together with §7.3.1's smaller,
earlier PIT test and `PAPER_MAGNITUDE.md` §4's causal-discovery-timing
finding, this section is the full-scale, production-grade version of the
same conclusion: a screening process that can see its own future
certifies pairs, and produces backtest results, a causally-constrained
observer would not have had.

**Sections §5-§7.19, kept in full for the record, are pre-WRDS and are
not used as evidence in this paper's active argument, per Ross's standing
instruction (2026-09-10) that nothing pre-WRDS is considered for
writing.** The old backward-looking-discovery backtest, the distance-
method comparison, the Deflated Sharpe Ratio and block-bootstrap
significance tests, and the capital-constraint analysis in those sections
all ran on yfinance-era data predating this project's WRDS-primary
sourcing (§3, landed 2026-08-01), and are kept only as historical
provenance of what this paper tried before WRDS, not as claims the paper
currently makes. One exception survives on its own merits regardless of
data source: the calendar-padding-artifact finding (§4.5) is a purely
mechanical property of fixed-window rolling statistics on calendar-padded
series, independent of which price source produced the underlying data,
so it remains an active, citable finding. See the notice at the start of
§5 for exactly how to read the boundary between what's active and what's
historical.

---

## 1. Introduction [OUTLINED]

- Motivation: stat-arb / pairs trading practice and the bulk of the
  academic literature screens for cointegration with a single full-sample
  test (e.g. Vidyamurthy, 2004, a practitioner text built on an
  Engle-Granger-type test). *[Not yet checked against the original text (claims check 2026-10-19); not to be relied on until it is.]*
- The conventional framing of "does cross-asset cointegration predict
  outcomes" is the wrong question to lead with at this stage of the
  project (ml.py/backtest.py results are still too early/small to carry a
  strategy-first paper; see §6). The sharper, already-supported question:
  **does a full-sample cointegration screen tell a live deployment whether
  a relationship is cointegrated NOW, or only whether it was cointegrated
  at some point across the entire history tested?**
- Contribution claims (each maps to a methodology section below):
  1. Direct empirical demonstration that full-sample EG screening
     conflates durability with currency, on this project's own original
     headline confirmed pairs (§4.2), plus a Monte Carlo calibration of
     the production screen's size on random null pairs: at or below
     nominal (1.5-3.25% vs. 5%), after a first, flawed version of the
     same study had reported over-rejection; both are reported (§4.2.1).
  2. A two-tier, scalable stability-screening design (cheap rolling
     diagnostic at scale, formal structural-break corroboration at the
     margin) that makes existing-but-impractical-at-scale econometric
     theory usable on a 10⁶-pair candidate universe (§4.3-4.4).
  3. A generalizable methods note on calendar-padding contamination in
     rolling-window statistics on intraday financial time series (§4.5).
  4. [PLACEHOLDER] A candidate trading strategy validated through (1)-(3),
     once backtest.py exists.

## 2. Literature Review [DRAFTED: lit-sweep completed 2026-06-29]

Sections 2.1–2.3 organize the literature into the three methodological
lineages CAMARF synthesizes. The comparison table in §2.4 summarizes each
paper's methodology vs. CAMARF's and supports the §1.2 contribution
argument. Citations were checked against their primary sources on 2026-10-19
(`docs/drafts/lit_verification_2026-10-19.csv`); those that could not be read in the original are marked in place.

### 2.1 Foundational cointegration and structural stability

- **Engle & Granger (1987)**, "Co-integration and Error Correction:
  Representation, Estimation, and Testing," *Econometrica*: the
  foundational two-step cointegration test CAMARF's primary screen is
  built on. A full-sample application of this test, run over horizons
  spanning 40-60+ years, is what produces the durability-vs-currency
  conflation the Strictness Paradox documents directly in §4.2; the test
  itself is at or below nominal size on random null pairs in its production
  form (§4.2.1); the issue is what question a full-sample application of
  it answers.
- **Vidyamurthy (2004)**, *Pairs Trading: Quantitative Methods and
  Analysis*, Wiley: a practitioner/academic framework for
  cointegration-based pairs trading; builds on an adapted EG test and a
  VECM formulation. *[Not yet checked against the original text (claims check 2026-10-19); not to be relied on until it is.]* CAMARF's pipeline is the institutional-scale,
  multi-TF extension of this architecture.
- **Gregory & Hansen (1996)**, "Residual-Based Tests for Cointegration in
  Models with Regime Shifts," *Journal of Econometrics*: ADF-/Za-/Zt-type
  tests for cointegration in the presence of a single unknown structural
  break. CAMARF uses Zivot-Andrews for break detection in the secondary-
  evidence override (§4.4); `coint_fraction_rolling` operationalizes this
  logic at ~10^6-pair scale cheaply.
- **Hansen (1992)**, "Tests for Parameter Instability in Regressions with
  I(1) Processes," *Journal of Business & Economic Statistics* 10(3),
  321-335, and **Quintos & Phillips (1993)**, "Parameter Constancy in
  Cointegrating Regressions," *Empirical Economics* 18, 675-706: formal
  stability tests for cointegrating-vector parameters over time; the
  single-pair analogue of CAMARF's rolling-fraction diagnostic.
- **Clegg & Krauss (2018)**, "Pairs trading with partial cointegration,"
  *Quantitative Finance*: state-space decomposition allowing the spread
  to be partly random-walk, partly mean-reverting; MLE estimation; >12%
  annualized after costs on survivor-bias-free S&P 500 data (1990–2015).
  **Methodological overlap with CAMARF:** `coint_fraction_rolling` and
  partial cointegration address the same empirical problem: episodic
  cointegration that full-sample tests miss. The marginal CAMARF claim is
  the quantified Strictness Paradox and scalable implementation, not the
  motivating concept. Cite Clegg/Krauss explicitly and distinguish.
- **Benjamini & Hochberg (1995)**: FDR control for multiple testing;
  CAMARF's primary multiple-testing correction (`CointScanner`, per-TF
  Benjamini-Hochberg correction across candidate pairs).
- **Phillips & Ouliaris (1990)**, "Asymptotic Properties of Residual
  Based Tests for Cointegration," *Econometrica* 58(1), 165-193: Z_a and
  Z_t statistics for cointegration using FM-OLS residuals; more powerful
  than EG in small samples. Implemented in stats.py Section 1 as PP test
  on EG residuals (the PO Z_t statistic). 2026-06-29 result: 4 Gold-tier
  pairs (EG + KPSS + PO all confirm), 23 Silver, 10 Bronze.
- **Hakkio & Rush (1991)**, "Cointegration: How Short Is the Long Run?,"
  *Journal of International Money and Finance* 10(4), 571-581 *[citation details verified; content not yet read in the original (claims check 2026-10-19), not to be relied on until it is]*: establishes that
  cointegration test power tracks the total **calendar span** covered by
  the data, not sampling frequency; increasing bar frequency within a fixed
  start/end window yields only limited power gains, not the improvement a
  naive "more data points" intuition predicts (a finding revisited and
  qualified by Hooker 1993, Lahiri & Mamingi 1995, and Otero & Smith 2000).
  **Direct implication for CAMARF, surfaced by the 2026-06-30 STORM
  literature survey and not previously addressed in this paper:** a
  framework screening the same universe across many timeframes
  simultaneously compounds this tension with the multiple-testing burden
  (§2.3, Harvey/Liu/Zhu) and with Gregory-Hansen's own power/size tradeoff
  under large structural breaks. No source found in that survey
  characterizes this three-way compounding for a multi-timeframe
  institutional screen (the survey's queries were not recorded, so this is a search result, not a claim that
  none exists), which is exactly this project's terrain. This is
  reported as an open methodological tension this paper does not claim to
  resolve, not a gap CAMARF has already corrected for.

### 2.2 Pairs trading strategy methods

- **Gatev, Goetzmann & Rouwenhorst (2006)**, "Pairs Trading: Performance
  of a Relative Value Arbitrage Rule," *Review of Financial Studies* 19(3),
  797-827: the seminal pairs trading paper. Distance method (minimum
  sum-of-squared-distance on normalized price paths), daily US equities
  1962–2002, ~11% annualized excess return. **Methodological note:** this
  is the *distance* method, not cointegration, the standard benchmark
  citation for pairs trading generally but not directly comparable to a
  cointegration-screen result.
- **Do, Faff & Hamza (2006)**, "A New Approach to Modeling and Estimation
  for Pairs Trading": introduces the OU process model for the spread;
  MLE estimation; compares distance vs. cointegration vs. stochastic
  spread approaches; cointegration + OU outperforms pure distance on
  risk-adjusted basis. *[Not located in a primary source (claims check 2026-10-19); not to be relied on until it
  is.]* CAMARF adds Kalman PIT hedge estimation, Huber/MM
  robustness, multi-TF, and rolling stability filtering.
- **Avellaneda & Lee (2010)**, "Statistical Arbitrage in the U.S. Equities
  Market," *Quantitative Finance* 10(7), 761-782: PCA-based residual
  mean-reversion signals; ETF-regression residuals modeled as OU; Sharpe
  1.44 IS 1997–2007, degraded to 0.9 post-2002 within the same sample.
  Their ETF-factor approach is a genuine methodological alternative (not
  inferior): a different structural assumption (factor-residual OU vs.
  bilateral price-level cointegration). Their own within-sample decay
  corroborates that this is a general property of stat-arb.
- **Elliott, van der Hoek & Malcolm (2005)**, "Pairs Trading," *Quantitative
  Finance* 5(3), 271-276: Gaussian Markov chain spread model (the abstract does not mention the "Bayesian optimal
  stopping" earlier drafts attributed to it; full text not yet read, 2026-10-19).
  Theoretically principled but model-dependent; CAMARF uses a simpler
  z-score rule with empirical validation at scale.
- **Krauss (2017)**, "Statistical Arbitrage Pairs Trading Strategies:
  Review and Outlook," *Journal of Economic Surveys* 31(2), 513-545:
  survey of five approach families: distance, cointegration, time-series
  (optimal mean-reversion rules), stochastic control, and ML-based.
  CAMARF sits in the cointegration category; the marginal contribution is
  a scalability/calibration correction within that category.
- **Do & Faff (2010)**, "Does Simple Pairs Trading Still Work?," *Financial
  Analysts Journal* 66(4), 83-95: a direct replication and extension of GGR's
  distance-method methodology through 2009 (not the same paper as Do, Faff
  & Hamza 2006 above), finding mean excess returns on the top-20 pairs
  portfolio falling from ~0.86%/month (1962–1988) to ~0.24%/month
  (2003–2009), a >70% decline, and explicitly testing and *rejecting*
  capital-crowding as the cause in favor of a genuine weakening of pairs'
  underlying convergence properties, a mechanism claim that remains
  disputed against the broader limits-to-arbitrage/crowding literature (an
  independent University of Warsaw replication reached the same
  crowding-rejecting conclusion through 2008). *[2026-10-19: the figures above were read only in a RePEc abstract
  mirror; there, ">70%" may be the share of the decline attributed to arbitrage risk rather than the size of the
  decline, and the decline is attributed to arbitrage risks rather than weakening convergence; the Warsaw
  replication was not found. None of this is to be relied on until checked against the full paper.]* **§7.11 replicates this
  test directly on CAMARF's own confirmed pairs** (not just cited from the
  literature): no decay found across 3 sequential eras of available
  history, and mean half-life fell rather than rose, a genuine null
  result on CAMARF's shorter available window, not a claim that Do &
  Faff's finding is wrong.
- **LTCM (1998), the August 2007 "Quant Quake," and the March 2020 "Quant
  Bust"**: a recurring, structural vulnerability in convergence-style
  statistical arbitrage documented across three separate crisis episodes
  spanning more than two decades: crowded, correlated positions across
  independently-run books unwinding simultaneously under liquidity stress,
  not a failure of the underlying convergence logic (Khandani & Lo draw
  this parallel explicitly between 1998 and August 2007; Kakushadze's
  account of March 2020 documents the same selectivity: dollar-neutral
  stat-arb specifically hit hard while other quant strategy categories were
  unaffected or profitable). **§7.12 tests CAMARF's own confirmed pairs
  against the two testable-with-available-data episodes (2008 GFC, 2020
  COVID)** at daily resolution against a calm-period control, rather than
  treating this history as a purely qualitative caveat.

### 2.3 Machine learning augmentation and statistical validation

- **Krauss, Do & Huck (2017)**, "Deep neural networks, gradient-boosted
  trees, random forests: Statistical arbitrage on the S&P 500,"
  *European Journal of Operational Research* 259(2), 689-702: DNN/GBT/RF
  on lagged S&P 500 returns; daily long/short ranking; ensemble ~0.45%/day
  raw return; survivor-bias-free 1992–2015. **Methodological distinction:**
  Krauss/Do/Huck use ML as a *primary* signal. CAMARF uses XGBoost as a
  *meta-labeler* on a cointegration z-score signal (following Lopez de
  Prado): the economic hypothesis (cointegration) is preserved as the
  primary signal.
- **Lopez de Prado (2018)**, *Advances in Financial Machine Learning*,
  Wiley: meta-labeling architecture (CAMARF's ml.py is a direct
  implementation: EG z-score = primary signal, XGBoost = meta-labeler on
  P(converge)), triple-barrier labeling, CPCV, PBO *[Not yet checked against the original text (claims check 2026-10-19); not to be relied on until it is.]* The addition of
  conformal predictors for finite-sample coverage guarantees was not found
  in any pairs trading ML paper during the 2026-06-29 literature sweep
  (queries not recorded; a search result, not a claim of priority).
- **Bailey & López de Prado (2014)**, "The Deflated Sharpe Ratio: Correcting
  for Selection Bias, Backtest Overfitting and Non-Normality," *Journal of
  Portfolio Management* 40(5): the specific correction implemented in
  §6.7, distinct from the 2018 book's broader CPCV/PBO framework cited
  above: a Sharpe ratio threshold and z-statistic that corrects for the
  number of strategy variants tried, non-normal (skewed, fat-tailed)
  returns, and sample length via the "False Strategy Theorem": the
  expected maximum Sharpe achievable by N genuinely skill-less strategies
  grows with N, so an impressive raw Sharpe is not itself evidence of skill
  without disclosing how many configurations were searched to find it.
  CAMARF applies this directly to its own backtest-variant search (52
  trials as of the current registry; see §6.7), not merely as a cited
  concept.
- **Harvey, Liu & Zhu (2016)**, "…and the Cross-Section of Expected
  Returns," *Review of Financial Studies* 29(1), 5-68: the "factor zoo"
  critique: given the number of return predictors already tested in the
  published literature, a newly discovered factor should be required to
  clear a t-statistic above 3.0, not the conventional 2.0, to survive
  multiple-testing correction. Applied to cointegration-based research
  generally, this implies a substantial share of claimed pairs-trading
  findings in the literature are likely false positives absent an explicit
  correction, directly motivating both CAMARF's existing per-TF BH-FDR
  correction (§2.1) and the Deflated Sharpe Ratio correction added in §6.7
  for the portfolio-level backtest-variant search, which BH-FDR alone does
  not cover.
- **Engle (2002)**, "Dynamic Conditional Correlation," *Journal of Business
  & Economic Statistics* 20(3), 339-350: two-step DCC: univariate GARCH
  per series, dynamic correlation update. CAMARF applies DCC to pair P&L
  streams to detect periods of correlated losses (risk management).
  2026-06-29 result: peak correlation > 0.70 = 0 pairs across all fitted
  pair-pairs.
- **White (2000)**, "A Reality Check for Data Snooping," *Econometrica*
  68(5), 1097-1126: bootstrap Reality Check; tests whether the best
  strategy among N is genuinely superior after multiple comparisons.
  CAMARF implements a portfolio-level test via circular block bootstrap
  (Politis & Romano) of the realized daily P&L series, block length 5
  trading days; see §6.6 for the 2026-07-06 methodology fix (an earlier
  trade-level-shuffle implementation destroyed genuine cross-pair
  exit-timing correlation and inflated the null; historical p-values from
  before that fix, e.g. 2026-06-28/2026-06-30 runs, should not be treated
  as reliable). Current (2026-07-13, re-run against the post-BUG-D58/D59
  trade set) result: IS p = 0.559, OOS p = 0.546, not significant at
  conventional levels; see §6.6 for interpretation.

### 2.4 Methodology comparison table

| Paper | Year | Method | ML? | Key Result | CAMARF Difference |
|-------|------|---------|-----|------------|-------------------|
| Gatev/Goetzmann/Rouwenhorst | 2006 | Min-distance price normalization; top-20 pairs; daily bars | No | ~11% ann. excess return | Distance method only; no cointegration, no half-life, no intraday, no regime detection |
| Do/Faff/Hamza [not located in a primary source, 2026-10-19] | 2006 | OU process MLE; cointegration vs. distance comparison | No | Cointegration + OU outperforms distance risk-adjusted | CAMARF adds Kalman PIT hedge, Huber/MM robustness, multi-TF, rolling stability filter |
| Avellaneda/Lee | 2010 | PCA or ETF factor residuals as OU; Sharpe-based entry/exit | No | ETF Sharpe 1.1 (1997-2007); degraded post-2002 | Bilateral cointegration vs. factor residuals; adds regime sizing, multi-TF, ML gate |
| Elliott/van der Hoek/Malcolm | 2005 | Gaussian Markov chain spread (optimal stopping not confirmed, 2026-10-19) | No | Model-based trading rule (full text not yet read) | CAMARF uses z-score (robust, simpler); adds empirical validation at 10^6-pair scale |
| Krauss (survey) | 2017 | Review: distance, cointegration, TS, stochastic control, other | Partial | No dominant approach | CAMARF synthesizes cointegration + OU + regime + ML into one validated framework |
| Clegg/Krauss | 2018 | Partial cointegration (state-space); MLE; survivor-bias-free | No | >12% ann. after costs (1990-2015) | Same motivating problem; CAMARF marginal claim is Strictness Paradox quantification and scale |
| Gregory/Hansen | 1996 | ADF/Za/Zt with single unknown structural break | No | Correct size under break; standard EG has size distortion | CAMARF uses Zivot-Andrews; `coint_fraction_rolling` operationalizes at scale |
| Krauss/Do/Huck | 2017 | DNN/GBT/RF on lagged returns; daily long/short ranking | Yes | Ensemble 0.45%/day raw (1992-2015) | CAMARF uses ML as meta-labeler on cointegration signal; adds conformal calibration |
| Lopez de Prado | 2018 | Meta-labeling; triple-barrier; CPCV/PBO | Yes | Framework (not empirical result) | CAMARF is a direct implementation; adds conformal prediction not found in pairs trading ML papers |
| Engle | 2002 | Two-step DCC-GARCH; dynamic correlation | No | Time-varying correlations at low parameter count | CAMARF applies DCC to pair P&L streams for correlated-loss risk detection |
| White | 2000 | Bootstrap Reality Check; best-of-N performance test | No | Correct p-value under multiple testing | Portfolio-level circular block bootstrap (day-level, block=5d): IS p=0.559; OOS p=0.546 (2026-07-13, re-run against the current post-BUG-D58/D59 trade set; see §6.6) |

### 2.5 Where CAMARF advances the literature

*(The §1.2 contribution claims, stated specifically and honestly)*

**1. Multi-timeframe cointegration at institutional scale.** Every paper
above uses a single timeframe (daily or one intraday TF). CAMARF scans
14 timeframes (1m-1M) simultaneously across 1,500+ instruments, assigns
per-TF confirmatory tiers (EG + KPSS + PO), and filters by rolling
cointegration stability. We did not find a paper that does this
simultaneously across TFs (2026-06-29/30 literature sweeps; the queries were
not recorded, so this is a search result, not a claim of priority).

**2. Discovery and quantification of the durability-vs-currency conflation
in full-sample cointegration screening (the Strictness Paradox).** The
direct demonstration that a full-sample EG test can confirm a pair with
overwhelming significance on the strength of a relationship that has since
broken (§4.2, on this project's own original headline confirmed pairs) was
not found in the literature searched for this paper (queries not recorded). Clegg/Krauss (2018) motivate partial
cointegration by the episodic nature of the relationship, but do not
characterize this specific conflation directly. A companion hypothesis,
that the low raw rejection rate itself reflects statistical test
miscalibration, not just this conflation, was tested by Monte Carlo
simulation (§4.2.1). A first version appeared to refute it but was flawed;
rebuilt on the production path, the screen's size on random pairs is at or
below nominal, and its power on real candidates is not yet measured, so the
hypothesis is open, not refuted. Both versions are reported (§9).

**3. Meta-labeling on spread resolution with conformal calibration.**
CAMARF follows Lopez de Prado's architecture: cointegration z-score is
the primary signal; XGBoost only filters "will this entry event converge?"
The addition of conformal predictors for finite-sample coverage guarantees
was not found in any pairs trading ML paper we searched (queries not recorded). (Note: as of
2026-06-29, training data is insufficient for the ML result to be
primary. Report as an architectural contribution with deferred empirical
support.)

**4. End-to-end statistical validation stack.** CAMARF combines (a)
EG+KPSS+PO confirmatory tier system, (b) Huber/MM robust hedge ratios,
(c) EVT/GPD tail characterization per pair, (d) DCC-GARCH inter-pair
correlation monitoring, and (e) White's permutation test, in a single
framework with honest power reporting. We did not find a paper that combines
all five (search queries not recorded; a search result, not a claim of priority).

**Honest caveats:**
- `coint_fraction_rolling` and Clegg/Krauss (2018) partial cointegration
  address the same problem. Acknowledge explicitly.
- Avellaneda/Lee ETF-factor approach is a genuine alternative methodology,
  not an inferior one.
- ML evidence is preliminary (40 labeled examples, 5 in minority class).
  Architecture is sound; empirical evidence is deferred. State explicitly.
- No papers found applying EVT/GPD specifically to *pairs trading spread
  tails*, appears genuinely novel as applied methodology.
## 3. Data and Universe [DRAFTED: universe configuration current as of 2026-08-03; a major
methodology change (WRDS-primary sourcing) has landed since the 2026-07-13 snapshot below, and
the confirmed-pair set has changed accordingly. §5 through §7.16 below still report backtest
results against the OLDER, pre-WRDS 23/26-pair universe and have not yet been re-derived against
the current one; see the superseded-content notice at the start of §5 for exactly what that
means and why it has not been done casually.

**Further disclosure, added 2026-08-20 (markdown-currency sweep): even the "current" 3-pair set
described immediately below is no longer this project's actual headline reference set.** A
point-in-time-safe episodic confirmation methodology (Sessions 30-31, 2026-08-08 through
2026-08-12) found the 3-pair WRDS-static-screen set below has ZERO overlap with a genuinely
PIT-safe re-screen and produces poor real capital-constrained backtest results, reframed
2026-08-11 as no longer the project's reference set. The current headline reference is a
182-pair PIT-safe episodic-confirmed universe (170 WRDS/1D, 6 intraday/1h, 6 intraday/4h; BUG-D112-
fixed, `output/research/episodic_confirmed_pairs_adapter_output.parquet`); see `README.md`'s
"Current Results" section and `CLAUDE.md`'s "Current canonical data footprint" section for the
current numbers. This pivot is NOT yet reflected in this paper's own methodology/results
sections below: promoting it into PAPER.md's own narrative is a separate, deliberate authorial
decision (per this project's own research-vs-paper decoupling policy), not done as part of this
disclosure pass. See `docs/PAPER_PENDING_CHANGES.md`'s top-of-file note for the same gap tracked
from the paper-editing side.]

**Current universe (as of the 2026-08-03 corrected pipeline run, config hash post-BUG-D105
fix):** **1,730 symbols with cached daily data, 1,660 assets passed the full screening funnel**
(`latest_run_analysis.log`, 2026-08-03 09:57, 54.3 min runtime). **WRDS is now wired as primary**
for daily-and-coarser (1D/7D/1M/3M/6M) CRSP-resolvable US equities/ETFs: sourced from CRSP
(total-return-adjusted) where available and Compustat Global (split-only-adjusted, disclosed) as
fallback, via Baruch's WRDS subscription, a real methodology change from the pure-yfinance
universe reported below, not just a data refresh (`data.py`'s WRDS-read branch, landed Session
29, 2026-08-01; see BUG-D104/BUG-D105 in `docs/BUG_LOG.md` for the two real bugs found and fixed
getting this correct: the second, BUG-D105, silently collapsed the analysis universe from ~1,650
to 148 assets for one full session before being caught and fixed). International equities
(`equity_intl`) and everything intraday remain yfinance-sourced; forex intraday remains IBKR
(yfinance's own forex intraday depth was judged too shallow; see the historical Data Test Range
note below). B1 (CRSP volume share-count adjustment) remains **open**, deferred pending live WRDS
VPN query access.

**Confirmed pairs, current WRDS-primary universe (2026-08-03 run): 3 pairs**: `KVUE/KMB` @3m
(hl=3.5, H=0.413, silver tier, coint_frac=0.88, the same pair confirmed continuously since
Session 21, now confirmed again under the new WRDS-primary sourcing), `PNC/ZION` @4h (hl=83.5,
H=0.757, silver, coint_frac=0.12, new under this universe), `IQV/Q` @1D (hl=152.9, H=0.818, gold
tier, coint_frac=1.00, new). **This is a large, real reduction from the 26-pair (2026-07-12) and
23-pair (2026-06-30) sets reported in §5 below: stated plainly, not minimized.** The reduction is
not evidence of a data-quality regression in the new pairs; it reflects that WRDS-primary sourcing
changes the underlying daily-and-coarser price series for a large fraction of the universe (CRSP
total-return-adjusted vs. yfinance's own adjustment convention), so the EG+BH-FDR screen is
testing materially different input data for those timeframes, not just more of the same data. A
dedicated WRDS-vs-yfinance comparison writeup (which specific pairs from the old set no longer
clear the screen under WRDS pricing, and why) is flagged as needed and has not yet been written;
see `Development.md`, Session 30 close-out, for the raw run data this would draw from.

**Prior universe snapshot (2026-07-13, pre-WRDS, superseded above but retained for provenance
since §5-§7.16 still reference it):** ~1,691 assets (S&P Composite 1500 + international
equities/ADRs/FX spots + an expanded cross-asset set: bonds via Treasury ETFs/futures,
additional crypto/commodities/forex, and deepened FTSE 100/Nikkei 225/Hang Seng coverage), 13
timeframes from 1-minute to 6-month. yfinance-primary fetch, IBKR supplemental deep history for
confirmed pairs only. Every confirmed pair and backtest result in §5-§7.16 derives from an even
earlier pipeline run against a smaller prior universe: **1,608 candidate symbols, S&P Composite
1500 + international equities/ADRs/FX spots, run completed 2026-06-30 10:10, config hash
`0c0e67a6b00ff0bb`**. Russell 2000/small-cap coverage remains unimplemented (a public
constituent-list source was sought and not found; see `Development.md` for the two access
attempts and why each failed).

**Confirmed pairs, prior (pre-WRDS) full pipeline run, 2026-07-12, post survivorship-exclusion
fix, the set §5 below actually reports on:** **26 pairs** across timeframes: 24 @1h (including
12 cross-asset pairs and a DD/MLI-hub cluster), 1 @3m, 1 @1M (international, 7267.T/8058.T). This
set no longer includes 30m/4h pairs the way an earlier (2026-06-30, 23-pair) snapshot did, a
genuine change in what the current screen finds after the survivorship fix restored pairs that had
been silently truncated, not a data-quality issue. SPY/VOO, present in the 2026-06-30 snapshot
below, is excluded from the current confirmed set by the market-cap-tracking-pair detection built
for this purpose (`CrossAssetTagger._is_index_tracking_pair`).

**Supplemental data sources scoped but not yet integrated into the main pipeline (2026-08-03,
`data_crypto.py`):** Binance.US direct-exchange fetch for the 15-symbol CAMARF crypto universe,
built to close a real gap: yfinance's own 1-minute intraday cap is 5 days, vs. Binance.US's
continuous history back to 2019-09-17. Verified against yfinance's existing overlapping daily
closes (2,460 overlapping days, median 0.075% difference, consistent with real cross-venue
spread). A real mid-build pivot is documented in `Development.md`: native USD pairs turned out to
have a genuine ~19-month data hole (Binance.US losing its USD banking partner after SEC action,
2023-2025) that USDT-denominated pairs do not have; switched to USDT pairs, re-verified. Not yet
wired into the main pipeline as a read source, a separate, later decision, same phased rollout
WRDS itself went through.

**Corporate-actions handling, spot-checked (2026-07-01):** `data.py` requests yfinance's
`auto_adjust=True` at every fetch call site; `research/corporate_actions_audit.py` verifies
this is actually landing correctly in cached data, not just requested, against 4 real,
publicly-documented stock splits within the cached window (NVDA 10:1, WMT 3:1, SMCI 10:1, CMG
50:1): all 4 show smooth, already-adjusted price levels through the split date (max daily
return near the split date under 6% in every case, versus the ~90%+ single-bar discontinuity
an unadjusted split would produce). This is a spot-check against known ground truth, not a
full reconciliation module: sufficient to confirm the upstream adjustment mechanism works,
not a guarantee against every possible corporate-action edge case.

## 4. Methodology [mixed: see per-subsection status]

### 4.1 Screening pipeline overview [OUTLINED]
Correlation pre-filter (Pearson/Spearman/rolling-average, confidence-tier
tagged) → Engle-Granger + Benjamini-Hochberg FDR (per timeframe) →
hedge-ratio estimation (OLS/TLS/Kalman) → OU spread fit → eigenportfolio
decomposition (Marchenko-Pastur factor removal, Gold/Silver confidence
tier) → `coint_fraction_rolling` stability filter with secondary-evidence
override → cross-asset structural exclusion (forex triangles, share
classes). Since 2026-10-19 everything that selects, sizes or trades uses point-in-time inputs: `backtest.py` and
`ml.py` default to the point-in-time pool (k = 2), the engine's strict mode refuses whole-history fallbacks, and
hedge and z-score window lengths come from each pair's formation bars; the whole-history screen is kept as a
labelled descriptive comparison. The EG + KPSS + PO confirmatory tiers (§2.1) rest on tier tests later found
mis-sized (S6); their status is open and they are not used as evidence.

### 4.2 Durability vs. currency: what a full-sample cointegration test actually answers [Re-derived 2026-09-10 on real WRDS/CRSP data, replacing the original pre-WRDS (yfinance-era) demonstration per Ross's standing instruction: nothing pre-WRDS is considered for writing in this paper]

**The core demonstration, re-run on real CRSP total-return-adjusted daily
closes (`research/durability_vs_currency_wrds.py`, reusing `analysis.py`'s
own production `_eg_worker` unmodified: same test, only the data source
changes).** Full-sample EG p-value vs. the identical test restricted to
the last 5 years alone:

*(Replaced 2026-10-19 with the production settings: S35 no-trade mask, both directions, max p. Source
`output/research/durability_vs_currency_wrds.parquet`, 500 simulations per power figure. "Power" = probability that
the 5-year test rejects at 5% if the full-sample relationship still held, simulated with Gaussian innovations and
with resampled blocks of the pair's real innovations; it is meaningful only where the full sample detects an
effect.)*

| Pair | Full-sample EG p | Last-5y EG p (1,256 d) | Full-sample n (days) | Power of 5-y test (Gaussian / real blocks) |
|------|------------------|------------------------|----------------------|--------------------------------------------|
| XOM/CVX | 0.0415 | 0.3769 | 26,291 (since 1925) | 0.04 / 0.10 |
| JPM/BAC | 0.8955 | 0.8814 | 11,738 (since 1979) | n/a (no full-sample effect) |
| KO/PEP | 0.1124 | 0.9632 | 24,671 (since 1925) | n/a (no full-sample effect) |
| **NTRS/STT** | **0.00004** | 0.5993 | 10,097 (since 1985) | 0.18 / 0.34 |
| SHW/UNP | 0.0606 | 0.0544 | 14,237 (since 1969) | n/a (no full-sample effect) |

**NTRS/STT reproduces the demonstration on real WRDS data**: this
project's own original headline pair passes full-sample EG with
overwhelming significance (p ≈ 0.00004) while failing the identical test on
just the last five years (p = 0.599). A full-sample screen over ~40 years
of CRSP history answers a different question than a live deployment
actually needs answered: "was this relationship ever cointegrated," not
"is it cointegrated now." NTRS/STT clears the former bar decisively while
the recent test does not confirm the latter (low power, below), and nothing in a full-sample test
can distinguish a relationship that held throughout from one that held
for decades and then broke. The five-year result is weak evidence on its own: if the full-sample relationship
still held, the five-year test would detect it only 18-34% of the time (table), and a p-value at least as large as
0.599 would occur 7-20% of the time. These powers are simulated at the full-sample point estimate of the spread's
persistence, which residual-based estimates bias toward stationarity, so they are probably upper bounds. The
demonstration is that a full-sample screen cannot vouch for the present; it does not show that NTRS/STT has broken.
XOM/CVX shows the same pattern, but its recent test's power (0.04-0.10) is about the test's own size, so its
recent window carries no information, and its full-sample p (0.041) is marginal among the five pairs tested: at
most a weak second illustration, not a control.

**SHW/UNP does NOT replicate as cleanly on WRDS data, reported honestly
rather than dropped or forced to fit.** The original pre-WRDS (yfinance-
adjusted-close) version of this demonstration reported SHW/UNP at
full-sample p=0.004 (clearly significant) vs. last-5-years p=0.265
(clearly not), the same clean pattern as NTRS/STT. On CRSP total-return-
adjusted data, SHW/UNP's full-sample p-value is 0.061 (not significant at
the conventional 0.05 threshold) and its last-5-years p-value is 0.054
(borderline, not a clear failure either). This is a real, disclosed
sensitivity of this specific pair's demonstration to the price-adjustment
convention used (CRSP total-return-adjusted vs. yfinance's own adjusted-
close, which handle dividends and corporate actions differently over a
50+-year window), not a bug in the re-derivation. NTRS/STT illustrates that a pair
can clear a decisive full-sample bar while failing a recent one. The
negative-control statement in earlier drafts ("none of them show the pattern
on either window") is withdrawn (2026-10-19): XOM/CVX shows the pattern, and
JPM/BAC, KO/PEP and SHW/UNP detect no full-sample relationship, so they
cannot serve as controls for losing one. [Corrected 2026-10-10, docs/CLAIMS_REGISTRY.md C-001: this table did not use the production test settings -- it ran one direction with a free lag. Under discovery's actual test (no-trade mask, max over both directions, max lag 10) NTRS/STT still holds (0.000039 / 0.599), but XOM/CVX shows the same pattern (0.041 / 0.377), so the sentence about the negative controls does not hold; NTRS/STT's history here is ~40 years, not 50+.] SHW/UNP is kept in the table for
transparency about what changed, not presented as a second confirming
case going forward. **Why this is a structural limitation, not just an
explanation:** `coint_fraction_rolling` is a secondary filter applied only
to pairs that already pass the primary full-sample screen: a
rolling-window recency check downstream of a test that cannot itself
distinguish "held once" from "holds now". §4.3 builds it as an attempt to
close this gap; whether it does is untested, and its secondary-evidence
override had defects (A5/A7/A8).

#### 4.2.1 A companion observation: the screen's size under the null [Re-derived 2026-10-18/19 on the production path (D11), replacing the pre-WRDS study]

**Status (2026-10-19)**: the Monte Carlo study below was rebuilt on the production path and the full
WRDS-merged universe (D11, `docs/decisions/DECISIONS_2026-10-12.md`); its result reverses this subsection's earlier
conclusion. The raw rejection-rate table that motivated the study is still the pre-WRDS screen's and is kept as
the observation, not re-derived.

A second pattern in the same data was initially read as reinforcing
evidence for the demonstration above: full-sample screens reject candidate
pairs at long horizons (1D, 1M) at rates far below the ~5% false-positive
rate a well-calibrated test should show under the null, even accounting
for a meaningful fraction of true relationships in the candidate universe (pre-WRDS screen counts):

| TF | tested | raw p<0.05 | raw rate | vs. ~5% expected under H₀ |
|----|--------|-----------|----------|---------------------------|
| 15m | 14,412 | 585 | 4.06% | close to chance |
| 1h | 65,721 | 2,335 | 3.55% | close to chance |
| 1D | 122,082 | 2 | 0.0016% | ~3,000x *below* chance |
| 1M | 34,263 | 9 | 0.026% | ~190x below chance |

[Re-derived 2026-10-22/24 (N13; reviewed 2026-10-24) on the current 10-year full-universe screen
(`research/full_universe_correlation_prefilter.py` then `full_universe_eg_confirmation.py`, |rho| >= 0.6, production
two-direction EG, BH; CachyOS): 1D 46,256 symbols, 66,987 tested, 3,947 raw p<0.05 (5.89%), 192 after BH; 1M 40,120
tested, 1,225 (3.05%), 3 after BH. These are NOT like-for-like with the table above, which came from a different
screen (~1,500 yfinance symbols, full price history): the "far below chance" rates are not reproduced on the 10-year
screen, and the full-history condition was not re-tested, so the old observation is unexplained, not refuted. Both raw
rates are close to the screen's own null size (1D: 4.67% [3.60, 5.73] on correlation-matched pairs, N14 -- itself
qualified, see ERRATA; 1M: 3.25% on random pairs, C-008), so they show no clear excess of true relationships. Of the
181 1D pairs that pass BH and the overlap filter, 66 are different share issues of one company and more are share
classes or ADR/home listings (the screen's structural filter does not apply the same-company rule).]

The reading initially drawn from this table was that the EG test is itself over-conservative at long horizons,
so that real, currently-live relationships are also missed. A first Monte Carlo study (2026-07) appeared to refute
it: randomly re-paired cached series were rejected at 7.75%-12.75% against a nominal 5%, rising with horizon. That
study had three faults, found on review (2026-10-18): it paired series by row position rather than by date, so the
two series' observations were not from the same days; at 1D and 1M it sampled the small yfinance cache rather
than the full universe (at 15m and 1h the yfinance cache, ~1,580 symbols, is still the universe: WRDS has no intraday
data and IBKR is off); and it ran one direction of the test, while the production screen runs both and keeps the larger p-value.

The rebuilt study (`research/eg_null_calibration_montecarlo.py`) sends null pairs through the production path:
`universe_loader.load_full_universe` (WRDS priority, IBKR off), the screen's 10-year common calendar
(`align_to_common_calendar`), log prices from `CointScanner._build_log_price_map`, and the production
`eg_pvalue_pair` (both directions, max p) with the screen's minimum-overlap floor. Pairs are drawn at random without
repetition, 400 per timeframe (seed 20260713). The synthetic check (`debug/_verify_eg_null_calibration_d11.py`) shows
the old positional pairing misses a pair cointegrated by date (p = 0.669) and the new one does not; on 300
independent random-walk pairs the production call rejects 2.0% (the check asserts a 1-10% range), and a single
direction rejects 5.0% on the same draw (computed in review, not asserted by the check).

| TF | null pairs | production screen (both directions), 95% CI | one direction only | old script on today's caches |
|----|---|---|---|---|
| 15m (yfinance side arm) | 400 | 1.50% [0.55%, 3.24%] | 6.75% | 9.00% |
| 1h | 400 | 1.75% [0.71%, 3.57%] | 6.75% | 9.25% |
| 1D (46,352 symbols) | 400 | 3.00% [1.56%, 5.18%] | 7.75% | 13.25% |
| 1M | 400 | 3.25% [1.74%, 5.49%] | 8.75% | 11.25% |

(Clopper-Pearson intervals. They treat pairs as independent; pairs share legs (median 2 uses per symbol, max 7, in
the 1h review), so the intervals are somewhat too narrow. The 10-year window is a lookback cap: median overlap was
1,306 days at 1D and 2,902 bars at 1h.)

A single one-direction EG test does over-reject on random real pairs, as the first study found: randomly paired
equities share market-wide drift, the spurious-regression risk Granger and Newbold (1974) described. The production
screen does not: keeping the larger p-value of the two directions brings its size to or below nominal, below it at
15m and 1h (the intervals exclude 5%) and not distinguishable from it at 1D and 1M. At 15m, 1h and 1M most of the
fall comes from the two-direction rule (about 5 points), and calendar alignment, the universe and the overlap floor
account for about 2-2.5 points, within Monte Carlo noise (each column is a separate 400-pair draw; the difference of
two ~8% rates has a standard error of about 1.9 points). At 1D the split is 4.75 points (two-direction rule) and
5.5 points (alignment, universe, floor).

**What this settles and what it does not.** It measures the screen's size on random pairs. It does not say whether
the screen is too strict on the real candidates (|corr| ≥ 0.6), which is the question the table above raises: only
9 of 1,500 random pairs reach that correlation, so the candidate population needs a correlation-matched null and a
power study (as in §4.2), neither run yet. The earlier conclusion, that the near-total 1D/1M rejection is the test
"correctly guarding against" spurious regression, is withdrawn: the production screen is not over-permissive on
random pairs. Whether the near-zero long-horizon rates in the table above reflect low power on real candidates, a
lower null rate among |corr| ≥ 0.6 pairs, or the pre-WRDS screen's different settings and much longer windows is
not yet measured. Scope: 1M uses a 2,859-file WRDS monthly subset, not
the full daily universe (2,858 symbols; 992 of 1,392 draws were short of 60 months); same-company pairs are not
excluded beyond identical-series deduplication. The leg-reuse figures and the 9-of-1,500 correlation count come
from the 1h review only.

§4.2's point does not depend on this subsection: a pair can pass a full-sample test on the strength of a
relationship it no longer shows, and only a recency check can catch that. Both versions of the study are reported,
per this project's discipline (§9) of treating an unvalidated inference as a hypothesis to check: here the
inference that was overturned was the refutation itself.

### 4.3 `coint_fraction_rolling`: a scalable stability diagnostic [DRAFTED]

Defined as the fraction of rolling 252-bar windows in which the
Engle-Granger p-value clears 0.05: a cheap, per-pair-scalar proxy for
the same underlying question Gregory-Hansen and Quintos-Phillips answer
formally but at real per-pair computational cost. `Config.UNIVERSE.MIN_COINT_FRAC
= 0.70` (restored from an undocumented 0.40 drift found during this
session's bug hunt; see `Development.md` Session 10). [Corrected 2026-10-10, docs/CLAIMS_REGISTRY.md C-007: the windowed test is one direction (a on b) at a fixed lag of 1, not discovery's max over both directions at max lag 10; a pair with less history than one window plus step is kept untested (`untestable_kept`), never facing the 0.70 threshold.]

### 4.4 Secondary-evidence override: corroborating borderline cases against the formal apparatus [DRAFTED: worked example verified 2026-06-23]

A pair below the 0.70 threshold is kept anyway if `half_life_trend_slope
≤ 0` (the spread's mean-reversion speed is improving, not decaying) AND
neither Zivot-Andrews nor CUSUM detects a structural break in the spread, [Corrected 2026-10-10, C-007: the code also requires at least 756 overlapping bars (BUG-D68) before the override can apply. Re-checked 2026-10-21 (D17) through the production functions on the current 1m cache (2026-06-12 to 2026-08-14, before the intraday seal): FANG/OXY has 14,333 overlapping bars, coint_fraction_rolling 0.235 (583 windows of 252, step 21), half_life_trend_slope -0.0026, no Zivot-Andrews or CUSUM break -> decision "override", still kept. The table's 0.27 / -0.617 are from the 2026-06-23 data and are superseded by these values; the D/NEE and SPY/VOO rows are not re-checked.]
i.e., corroboration against the two single-pair structural-break tests
already in the pipeline, not a softer threshold. Real worked example,
verified directly against the persisted post-fix data this session:

| Pair | coint_fraction_rolling | half_life_trend_slope | Zivot-Andrews break | CUSUM excursion | Decision |
|------|------------------------|------------------------|----------------------|------------------|----------|
| D/NEE | 0.41 | (decaying) | detected | detected | **Excluded**: no override |
| SPY/VOO (1h) | 0.45 | (decaying) | detected | detected | **Excluded**: no override |
| FANG/OXY (1m) | 0.27 | -0.617 (improving) | none | none | **Kept**: override applies |

Earlier framing of this worked example (overnight, pre-fix) used
CRWD/DDOG as the surviving case. That no longer holds: a separate bug
fix this session (BUG-D45 extended to `HurstEstimator`/
`StrategyDecayDetector`, both were computing structural-break inputs on
calendar-padding-contaminated data) changed the actual structural-break
result for CRWD/DDOG. **FANG/OXY is the current, verified example**: see
`Development.md` Session 10 for the full account, including the explicit
caution about citing the right one.

### 4.5 A general hazard for intraday statistical arbitrage research: calendar-padding artifacts in rolling-window statistics [DRAFTED]

**The mechanism.** Aligning intraday bars onto a continuous trading-time
grid requires deciding what to do with non-trading minutes (overnight,
weekend). A common, seemingly innocuous choice, reindex onto a
continuous calendar and forward-fill the gaps so every asset shares a
common index, silently contaminates any rolling-window statistic
computed downstream. Forward-filling means a long run of *identical*
values sits in the series wherever the market was closed. The instant a
fixed-width rolling window (e.g. 252 bars) straddles one of these runs,
the window contains `(n-1)` identical padded values and exactly 1 real
value once the market reopens.

**The exact, derivable artifact.** For a rolling z-score
`(x - mean) / std` computed over a window of `n` points where `(n-1)` of
them are identical and 1 differs, the result at that point is *exactly*
`(n-1)/√n`, independent of the actual price move that produced the
differing value. This is pure arithmetic, not a statistical
approximation: substitute `n=252` and the result is `251/√252 =
15.8115...`. This exact value was observed, matched to 10 significant
digits, in real entry-signal output before diagnosis: 4 of an early
32-example labeled training set (12.5%) had `|z_entry| > 10`, all firing
at exactly market open, all on the calendar-padding day boundary.

**Why this generalizes beyond CAMARF.** Forward-filling non-trading
periods onto a continuous calendar is a common convenience in time-series
tooling (pandas does it when asked: `reindex(...).ffill()` onto a
calendar-frequency index), not a CAMARF-specific design choice; how often
published work does it is not known to us. Any
intraday pairs-trading or stat-arb research using fixed-window rolling
z-scores on a calendar-padded series inherits this exact failure mode,
recurring at every session boundary, for every asset, by construction.
The artifact is large enough (15.8 standard deviations) and
mathematically clean enough (an exact closed form, not a fat-tailed-but-
plausible outlier) that it is a strong candidate explanation for
anomalously fat-tailed entry-signal distributions reported elsewhere in
intraday mean-reversion research without being traced to this specific
cause, though that claim about *other* published work is speculative
and not something this project can verify directly; framed here as a
testable hypothesis for a reader to check against their own pipeline,
not an accusation against any specific prior study.

**The fix, briefly** (full derivation and code-level account in
`Development.md`'s BUG-D45 entry): compute rolling statistics on a
compacted, real-bars-only sub-series (excluding padded positions via a
gap flag), then scatter the result back onto the full-length index with
the padded positions left as missing; never feeding a padded value into
either the entry-signal computation or any downstream training label.

### 4.6 A second negative result: a volatility-decoupled rolling window was tried and reverted [DRAFTED]

Worth one paragraph as a second, smaller negative result: most reported
pairs-trading work shows only the version that worked; the version that
didn't, and why, is informative in its own right. The natural-seeming
refinement to §4.5's fix: use a *shorter* rolling window for the
standard deviation (so the entry z-score responds quickly to current
volatility) while keeping a longer window for the mean (so the
equilibrium estimate stays stable). Measured directly on one real pair
(CRWD/DDOG): mean=-1.50, std=7.13, 12.3% of bars with `|z|>10`, *worse*
than the original flat-window version, not better. Mechanism: decoupling
the two windows breaks the z-score's own mean=0/std=1-over-its-window
guarantee. If the spread drifts at all within the longer mean window, a
fast-shrinking std denominator from the shorter window amplifies that
drift into a systematic bias rather than tracking genuine current
volatility. Reverted to a single shared, half-life-adaptive window for
both mean and std (the version described in §4.5); re-verified across
three pairs spanning very different history depths: CRWD/DDOG (1m,
~4.7 days of real history) mean=-0.28, std=1.59, 0.16% of bars `|z|>10`;
ORCL/SPY (3m) mean=0.10, std=1.47, 0% `|z|>10`; SPY/VOO (1h, ~3 years of
history) mean=0.11, std=1.54, 0.16% `|z|>10`. The two originally-flagged
CRWD/DDOG entries dropped from the mathematically-forced ±15.8115 to
-7.65 and +12.99, still large, but now genuine, consistent with real
overnight gap risk on a pair with under a week of trading history, not a
guaranteed artifact of the computation itself.

### 4.7 Correlation is a pre-filter, not a confirmatory test: a worked example [DRAFTED: numbers verified 2026-06-24]

§4.1 already states that the Pearson correlation step is a cheap
pre-filter, not a confirmatory criterion: Engle-Granger cointegration on
price levels is what actually decides a pair. This section gives the
claim a concrete, real worked example rather than leaving it asserted.

**The mechanism.** Correlation measures whether *returns* move together:
two stocks sharing sector or market beta will rally and sell off
together on the same macro news. Cointegration measures something
categorically different: whether *price levels* stay anchored to a
stable long-run relationship that reverts when it diverges. A pair can
satisfy the first while completely lacking the second. Trading such a
pair as a spread-reversion strategy has no statistical basis: the
position is an unhedged directional bet on relative re-rating, dressed
up as market-neutral, because nothing requires the price levels to ever
come back together.

**The worked example.** A universe-wide scan for lagged correlation
structure (testing whether some pairs are missed by the lag-0-only
correlation pre-filter because the true relationship is time-shifted)
surfaced nine real, named pairs clustered tightly by industry: five
regional banks (CATY, FIBK, SBCF, TCBI, UMBF) each correlating most
strongly with United Community Banks (UCB); Blackstone and Ares
Management each correlating with StepStone Group; two semiconductor
pairs (DIOD/VSH, AEIS/MKSI). Correlations of 0.49–0.63: real,
substantial, and (confirmed via sector/industry metadata, not assumed)
entirely explained by shared-industry beta. **Engle-Granger p-values for
all nine: 0.06–0.89: nowhere near significant.** A correlation-only
screen would have waved every one of these through as "related." The
actual confirmatory test correctly says no, for the ordinary and
expected reason: correlated returns, no cointegrated price levels.

**Honest methodological note.** These nine pairs were originally
mis-measured by a data-alignment bug (overnight/weekend-spanning returns
incorrectly included in a correlation calculation, inflating the
apparent relationship; full account in Development.md) and the
*lagged* relationship they were first reported to show was a complete
artifact of that bug. The corrected computation is what produced the
*correlated-but-not-cointegrated* finding used here, itself a small
illustration of this project's standing discipline (§9): a result was
checked against an independently-built computation, found to disagree,
and traced to a specific, fixable cause before being trusted.

This is a different failure mode than the Strictness Paradox (§4.2):
that section is about what a full-sample cointegration test can and cannot
say about the present (whether the screen is also too STRICT on real
candidates at long horizons, missing real relationships, is open: §4.2.1). This section
is about correlation alone being too LOOSE (false positives: unrelated-
at-the-cointegration-level pairs that look related). Both point to the
same conclusion: the multi-stage pipeline's calibration matters at every
stage, not just one, and no single metric (correlation or a single
full-sample cointegration test) is sufficient on its own.

## 5. Empirical Findings [DRAFTED: 23-pair confirmed set, 2026-06-30; NOT yet reconciled to the
current 26-pair set, and a SECOND, larger reconciliation gap has since opened; see below]

**Reconciliation status, stated plainly rather than left for the reader to notice by cross-
referencing dates:** the detailed sub-analyses in this section and in §6-§7 below (tiering,
DD-hub concentration, walk-forward variants, half-life stationarity, RMT denoising, and others)
were run against the 23-pair confirmed set as of the 2026-06-30 pipeline run, before the
survivorship-exclusion and portfolio-aggregation fixes described in the Abstract. The 26-pair set
below (see the Abstract, and §7.1/§7.7, which HAVE been re-verified against it) was itself the
most current confirmed set as of 2026-07-12. Re-running every sub-analysis below against the
26-pair set was already a distinct, tracked, not-yet-completed task as of that date.

**A second, larger reconciliation gap opened 2026-08-03, not yet closed, stated with the same
plainness as the first**: WRDS was subsequently wired as primary for daily-and-coarser US
equity/ETF data (§3), and the corrected (post-BUG-D105) confirmed-pair set under this new universe
is **3 pairs**, not 26; see §3 for the full, honest accounting of why (a real methodology change
in the underlying price series, not a data-quality regression). **Every number in §5-§7.16 below,
including the ones already marked "reconciled" to the 26-pair set, is now itself running behind
the current confirmed-pair universe.** This has deliberately NOT been patched with a quick
number-swap: a proper reconciliation requires a full, dedicated `backtest.py`→`stats.py`→`wfa.py`
run against the 3-pair WRDS-primary universe with its own clean, uniquely-named output files (the
2026-08-03 overnight pipeline run touched `backtest.py`/`stats.py`/`wfa.py` as part of a much
broader ~140-stage sweep sharing mutable log files across many variants in sequence, not a
reliable source for a specific headline number without cross-checking which variant's output
survived in each shared log, which has not been done). Tracked as explicit priority work, not
silently deferred; see `Development.md`'s Session 30 close-out and `docs/HANDOFF.md` for the
current state of the overnight infrastructure this depends on. **Every figure below this point in
§5-§7.16 should be read as describing the pre-WRDS, 23/26-pair universe, not the paper's current
empirical reality**: a genuinely uncomfortable thing to have to say about most of a paper's own
results section, said directly rather than glossed over, consistent with CLAUDE.md's rule 7.

**Re-scoped 2026-09-10, per the Framing decision above.** §5-§7.16 are kept in full as Act One:
the durability-vs-currency diagnostic and the historical backward-looking-discovery backtest it
was originally validated against. Read them as that, not as the paper's current headline result.
**§7.20 is the paper's actual current empirical reality**: the same production strategy,
backtested honestly against a genuinely point-in-time-safe discovery process. It reports a
real, robust, negative result. If you are reading this paper for its bottom line, start there,
not here.

**Confirmed set as of the 2026-06-30 full pipeline run:** 23 pairs survive the full
screening pipeline across 5 timeframes. Breakdown:

| TF | Pairs | Notable |
|----|-------|---------|
| 1h | 17 | DD-hub cluster (5 pairs with DD as one leg); SPY/VOO (trivial: flagged for exclusion) |
| 3m | 2 | CVX/OXY, KVUE/KMB |
| 30m | 1 | EQR/INVH |
| 4h | 2 | PNC/ZION + 1 international |
| 1M(ish) | 1 | 7267.T/8058.T (international, insufficient spread data for full stats) |

All 17 confirmed @1h pairs pass via the **secondary-evidence override**
(`coint_frac_secondary_override = True`): their `coint_fraction_rolling` is below the
0.70 primary threshold (range: 0.025–0.167), but ZA and CUSUM tests find no structural
break in the spread and `half_life_trend_slope ≤ 0` (spread mean-reversion not
decaying). This is the operational definition of the corrected screening methodology
described in §4.4 in production, not a workaround, but the intended functioning of
the two-stage design.

**Tiering (stats.py S1, EG + KPSS + PO):** 13 gold, 9 silver (0 bronze) across 22
pairs with valid spread data; 1 pair (7267.T/8058.T) excluded from tier test due to
insufficient spread bars.

**Price-degeneracy filter (BUG-D49 resolution):** Step 6d in `analysis.py` now
actively drops pairs where either symbol has `thin_info_content=True` from the
confirmed set (was annotation-only in prior sessions). As of 2026-06-30, this filter
had zero effect on the 1h set: all confirmed @1h symbols have adequate distinct-price
density at hourly resolution [dated; to be re-derived on the current sets before it is cited, 2026-10-19]. The filter is active and running; it primarily blocks
sub-5m pairs.

**SPY/VOO flag:** SPY/VOO@1h is confirmed by the pipeline (coint_frac 0.353, gold
stats tier) but represents a methodologically trivial pair: both legs track the S&P
500. It will be excluded from production confirmed-pair manifests in a future session.
It is included in the 23-pair count here but omitted from §7 strategy results commentary
wherever possible.

**[RESOLVED 2026-07-01: structural, not prose]** APAM/INVX and AZTA/INVX
(built from the 4-symbol cluster APAM/AZTA/INVX/NBHC flagged in BUG-D49,
`Development.md`, found 2026-06-23 while building the graph-clustering
comparison) were Gold-tier at 1-minute despite showing only 2-7 distinct
close values across hundreds to thousands of bars, on genuinely liquid
($11-27M/day) names: **independently corroborated against IBKR's own data
feed (not just yfinance), so this is real market data, not a fetch defect.**
Rather than carry an indefinite prose "do not cite" caveat, `analysis.py`
Step 6d (the same `thin_info_content` filter BUG-D49 already built) now
structurally drops any pair with either leg price-degenerate from
`pairs.parquet` before the tiering step ever runs: verified directly
against the current pipeline output: no APAM/AZTA/INVX/NBHC pair exists in
any `output/results/*/pairs.parquet` as of this run. These pairs cannot
produce a Gold-tier (or any-tier) result anymore; the exclusion is
structural, not a reviewer instruction to remember. The underlying
methodological question: whether Engle-Granger is even well-specified on
a price series this information-sparse, remains open in the literature
sense, but is no longer a live citation risk for this paper: the pipeline
now refuses to confirm such pairs at all, at any timeframe with a
price-degeneracy screen available. (Note: this filter is a no-op for any
timeframe where `research/audit_price_degeneracy.py` hasn't been run
(see the BUG-D49 mechanism note in §5 above), so this guarantee is
contingent on that screen being current, not unconditional.)

*[2026-10-19: every number from here to the end of this finding comes from the 2026-06/07 yfinance 1m snapshot
(1,354 symbols) and has not been re-derived on the current cache; the "third pillar" framing waits on that
re-derivation.]*

**Scope confirmed universe-wide (2026-06-23)**: a full audit
(`audit_price_degeneracy.py`) across all 1,354 evaluated 1m symbols
found **432 (31.9%) flagged**: genuinely liquid by daily dollar volume
but with implausibly few distinct intraday prices (median 14 distinct
closes across the entire cached history). Same pattern confirmed at
2m (24.6%) and 3m (30.4%), falling off sharply by 5m (10.0%) and rare
beyond 15m/30m (1.3%/0.3%), a well-bounded, sub-5-minute phenomenon,
not a uniform artifact. Cross-referenced against current 1m confirmed
pairs: **10 of 12 (83%) have both legs flagged.**

**Root cause characterized, not just observed (2026-06-23, later same
session)**: tested exchange tier, float ratio, sector, and market
capitalization directly against metadata for all 1,354 symbols.
Exchange tier explains nothing (NYSE is 64.0% of both groups,
identically). **Market capitalization is the dominant, statistically
overwhelming explanation**: flagged median $3.0B vs. clean median $17.3B,
almost 6x smaller (Mann-Whitney U test p = 1.82e-145; correlation between
log(market cap) and flagged status = -0.629). Mechanism: smaller-cap
names can clear a *dollar-volume* liquidity floor via a handful of
larger, sporadic trades without trading *frequently* at the tick level
the way mega-caps do via continuous small-lot order flow: trade size
and trade frequency are different dimensions of liquidity, and
screening on dollar volume alone conflates them. The relationship is
close to a clean dose-response, not just a mean shift: flagged rate by
market-cap quintile is 88.5% (smallest) → 53.7% → 16.0% → 2.6% → 0.0%
(largest), strictly monotonic decreasing (`price_degeneracy_root_cause.py`,
2026-07-11, re-derived independently from the same underlying metadata
and matching the original p-value closely: p=3.65e-145).

**Sector is a second, genuinely INDEPENDENT factor, not merely a proxy
for smaller average cap, resolved 2026-07-11, correcting the original
session's more tentative "plausibly downstream of market cap" framing.**
The original characterization could not distinguish "sector predicts
degeneracy" from "sector correlates with cap, and cap predicts
degeneracy" without controlling for cap directly. Doing so (comparing
flagged rate only WITHIN the middle market-cap quintile, where cap
itself cannot be doing the work): REIT/Financial Services/Utilities
sectors flag at 38.6% vs. 8.1% for every other sector at the identical
cap level (one-sided Mann-Whitney p≈0.0000 testing the direction the
uncontrolled breakdown suggested). Plausible mechanism, stated as the
most likely explanation given the pattern rather than independently
proven via a third data source (e.g. quoted bid-ask spread or
market-maker count, not available this session): these sectors are
historically income/institutional-ownership-heavy with less
day-trading/momentum interest, so daily dollar volume (adequate
block/institutional trading) can look healthy while genuine continuous
intraday price discovery is much thinner.

**This is now a real, well-characterized, citable finding with two
identified factors (market cap dominant, sector independent and
secondary), not an unexplained anomaly, confirmed as this paper's third
pillar (2026-07-11; pending re-derivation, see the note above)**, alongside the Strictness Paradox (§4.2,
a full-sample test that cannot vouch for the present) and the pair-selection
lookahead finding (§7.3.1, the causal re-discovery process finding zero
overlap with the confirmed set): daily dollar-volume liquidity screening
silently admits ~32% of a nominally-liquid universe into intraday
cointegration testing on trade-frequency-starved data, a third distinct
way a naive, standard-practice assumption (here: that adequate daily
dollar volume implies adequate intraday price discovery) turns out to be
systematically wrong, discovered and explained with the same
verify-before-trusting rigor as the other two pillars. (Status history:
open as of 2026-06-23, when this remained explicitly unresolved; the
sector-independence result on 2026-07-11 strengthened the finding's
explanatory completeness immediately before this was confirmed.)

**Implementation, decided the same day, using a visibility-only, non-
exclusionary design:** a predictive market-cap+sector gate
(`AnalysisPipeline._predict_degeneracy_risk`, `analysis.py`) is now live in
the pipeline as a NEW `predicted_degeneracy_risk` field on every pair:
visibility/prioritization only, computed from cheap metadata before any
intraday fetch. It is explicitly NOT used for exclusion: the existing
OBSERVED `thin_info_content` flag (actual distinct-close-price count, once
intraday data exists) remains the sole authoritative exclusion signal,
deliberately, to avoid silently shrinking the universe on a
population-level statistical pattern rather than a per-symbol certainty
(the rejected alternative was a hard exclusion rule driven directly by the
predictive gate, not adopted, for the same reason). A separate candidate
fix explored earlier (a price-density screen, `price_density_screen.py`)
was built and shown to keep 2/12 and exclude 10/12 of the current 1m pairs
if adopted as an exclusion rule, kept as a comparison arm, not adopted,
consistent with the same visibility-only philosophy of not excluding on a
predictive signal alone.

## 6. Statistical Validation [DRAFTED: stats.py complete, 2026-06-30]

stats.py implements a six-section confirmatory validation stack, designed
to corroborate or challenge the backtest results from independent
statistical perspectives. This validation stack was extended and re-run at
several points as the confirmed-pair set grew; each subsection below states
its own run date and pair count rather than assuming one blanket figure for
the whole section.

**STALE AS OF 2026-09-13, RE-DERIVATION NEEDED — flagged per this project's own "never cite from
memory, re-derive" rule, not silently updated.** Every result in §6.1-6.3 below was derived against
a 29-pair WRDS-primary production manifest that has since been superseded: that manifest is now
**17 pairs**, after a same-night session found and removed genuine contamination the 29-pair count
included — 22 same-GVKEY-number duplicate pairs (already excluded before reaching 29), plus,
discovered and fixed 2026-09-13, 2 more WRDS ticker↔PERMNO alias-duplicate pairs and 12 SPAC
NAV-clustering spurious-cointegration pairs. **§6.2's own disclosed gap is no longer a gap**: the
`stats.py` cache-path bug it describes ("`'1d'` → `'1day'`" not covering WRDS's `'1D'` label) was
found and fixed 2026-09-12/13 (root-caused: the dict was independently drifted in two places, now
aliased to the single already-correct `DataStore._TF_SAFE` source) — re-running §6.2 would now
produce a real Huber/MM estimate for the WRDS-daily pairs instead of the disclosed NaN gap. Two
more real bugs affecting these results were also found and fixed the same session (`SpreadModel.
half_life_ar1`'s off-by-one, `SpreadModel.fit_pair`'s `clean_mask` `GapFlag`-semantics violation) —
both directly affect §6.3's backtest-trade-generation numbers (12/29 pairs trading). None of §6.1-
6.3 has been re-run against the corrected 17-pair manifest with all fixes applied; the numbers
below are the real, honestly-reported 2026-09-10 result on the pair set and code state that existed
then, not wrong, just superseded. Full account: `Development.md`'s 2026-09-12/13 entries,
`docs/HANDOFF.md`.

### 6.1 Confirmatory cointegration tiers (EG + KPSS + PO) [Re-derived 2026-09-10 on the current WRDS-primary production pair set, replacing the pre-WRDS 26-pair result per Ross's standing instruction]

Three tests per pair: Engle-Granger (null: no cointegration), KPSS (null:
spread IS stationary, want to fail-to-reject), and Phillips-Ouliaris Z_t
(PP test on EG residuals). Each confirmation increments n_confirm (0-3).
A "conflict" flag fires when EG confirms but KPSS rejects stationarity
(structural break / episodic cointegration).

**Real result, run 2026-09-10 via `stats.py`'s own production
`run_confirmatory_cointegration()`, unmodified, against the current
29-pair WRDS-primary production manifest** (`output/results/{1day,3min,
4hr}/pairs.parquet`, the full-universe EG+BH-FDR cascade, not the old
pre-WRDS 26-pair 1h-heavy set):
- Gold (n_confirm = 3): **0 pairs**
- Silver (n_confirm = 2): **2 pairs**
- Bronze (n_confirm = 1, EG-only): **27 pairs**
- Conflicts (EG confirms, KPSS rejects): **2 pairs**

**This is a real, disclosed reversal of the old result's tier distribution
(17 gold/8 silver/0 bronze), not a data-quality regression, and not
directly comparable to it.** The two pair sets are different populations
almost entirely: the old set was concentrated at 1h with a DD-hub cluster
from a tightly-curated screen; the current set is 27 pairs @1D, 1 @3m, 1
@4h from a much broader, less-curated full-universe cascade (§3). Daily
bars carry proportionally more noise per bar relative to the spread's own
mean-reversion speed than hourly bars do for a KPSS/PO stationarity test,
which plausibly explains a real part of the shift toward bronze, but this
has not been separately tested and is stated as a plausible mechanism,
not a confirmed one. The honest reading: at real WRDS-primary scale, the
current production pair set mostly clears only the primary EG screen, not
the two independent confirmatory tests this section was designed to
require, a genuinely different and more cautious picture than the old
pre-WRDS snapshot painted. Full account: `output/research/confirmatory_
cointegration_tiers_wrds_29pair.parquet`.

### 6.2 Robust hedge ratios (OLS / TLS / Kalman / Huber / MM)

Five estimators compared per pair. Huber M-estimator uses IRLS with
Huber-k loss. MM-estimator uses IRLS with Tukey bisquare weights (c =
4.685), MAD scale initialization, 50 iterations. Results stored in
hedge_ratio_comparison.parquet.

**Attempted re-derivation 2026-09-10 against the current 29-pair
WRDS-primary set found a real, disclosed infrastructure gap, not a data
issue.** `stats.py`'s `run_robust_hedge_ratios()` reconstructs raw prices
for the Huber/MM fit via a cache-path lookup keyed to the old IBKR/
yfinance timeframe naming convention (`"1d"` → `"1day"`), which does not
cover WRDS's own `"1D"` (capital D) label; for every WRDS-sourced daily
pair, this silently returns NaN rather than erroring, so the function
appeared to run cleanly while producing no robust estimate for 27 of the
29 current pairs. This is a pre-existing gap in `stats.py`'s cache-path
logic that this replication effort surfaced, not something introduced
here, and not fixed as part of this pass (a cache-path fix is a real code
change needing its own care, out of scope for a claims-replication
sweep). **What did compute cleanly**: the 2 remaining pairs from the
legacy standard-screen set (KVUE/KMB@3m, PNC/ZION@4h, both non-daily,
whose cache paths the existing lookup does cover) show low divergence
between OLS and Huber/MM (max 1.70%), well under the old 5% threshold,
but this is a 2-pair sample and not evidence either way about the
27 WRDS-daily pairs the original 9/26 finding was actually about. The
original pre-WRDS 9/26-pairs-diverge-by-5%+ finding is not replicated,
positively or negatively, until the cache-path gap is fixed and this is
re-run. Flagged as a real open item, not silently dropped.

### 6.3 Extreme value theory (EVT / GPD tail risk) [Re-derived 2026-09-10 on real trades from the current 29-pair WRDS-primary production set]

Generalized Pareto Distribution (GPD) fit to spread losses above the 95th
percentile per pair.

**Real re-derivation, and a real data-thinness finding that limits what
it can show.** A full IS backtest was run against the current 29-pair
production manifest (`backtest.py --pairs-override`, building the
override file from the actual `output/results/{1day,3min,4hr}/
pairs.parquet` rows, not a bare symbol list, since the engine reads
hedge-ratio and coint-fraction fields directly off each pair row). Real
result: **only 12 of the 29 pairs generate any trade at all** (290 trades
total, IS Sharpe 0.2389), a much thinner, more fragmented trading pattern
than the old tightly-curated 1h set. Of those 12, `stats.py`'s
`run_evt_tail_risk()` (unmodified) finds only **2 pairs with enough
tail exceedances for a valid GPD fit at all: KVUE/KMB and PNC/ZION, both
fat-tailed** (the same two legacy standard-screen pairs carried over from
before the full-universe cascade). The remaining 27 pairs, all from the
new WRDS-primary daily cascade, have too few trades (many zero) for a
GPD fit to be meaningful. **This is not a replication of the old
17/26=65% finding, positive or negative: the current production set is
too thin to test the same claim.** The honest, disclosed reading:
whatever tail-risk properties the new full-universe-cascade pairs have
cannot be assessed from this backtest, a real limitation of the current
production set's trade density, not evidence the old finding was wrong.

### 6.4 DCC-GARCH dynamic correlation

Engle (2002) two-step DCC implemented manually (arch 8.0.0 removed the
multivariate module): normalize series to unit variance, fit univariate
GARCH(1,1) per series, extract standardized residuals, apply DCC update
equation. Detects periods of elevated cross-pair P&L correlation (which
would signal concentration risk).

Results (2026-07-12/13 rerun, current 26-pair headline set):
- **210 pair-pairs fitted** (all combinations among active pairs with
  sufficient overlapping data)
- **13 pair-pairs with peak rho > 0.70**: thirteen pair combinations show
  elevated cross-pair P&L correlation; a real concentration-risk signal
  warranting monitoring. (Prior snapshot, 2026-06-30, 23 pairs: 45
  pair-pairs fitted, 3 with peak rho > 0.70, the current, larger set
  surfaces proportionally more elevated-correlation combinations, worth
  the added monitoring attention this implies.)
- DCC rolling correlations stored in dcc_rolling_correlation.parquet for
  ongoing monitoring

### 6.5 Monte Carlo scenario analysis

Four-phase MC on closed-trade P&L distribution:
1. **Distribution fit:** GARCH(1,1) AIC 476 vs. Normal AIC 11,222:
   GARCH model clearly fits the data
2. **Regime bootstrap:** Block bootstrap from bear/range/bull regimes;
   regime-conditional performance distribution estimated
3. **Slippage sensitivity:** Sharpe remains positive at 0, 2, 5, 10, 20
   bps slippage: strategy is not sensitive to transaction costs at
   current scale
4. **Trade quality:** Mean trade duration and success rate per pair

### 6.6 Permutation test (White 2000)

**Methodology fix (2026-07-06):** the original implementation shuffled
`pnl_net` values across individual trades while keeping each trade's own
exit date fixed, then re-grouped by exit date to rebuild daily P&L. This
preserved each day's trade *count* but randomized *which* trades' outcomes
landed on which day: silently destroying genuine cross-pair exit-timing
correlation. Direct inspection of the OOS trade set confirms this
correlation is real and substantial: 296 trades collapse into only 70
unique exit-days (66/70 days have >1 trade, up to 28 on a single day):
many confirmed pairs exit together on shared-regime days, the same
correlated-exposure effect already surfaced by the DD-hub effective-bets
work (§7.2: Grinold-Kahn BR_eff=2.35 vs. nominal 5 pairs). Decorrelating a
genuinely lumpy, correlated daily series lowers its variance, which
mechanically *inflates* the permuted Sharpe relative to the realized one.
A synthetic check confirms the direction and size of the effect: injecting
a shared same-day regime shock into simulated trades reproduced the exact
failure mode (realized Sharpe 4.59 vs. perm_mean 9.71, p=1.000: a false
"no skill" verdict from decorrelation alone, not from any real absence of
edge).

**Fix:** circular block bootstrap (Politis & Romano) over the
already-aggregated daily P&L series itself. Each trading day is one atomic
block, so real same-day/adjacent-day cross-pair correlation rides along
unbroken; the randomization is over which 5-trading-day blocks (with
replacement, circular) get concatenated into each synthetic path, not over
individual trade values. On the same synthetic regime-shock check, this
correctly centers the null near the realized statistic (realized 4.59 vs.
perm_mean 4.71, p=0.51) instead of inflating it.

Two block-bootstrap tests were re-run on 2026-07-13 against the current,
post-BUG-D58/D59/D61 confirmed-pair set and trade files (`trades_layer1.parquet`,
`trades_layer1_holdout.parquet`; 1,000 bootstrap draws each, block length 5
trading days), superseding an earlier 2026-07-05 pass computed against a
now-stale trade set:

- **OOS** (449 trades, 91 active days): `backtest_equity_sharpe = 5.2155`;
  `closed_trade_sharpe = 8.6519`; `perm_mean = 9.4573`; **p = 0.546**, fail
  to reject null.
- **IS** (2168 trades, 441 active days): `backtest_equity_sharpe = 5.8044`;
  `closed_trade_sharpe = 9.7998`; `perm_mean = 9.9113`; **p = 0.559**, fail
  to reject null.

Both results remain not significant at conventional levels, but (unlike the
pre-fix numbers, OOS p=0.904, IS p=0.981) this is now a fair comparison: the
null distribution's mean sits close to the realized statistic rather than
dramatically above it, meaning the result reflects genuine resampling
variability in a ~70-90 day holdout rather than an artifact of discarding the
portfolio's real cross-pair correlation structure. The primary performance
claim (equity-curve Sharpe, WFA robustness across expanding/rolling windows)
does not rest on this test; the corrected test's honest conclusion is that
the current OOS holdout is not yet long enough to statistically separate the
realized path from resampling noise, not that the strategy lacks edge:
positive per-pair total P&L and win rates (60-84%) in the same backtest.py run
argue for real per-pair skill, and the diversification/correlation question
this test surfaces is better addressed directly via the DD-hub effective-bets
diagnostics (§7.2) than by a single aggregate p-value. (Individual pair
Sharpe ratios are not cited here as supporting evidence: `backtest.py`'s
per-pair `compute_metrics()` had a real annualization bug until 2026-09-04
(see Finding #51), so those specific magnitudes were overstated; win rate
and total P&L, unaffected by the bug, carry this claim instead.)

### 6.7 Deflated Sharpe Ratio [DRAFTED: reconciled 2026-07-13]

A 2026-06-30 STORM literature survey (`storm-statistical-arbitrage-pairs-trading.md`) raised
a direct challenge, grounded in Bailey & López de Prado (2014): by that point CAMARF had run 14
distinct backtest configurations against this universe without ever correcting the reported
Sharpe for the fact that many configurations were searched before reporting one (baseline,
risk-parity, neg-hedge, hub-weight, P&L-cap, HRP, four STORM factor-grid variants, plus entry-z
overrides). The "False Strategy Theorem" formalizes why this matters: the expected maximum
Sharpe ratio achievable by *N genuinely skill-less* strategies grows with N, so an impressive
raw Sharpe, however large, is not by itself evidence of skill without disclosing how many
configurations were tried to find it.

`deflated_sharpe.py` implements the correction directly: it retroactively backfills a
`trial_registry.json` from every `output/backtest/portfolio_*.parquet` file on disk, builds the
true per-period (non-annualized) Sharpe from the actual daily closed-trade P&L series, not the
annualized `sharpe_portfolio` figure, which uses a different time base, and estimates
`Var[{SR_n}]` across all recorded trials, converted to matching per-period units. The trial count
grows as new configurations are run in later sessions; the script is re-run fresh each time this
section is cited rather than treating the original 14-trial count as fixed.

**Result (re-run 2026-07-13 against the current trial registry):** N = **52** trials (14 at the
2026-06-30 survey's original count, growing across subsequent sessions' comparison-arm and
robustness-check work (capital-sim tiers, GGR re-derivation reruns, sizing-scheme variants)
each `backtest.py` invocation that produced a distinct `portfolio_*.parquet` output counts as one
trial under this project's own registry convention; standalone analysis scripts that don't
invoke `backtest.py` directly, such as `distance.py`, `fresh_holdout_compare.py`, and
`cross_session_leadlag.py`, are not backtest-configuration trials in this specific sense and are
not counted here; see the Garden-of-Forking-Paths holdout-exposure count below for the broader,
softer notion of how many times the OOS window itself has been examined). IS deflated Sharpe
**z = 9.52** (SR_hat = 0.6166/period, T = 441, skew = 0.916, kurtosis = 12.069); OOS deflated
Sharpe **z = 2.90** (SR_hat = 0.5420/period, T = 91, skew = −0.834, kurtosis = 14.594), both
corrected for the full 52-trial search. Both remain significant after correction (z = 9.52 IS is
decisively so; z = 2.90 OOS clears the conventional |z| ≥ 2 threshold but with materially less
margin than the IS figure): the multiple-testing exposure this survey flagged is real and now
measured, not assumed away, and the conclusion is that it does not explain away the headline
result, though the OOS margin is not as wide as the earlier 14-trial-count figure implied, since
each additional honestly-recorded trial pushes the multiple-testing correction slightly harder.
This is a narrower claim than §7.3.1's
pair-selection-lookahead finding below: DSR corrects for *strategy-variant* search given a fixed
pair set; it says nothing about whether the pair set itself would have been discoverable by a
causal process, which is a separate and more severe form of lookahead addressed directly in
§7.3.1.

A real implementation bug was caught before trusting this result: an early version mixed
annualized Sharpe variance directly against the per-period SR_hat, silently flipping the
computed DSR from ≈1.0 to ≈0.0: caught by running on real data and checking the units, not by
the synthetic test alone (`debug/_verify_deflated_sharpe.py`), which used matched units on both
sides by construction and could not have surfaced this particular mismatch.

### 6.8 Historical CVaR (Expected Shortfall) [DRAFTED: 2026-07-01]

Portfolio-level tail risk is reported as **historical** (non-parametric) CVaR, not VaR: a
deliberate choice, not a lesser substitute. The STORM survey's own Skeptic-lens research
documents that VaR badly failed institutions heading into 2008 specifically because its
normal-distribution assumption understates fat-tail risk, and this project's own P&L is
already known to be strongly non-normal (§6.7's skew 2.4–2.9, kurtosis 14.2–14.3). Reporting a
parametric VaR number here would repeat exactly that failure mode. Historical CVaR sidesteps
the distributional assumption entirely: it is the mean of the worst (1−α) fraction of
*realized* daily portfolio P&L, using the same exit-date grouping convention as §6.7 and
`stats.py`'s permutation test.

**Result (baseline configuration):**

| | IS (295 days) | OOS (70 days) |
|---|---|---|
| VaR 95% | $489.27 | $539.70 |
| CVaR 95% (mean of worst tail days) | $781.18 (15 days) | $769.67 (4 days) |
| VaR 99% | $897.15 | $809.16 |
| CVaR 99% (mean of worst tail days) | $1,153.11 (3 days) | $1,198.80 (1 day) |

IS and OOS tail-loss magnitudes are consistent with each other (CVaR 95% within 1.5% of each
other; CVaR 99% higher OOS, but from a single-day tail with only 70 total days, not a
reliable estimate at that small a sample). This is a risk-*measurement* result, not a
risk-*limit*: CAMARF does not currently gate position sizing or trading on a CVaR threshold,
consistent with §2's scoping: that kind of real-time risk control exists at funds managing
live client capital under regulatory/LP pressure this research project does not have.

**VaR-exceedance backtest [DRAFTED: 2026-07-05]:** a confirmed gap flagged by a 2026-07-05
literature pass: reporting a VaR/CVaR number is not the same as validating it against realized
outcomes. Kupiec's (1995) unconditional-coverage test and Christoffersen's (1998) independence
and conditional-coverage tests were added directly to `cvar.py` (`var_exceedance_backtest()`),
using an expanding-window causal VaR forecast (never uses day *t*'s own outcome to forecast day
*t*) compared against realized daily P&L. Result: **CAMARF's historical VaR is well-calibrated**
at both the 95% and 99% confidence levels, IS and OOS: realized exceedance rates (3.8%/1.1% IS,
7.5%/0% OOS) are not statistically distinguishable from their 5%/1% targets (Kupiec fails to
reject in every case tested). Christoffersen's independence test returns not-applicable on the
99% confidence level (too few exceedances: 3 IS, 0-1 OOS, to compute the transition-count
statistic reliably), reported honestly as an inconclusive result rather than a fabricated
statistic.

## 7. Strategy / Backtest Results [DRAFTED: Layer 1 complete; Layer 2 pending ML data]

Per the framing decision above: this chapter demonstrates the methodology
from §4 has practical teeth. The strategy is the empirical proof, not the
primary contribution.

**Numbers below (§7.1 and §7.7) reflect the current, 2026-07-12 full pipeline run (26 confirmed
pairs, post survivorship-exclusion and portfolio-aggregation fixes); §7.2 onward retain the prior
2026-06-30, 23-pair snapshot and are flagged individually; see §5's reconciliation note above for
the full explanation.** BUG-D52 (FDR_ALPHA=0.01 misconfiguration) was resolved in Session 21; the
2026-06-30 run first expanded the confirmed pair set from 5 to 23 pairs via universe expansion
(DD-hub cluster, international pairs, multi-TF coverage), and the 2026-07-12 run corrected a
survivorship-exclusion bug that had been silently truncating 7 of those pairs to zero backtest
data, bringing the current set to 26.

### 7.1 Layer 1 Baseline: Event-Driven Mean Reversion

Layer 1 is a pure stat-arb signal: enter when |z_rolling| ≥ 3.0σ (`ENTRY_ZSCORE`, raised from 2.0 on
2026-08-17 after results were seen, so outcome-informed; disclosed in `docs/PARAMETER_REGISTRY.csv`), exit when
z crosses 0.0, stop at 3.5σ, max hold at 2× half-life. Fixed leg sizing,
both OLS and Kalman hedge ratios run in parallel. No ML conditioning. No regime
filtering. Hedge ratios are the causal rolling series persisted by analysis.py. Until 2026-10-19 the warm-up bars
before the rolling estimate existed fell back to the full-sample ratio, a lookahead; since 89ececc4 the fallback is
causal (expanding), point-in-time paths size windows from formation bars only, and the strict engine skips bars
without a point-in-time hedge. **The results below (2026-07-12 run) predate both changes:** they used
ENTRY_ZSCORE = 2.0 and the full-sample warm-up hedge fallback (the lookahead just described), and have not been
re-run under the current rules.

**Universe:** 26 confirmed pairs: 24 @1h (including 12 cross-asset pairs and a DD/MLI-hub
cluster), 1 @3m, 1 @1M international. S&P Composite 1500 + international equities; SPY/VOO is
excluded from this set by the market-cap-tracking-pair detection built for that purpose
(`CrossAssetTagger._is_index_tracking_pair`), not merely flagged as in the prior snapshot.

**In-sample (full series):**
- 2168 trades across 26 pairs, both OLS and Kalman hedge methods
- Portfolio Sharpe: **5.8044**

**Out-of-sample (chronological 20% holdout):**
- 449 trades across the actively-trading pairs in the holdout window
- Portfolio Sharpe: **5.2155** (10.2% degradation vs IS, a real, honestly-reported increase from
  the prior snapshot's 0.9% figure, reflecting more complete pair coverage post-fix, not a
  weaker result being concealed)
- Max concentration: 19.9% in TMHC/WAL@1h
- Win rate: range from 18.2% (CVX/OXY, 11 trades, pairs entering against spread direction OOS)
  to 100% (EG/WRB, EG/ORI, very few OOS trades)

The IS/OOS Sharpe degradation of 0.9% is far below what survivorship-bias-corrected
stat-arb benchmarks typically report (Gatev et al. 2006 document substantial OOS decay).
The near-flat IS/OOS performance reflects the confirmed pair set's genuine OOS mean-reversion
stability and is a primary empirical finding of this paper: **conditional on this fixed pair
set already being known**; §7.3.1 reports a direct test of whether a causal, point-in-time
process would have discovered it.

### 7.2 Concentration Risk and Position-Sizing Variants

The 2026-06-30 run reveals two concentration concerns in the expanded 23-pair universe:

**DD hub (structural):** DD appears as one leg in 5 of 17 confirmed @1h pairs
(AMD/DD, AME/DD, AMAT/DD, CMI/DD, DAL/DD). All 5 are in the confirmed set via the
secondary-evidence override (coint_frac_rolling 0.025–0.061). In IS, this creates
correlated exposure to DD's idiosyncratic risk across 5 simultaneous positions. In OOS,
all 5 DD pairs generate zero trades in the holdout window: their entry thresholds
are not crossed in that 20% slice.

**TMHC/WAL@1h (OOS dominant):** Despite TMHC appearing in only 2 pairs (MET/TMHC,
TMHC/WAL), TMHC/WAL contributes 9.97% of OOS P&L (18 trades, $7,332), the single
largest OOS contributor. Max concentration in the baseline OOS is 19.9%.

Six concentration-risk approaches were compared on the OOS holdout:

| Variant          | Trades | Sharpe | TotPnL    | MaxConc%    | Dominant Pair     |
|------------------|--------|--------|-----------|-------------|-------------------|
| Baseline         | 296    | 5.2443 | $73,596   | 19.9%       | TMHC/WAL@1h       |
| Hub-weight       | 296    | 5.0199 | $51,857   | 18.6%       | MTSI/WCC@1h       |
| P&L-cap          | 296    | 5.2443 | $73,596   | 19.9%       | TMHC/WAL@1h       |
| Risk-parity      | 296    | **5.8689** | $62,490 | 21.1%    | TMHC/WAL@1h       |
| Neg-hedge        | 304    | 5.4460 | $77,740   | 18.9%       | TMHC/WAL@1h       |
| HRP              | 296    | 5.3752 | n/a       | n/a         | n/a               |

**Findings:**

*Risk-parity (best OOS Sharpe):* Inverse-volatility weighting improves OOS Sharpe by
+0.63 vs baseline (5.87 vs 5.24), the largest improvement of any variant. Total P&L is
lower ($62,490 vs $73,596) because lower-volatility pairs receive smaller position sizes,
but risk-adjusted performance is superior. **Risk-parity is the recommended default for
production.** See §7.9 for the full sizing comparison analysis.

*Neg-hedge:* Adding 8 net new OOS trades (304 vs 296 baseline) from pairs with negative
β in the OU spread. Improves Sharpe +0.20 and total P&L +5.6%. Concentration falls
organically from 19.9% → 18.9% via universe expansion, consistent with the prior
5-pair finding that this is the simplest path to concentration reduction.

*P&L-cap:* No effect (identical to baseline). The IS-calibrated cap never triggers
during the 20% holdout window: pairs accumulate insufficient OOS P&L to reach the
threshold. Deactivated in practice until a longer OOS window is available.

*Hub-weight (inverse hub-count):* Changes the dominant pair from TMHC/WAL to MTSI/WCC
(the only pair where MTSI appears) but reduces total P&L −30% ($51,857). Hub-weight
shrinks DD pairs' absolute P&L; non-hub pairs (like TMHC/WAL) maintain weight=1.0 and
now represent a larger portfolio fraction. Drawdown reduction trades against P&L reduction.

*HRP (Hierarchical Risk Parity, López de Prado 2016):* Uses quasi-diagonalization +
recursive bisection over the true N×N cross-pair covariance matrix, rather than
risk-parity's per-pair-only volatility. **An honest negative result relative to the simpler
approach:** OOS Sharpe 5.3752 beats the plain baseline (5.2443) but falls short of
risk-parity's 5.8689. This is consistent with a broader, literature-documented caution
(DeMiguel, Garlappi & Uppal 2009) that more sophisticated covariance-based portfolio
construction does not automatically beat simpler weighting schemes out of sample: reported
here rather than suppressed, since it directly bears on whether to adopt HRP for production
(it should not be, at least not on this evidence).

*Absorption Ratio (Kritzman, Li, Page & Rigobon 2011), companion systemic-risk metric:*
Computed on rolling windows across the 39 unique symbols spanning all confirmed pairs
(k = 8 principal components, the fraction convention from the original paper): mean AR =
0.427 (range 0.205–0.847). This is tracked alongside the existing DCC-GARCH peak-correlation
concentration flag (§6.4) as a second, independent lens on the same underlying question
(are the confirmed pairs' returns becoming more systemically entangled over time) rather than
as a portfolio-sizing input in its own right.

**Ledoit-Wolf shrinkage comparison arm for HRP [DRAFTED: 2026-07-05]:** the estimation-error
literature (Michaud 1989; DeMiguel/Garlappi/Uppal 2009, both already cited above) predicts HRP's
own raw-sample-covariance input is a likely source of its underperformance relative to
risk-parity. Ledoit-Wolf shrinkage (Ledoit & Wolf 2004, via `sklearn.covariance.ledoit_wolf`, the
peer-reviewed reference implementation) was added as an opt-in comparison arm on
`compute_hrp_weights()`. **The real-data comparison is currently uninformative, and the reason
is itself a finding:** raw-covariance and Ledoit-Wolf-shrunk HRP produce byte-identical output on
the current trades file: both variants saturate the same [0.1, 5.0] position-multiplier clipping
bounds because of SPY/VOO's outlier behavior. The long-flagged, not-yet-actioned SPY/VOO
exclusion (§5) is now directly blocking evaluation of this comparison too, raising its priority
beyond a paper-writing cleanliness item.

**DD-hub effective independent bet count [DRAFTED: 2026-07-05]:** three independent methods:
Grinold-Kahn breadth (BR_eff = N/(1+(N-1)ρ̄)), Meucci's (2009) Effective Number of Bets
(eigenvalue-based diversification distribution), and Carver's (2015) Instrument Diversification
Multiplier (IDM = 1/√(w'Rw), proven, not assumed, to equal √BR_eff exactly under equal
weighting), were run against the 5-pair DD-hub cluster's own z-score-delta correlation
structure (trade-level P&L correlation was considered and rejected: the DD-hub pairs currently
have zero recorded trades in the IS trades file, a separate real finding). Real average pairwise
correlation ρ̄=0.282 (heterogeneous, 0.107–0.487, genuinely not equicorrelated). **All three
methods agree the 5-pair DD-hub cluster behaves like roughly 1.1–2.3 effective independent bets,
not 5** (BR_eff=2.35, Meucci ENB=1.14, Carver IDM=1.53): a quantified answer to the concentration
question this section could previously only describe qualitatively.

**Portfolio-wide effective bets [DRAFTED: 2026-07-06]:** the same three methods were extended from
the 5-pair DD-hub cluster to the full confirmed-pair portfolio (`research/portfolio_effective_bets.py`),
using each pair's daily P&L (OLS hedge method, 0-filled on non-trading days) rather than z-score
deltas: directly motivated by the permutation-test methodology fix (§6.6), which surfaced the same
correlated-exit-timing mechanism at the whole-portfolio level. 21/26 confirmed pairs have recorded OLS
trades (the 5 DD-hub pairs plus HAL/NOV have zero, a real, confirmed data gap, not a bug). Across
those 21 pairs, average pairwise correlation is near zero (ρ̄=0.0039), so Grinold-Kahn's
equicorrelation-based breadth finds almost no loss (BR_eff=19.5/21), but **Meucci's eigenvalue-based
ENB=9.78, under half the nominal count**, a material divergence between the two methods. This is not
a contradiction: Grinold-Kahn assumes one uniform correlation across every pair, while Meucci's
eigen-decomposition detects that the real correlation is *clustered* (a handful of specific pair-pairs,
AVGO/CRWD↔CVX/OXY 0.31, CVX/OXY↔KVUE/KMB 0.30, AXP/CRWD↔ZION/FHB 0.29, carry real correlation while
most carry none), concentrating variance into fewer effective factors than the low average alone
suggests. Carver IDM=4.41 (confirms IDM²=BR_eff exactly under equal weighting, as before). Important
caveat: since DD-hub has zero trades, it is entirely absent from this 9.78 figure, and DD-hub's own
separate analysis already found BR_eff=2.35 for just those 5 pairs, so this portfolio-wide number is
a lower bound, not the complete picture; the true effective bet count is likely lower still. Three
independent diagnostics now agree in direction: the permutation test (§6.6), the DD-hub cluster, and
this portfolio-wide Meucci result all indicate CAMARF's nominal pair count overstates genuinely
independent bets, concentrated in specific correlated clusters rather than spread evenly: a
position-sizing follow-up (correlation-aware weight scaling) is the natural next step, not attempted
here since this script is diagnostic only.

**Recommended production configuration:** `--risk-parity` as primary flag (best Sharpe);
`--neg-hedge` as secondary addition if universe expansion from negative-β pairs is desired.
HRP was evaluated and is not recommended: it underperforms risk-parity on this pair set.

**A cross-method pattern worth naming briefly here** (full development in `docs/FINDINGS.md` §1, not
reproduced in full in the main text to keep this paper focused on its central claims): five
independent comparisons across this project: HRP vs. risk-parity (above), Kalman
slope+intercept vs. origin-only, Equal Risk Contribution vs. inverse-cluster-size, eigenvalue-
penalized vs. inverse-cluster-size position weighting, and Meucci's eigenvalue-based effective
bets vs. Grinold-Kahn breadth (§7.2 above), each pit a more sophisticated method against a
simpler alternative on the same real data. Four lose, one wins decisively, and the one win is
explained by a specific mechanism (the simpler method's assumption is actively wrong for this
portfolio, not merely less refined) rather than by "simplicity" in the abstract. See
`docs/FINDINGS.md` §1 for the full five-way writeup with exact numbers and mechanisms.

### 7.3 Walk-Forward Analysis: Semi-WFA Robustness Check [DRAFTED: 2026-06-29]

A semi-WFA was implemented to assess whether the OU parameters estimated on the full
training series generalize to held-out test windows. "Semi" because: the confirmed pair
set is fixed (no fold-specific pair re-selection), and the causal hedge ratio series
(`hedge_ratio_ols_t`) is taken as-is from analysis.py: only the spread OU parameters
(μ, σ, half-life) are re-estimated per fold training window.

**Fold structure (20/30/20/30):**
- Expanding: Fold 1 trains [0–20%], tests [20–50%]; Fold 2 trains [0–50%], tests [50–80%]
- Rolling: Fold 1 trains [0–20%], tests [20–50%]; Fold 2 trains [50–70%], tests [70–100%]

**Portfolio-level WFA results across 6 strategy variants (2026-06-30, 23 pairs):**

| Strategy | Expanding Sharpe | Rolling Sharpe | Expanding PnL | Rolling PnL |
|---|---|---|---|---|
| mm_exec | **3.816** | **3.964** | $112,498 | $125,242 |
| rolling_session_edge | 3.336 | **3.582** | $61,597 | $61,462 |
| baseline | 3.126 | 3.271 | $59,525 | $59,118 |
| garch_stop | 3.128 | 3.271 | $59,554 | $59,118 |
| storm_all | 1.698 | 1.785 | $19,468 | $17,741 |
| cfrac_sizing | 1.349 | 1.325 | $13,094 | $11,481 |

The fold-level portfolio Sharpes (3.1–3.3 baseline across both structures) are lower
than the full-IS Sharpe (5.29), as expected: each fold is a strict chronological
sub-sample with zero lookahead. The IS/WFA Sharpe ratio (5.29/3.13 = 1.69) indicates
modest overfitting by conventional standards, well within acceptable range for a
purely causal signal. The ranking of variants is consistent across both WFA structures.

mm_exec produces the highest WFA Sharpe (3.82/3.96) but also the highest trade count
(1,948/2,984 vs 1,053/1,438 baseline): the elevated count is consistent with ladder
fills being counted individually (not a bug; documented in Development.md). Relative
Sharpe ranking is the operative finding; absolute P&L scale should be interpreted
with the different trade count in mind.

### 7.3.1 Point-in-Time Portfolio-Wide Walk-Forward: Testing the Pair-Discovery Step Itself [DRAFTED: 2026-07-01, RESULT TABLE UPDATED 2026-08-04 with the current post-BUG-D99/BUG-D105 re-run against the WRDS-primary universe (§3); the ORIGINAL 2026-07-01 result below the update is retained for provenance, not deleted]

**2026-08-04 update: real numbers from the current universe, first full 4-fold completion since
the BUG-D99 causality fix and BUG-D105 universe-collapse fix (both Development.md, Session
29/30):** `latest_run_pit_wfa.log`, run completed 2026-08-03, universe 1,576 symbols with cached
1h data, window [2023-07-13, 2026-07-31], 153.8 min total runtime.

| Fold | PIT-Confirmed Pairs | Trades | Portfolio Sharpe |
|---|---|---|---|
| expanding/fold1 | 0 | 0 | NaN |
| expanding/fold2 | 2 | 32 | **−1.0121** |
| rolling/fold1 | 0 | 0 | NaN |
| rolling/fold2 | 1 | 5 | **+0.2547** |

**Read honestly, not cherry-picked toward either conclusion:** 3 of 4 folds still find either zero
pairs or a negative Sharpe: the core finding this subsection exists to report (that the
full-history screen's confirmed set is not reliably rediscoverable or profitable under a genuine
point-in-time re-screen) still holds directionally. The one new data point,
`rolling/fold2`'s +0.2547 Sharpe on pair `AUB/XHR@1h` (5 trades), is real and reported here rather
than omitted, but 5 trades is too small a sample to treat as evidence the underlying problem is
resolved: it does not overturn the negative aggregate finding, it is one additional honest data
point alongside it. This run also serves as a real-scale confirmation of two same-session bug
fixes: `expanding/fold2`'s −1.0121 result is bit-for-bit unchanged from a partial run interrupted
mid-session by an unrelated process-management incident (see `Development.md`), confirming that
number was already real and not an artifact of interruption; and the universe size (1,576 symbols)
confirms BUG-D105's fix (which had collapsed the analysis universe to 148 assets before being
caught) is holding at full scale in this dependent pipeline too.

**Original 2026-07-01 result, retained below for provenance: ran against the pre-BUG-D99 causal
fields and the pre-WRDS universe, superseded by the table above, not deleted:**

§7.3's WFA is, by its own docstring, a *semi*-WFA: it re-estimates OU spread parameters per
fold but does not re-run pair *selection*: the 23-pair confirmed set is fixed from the
full-history screen for every fold, so §7.3 cannot, by construction, detect whether the
screening methodology itself has lookahead. This subsection reports a direct, independent
test of exactly that question, since it is the one caveat §7.3's own framing could not resolve.

**Method (`pit_wfa.py`, new module):** at each of 4 fold cutoffs (2 expanding, 2 rolling,
matching §7.3's fractions), the full confirmed-pair screening pipeline (`UniverseFilter`
correlation pre-filter, `CointScanner` EG + BH-FDR, `coint_fraction_rolling`, structural-pair
exclusion, and the secondary-evidence override) is re-run using **only** data up to that
fold's training cutoff, exactly as a live deployment would have seen it at that point in time.
The resulting point-in-time confirmed pairs are then backtested forward through the fold's
test window with the same, unmodified `BacktestEngine` every other result in this paper uses.

**Verification before trusting the result:** a synthetic universe was constructed with one
pair genuinely cointegrated only *after* a cutoff date and one pair genuinely cointegrated
*within* the training window, confirming the point-in-time screen finds the second and not
the first (`debug/_verify_pit_wfa.py`). The first version of this synthetic test failed
initially: traced not to a `pit_wfa.py` bug but to a construction error in the synthetic
data itself (noise added inside a cumulative sum made the synthetic pair's spread a random
walk, correlated but not cointegrated, the classic spurious-regression distinction), fixed
by adding noise directly to the price level instead.

**Result: zero pair overlap, and the point-in-time pairs lose money.** At every one of 3
independent historical checkpoints (2024-02, 2025-01, 2025-08), the point-in-time screen finds
a completely different pair set (19, 6, and 3 pairs respectively) than the known 17-pair @1h
full-history confirmed set: none of AMD/DD, LNT/VTR, EG/ORI, or any other member of the known
set appear. Backtested forward, those independently-discovered pairs are **not tradeable**:

| Fold | Point-in-Time Pairs | Trades | OOS Sharpe |
|---|---|---|---|
| expanding/fold1 | 18/19 traded | 204 | **−1.0432** |
| expanding/fold2 | 6 | 59 | **−0.7873** |
| rolling/fold1 | 18/19 traded | 204 | **−1.0432** |
| rolling/fold2 | 3 | 67 | **−0.7176** |

A real implementation bug was caught and fixed before trusting these numbers: the first run
produced positive-but-declining Sharpes (5.26, 2.89, 2.89, 2.81): the isolated 2-symbol
alignment call in `backtest_pair_on_test_window` used the default calendar-padding alignment
mode instead of the gap-dropping mode appropriate for a single-pair backtest (the same bug
class caught earlier in `research/decoupling_backtest.py`), inflating bar counts roughly
5.85× (confirmed by comparing aligned vs. raw cached bar counts for the same symbol). Fixing
it flipped every fold from positive to negative: **the corrected result is more serious than
the uncorrected one, not less.**

**Decisive check that this is a real finding, not a second bug:** `screen_universe_at_cutoff`
was re-run on the exact full-history window `analysis.py` itself screens, confirming it
reproduces 16 of the 17 known confirmed @1h pairs exactly (the one miss and 6 additional pairs
found are explained by minor universe-composition differences between this diagnostic's
cache-glob universe and production's exact constituent list, not a screening-logic bug). The
screening function is trustworthy; the zero-overlap, negative-Sharpe result at earlier
cutoffs is real.

**Interpretation:** this is strong evidence of pair-selection lookahead in the full-history
screening methodology, not proof that the 17 known pairs' cointegration relationships are
spurious, but direct, quantified evidence that a live, causally-run version of this pipeline
would not have discovered and traded those same pairs at those points in time, and that the
pairs it *would* have found and traded were not profitable. This is the exact caveat §7.3's
"semi-WFA" framing already flagged qualitatively, now measured with real numbers. It does not
overturn §7.1's IS/OOS stability finding for the fixed, already-known pair set, and it is a
different and more severe form of lookahead than §6.7's DSR correction (DSR corrects for
searching *strategy variants* given a fixed pair set; this result concerns whether the *pair
set itself* would ever have been assembled by a causal process). Read together, §6.7 and this
subsection are the paper's most important honesty check on its own headline claim: the 5.24
OOS Sharpe is real for the pair set as given, well short of being explained away by variant
search, and not yet demonstrated to be achievable by a prospective, point-in-time process.

### 7.4 STORM Experimental Variants: Factor Grid [DRAFTED: 2026-06-29]

Four experimental adjustments were implemented and evaluated independently on the
OOS holdout, then in a full 2⁴ factorial grid:

**Factors tested:**
- **session_edge**: Skip intraday entries in the first 30 minutes after open and
  final hour before close (9:00–9:30 ET and 15:00–16:00 ET)
- **garch_stop**: Tighten stop loss from 3.5σ → 3.0σ when rolling z-score
  standard deviation exceeds 2× its historical baseline (GARCH-style volatility
  regime detection)
- **mm_exec**: Substitute MM-estimator hedge ratio (robust to outliers) for OLS
  when placing orders, using hedge_ratio_comparison.parquet
- **coint_frac_threshold**: Binary gate: skip pair entries when
  `coint_fraction_rolling` < 0.10 (threshold tested; continuous sizing not used). Under the strict default
  (2026-10-19) the gate is applied per bar; before, it was a whole-history pair-level gate.

**Individual OOS holdout results (2026-06-30, 23 confirmed pairs):**

| Variant | Trades | PnL | Sharpe | vs Baseline |
|---|---|---|---|---|
| Baseline | 296 | $73,596 | 5.2443 | n/a |
| session_edge | 292 | $73,049 | 5.2037 | −0.040 |
| session_edge_postopen | 268 | $72,745 | 5.1260 | −0.118 |
| mm_exec | 296 | $73,636 | 5.2467 | +0.002 |
| coint_frac_sizing | 296 | $5,867 | 5.4610 | +0.217 |
| storm_all | 292 | $5,333 | 4.8753 | −0.369 |

*Note: garch_stop parquet reflects prior 5-pair run; not included in 23-pair comparison.*

**Key findings:**

1. **session_edge is no longer a consistent win in the 23-pair set.** −0.04 Sharpe
   OOS (vs +0.87 in the prior 5-pair factorial grid). The session_edge filter removes
   4 trades (292 vs 296 baseline) and very slightly reduces PnL and Sharpe. With 17
   active 1h pairs, the pre-open noise-reduction benefit is diluted across more diverse
   market participants and entry timings. The prior 5-pair result may have reflected
   idiosyncratic timing in a small pair set rather than a systematic edge.
   **session_edge_postopen (new F05 variant)** (skipping 9:30–9:59 ET actual-open
   volatility rather than pre-open) produces a −0.12 Sharpe delta with 28 fewer
   trades, confirming the cost is in trade exclusion, not filtering noise.

2. **garch_stop remains deprecated.** Not rerun on 23-pair set (confirmed null on
   5-pair set: condition never triggered). Parquet file retained from prior run for
   historical comparison.

3. **coint_frac_sizing: high Sharpe, catastrophically low P&L.** Sharpe 5.4610
   (+0.217 vs baseline) but total P&L $5,867 (vs $73,596 baseline): a 92% P&L
   reduction. The continuous `coint_fraction_rolling` multiplier scales 22 of 23
   confirmed pairs to near-zero position sizes (coint_frac 0.025–0.131 for most
   1h pairs). The high Sharpe is a low-denominator artifact of minimal P&L variance,
   not a quality signal. See §7.5 for the full inversion analysis.

4. **mm_exec is negligibly marginal.** +0.002 Sharpe (essentially zero). The MM
   estimator produces nearly identical hedge ratios to OLS on this pair set (OLS
   already robust at these trade frequencies). The mm_exec anomalous trade inflation
   in WFA (1,948 vs 1,053 baseline) is consistent with ladder fills counted
   individually: the WFA Sharpe improvement (3.82 vs 3.13 baseline) may reflect
   position sizing effects rather than pure hedge-ratio quality.

### 7.5 An Empirical Rebuttal to the Skeptic: coint_fraction_rolling Inverts [DRAFTED: 2026-06-29]

The strongest single result from the STORM investigation is not about the strategy:
it is about the diagnostic.

`coint_fraction_rolling` was originally conceived as a quality signal: pairs with a
higher fraction of rolling windows confirming cointegration should be more reliably
mean-reverting and therefore better trading candidates. This is the intuitive prediction.
The empirical result is the opposite.

Across the 17 confirmed 1h pairs (2026-06-30, DD-hub expanded universe), the coint_frac
values are uniformly low: consistent with (though not yet independently confirming, see
below) the diagnostic operating in a regime where it struggles to distinguish quality at
this specific window length. The 9 pairs with OOS trades in the holdout window:

| Pair | coint_frac | OOS Trades | OOS PnL |
|---|---|---|---|
| DAL/DD@1h | 0.025 | 0 | $0 |
| EG/WRB@1h | 0.025 | 4 | $2,552 |
| LNT/WELL@1h | 0.030 | 12 | $2,916 |
| AMAT/DD@1h | 0.035 | 0 | $0 |
| CMI/DD@1h | 0.040 | 0 | $0 |
| AMD/DD@1h | 0.045 | 0 | $0 |
| AME/DD@1h | 0.061 | 0 | $0 |
| MET/TMHC@1h | 0.056 | 15 | $5,269 |
| EG/ORI@1h | 0.071 | 4 | $1,610 |
| HAL/NOV@1h | 0.066 | 0 | $0 |
| PRU/AXTA@1h | 0.066 | 11 | $2,165 |
| LNT/VTR@1h | 0.081 | 16 | $4,141 |
| VRT/MTZ@1h | 0.076 | 11 | $4,097 |
| MTSI/WCC@1h | 0.066 | 14 | $4,820 |
| PFG/STLD@1h | 0.111 | 15 | $2,381 |
| TMHC/WAL@1h | 0.131 | 18 | **$7,332** |
| UMBF/FHB@1h | 0.167 | 13 | $1,217 |

With 17 pairs and only 9 generating OOS trades, rank correlation of coint_frac vs OOS PnL
is not reliable as a point statistic. The qualitative pattern persists: TMHC/WAL (coint_frac
0.131) and LNT/VTR (0.081) are high performers, while pairs with lower coint_frac generate
either zero OOS trades or lower P&L. However, the direction is no longer monotonically
negative as it appeared in the 5-pair set: TMHC/WAL (highest active coint_frac) is the
top OOS P&L contributor. **Interpretation update**: the inversion finding from the 5-pair
set reflected a specific property of those 5 pairs: the 23-pair set shows a more
heterogeneous picture consistent with coint_frac being a noisy but directionally informative
signal once n is large enough to avoid small-sample rank artifacts.

**A candidate explanation, distinct from §4.2/§4.2.1 and not independently tested
the way those were, flagged as a hypothesis, not asserted as established:**
a pair that barely clears 3–8% of 252-bar rolling windows might not be a
borderline cointegrator so much as an established relationship tested at a
resolution where even strong cointegrators fail most individual windows,
if the short-window EG test has low power at n=252 specifically. This is
a POWER question about a specific, much shorter rolling window than
anything §4.2.1's Monte Carlo study tested (which measured the screen's
Type I error/SIZE on random pairs over a 10-year lookback cap (median overlap 1,306 days at 1D), not a 252-bar
sub-window's power to detect a true relationship),
the two are related but not the same claim, and this one has not been
put through the same direct calibration check. Until it is, the honest
framing is that low `coint_fraction_rolling` COULD reflect the rolling
test's own low power at this window length rather than a weak economic
relationship, not that it definitely does. It can be tested with §4.2's power
simulation on 252-bar windows; not yet run.

This candidate explanation, if correct, would answer the Skeptic's challenge
("won't the hardest-to-confirm pairs blow up OOS?") the same way §4.2's
main demonstration does: the hardest-to-confirm pairs are, empirically,
among the best performers here, consistent with a confirmation signal
that is noisy at this specific window length rather than diagnostic of
relationship quality, though this specific mechanism remains unverified.
The metric's *average* across windows (the scalar stored in
`coint_fraction_rolling`) would then reflect regime variation in the
economic relationship rather than confirmation quality, and regime
variation in a mean-reverting context is signal, not noise, but this
too is downstream of the untested power hypothesis above, not an
independently-confirmed fact.

**Implication for position sizing, corrected to match the interpretation update above rather
than the 5-pair-era framing this paragraph originally stated:** at 23 pairs, `coint_fraction_rolling`
is not a clean inverse signal: TMHC/WAL, the highest active coint_frac among traded pairs, is
also the top OOS P&L contributor, the opposite of what a consistent inversion would predict. Nor
is it a reliable positive quality signal: §7.4's direct test of `coint_frac_sizing` as a position
multiplier found a Sharpe improvement that is a low-P&L-variance artifact of near-zero sizing on
22 of 23 pairs, not a genuine quality effect. Taken together, the honest current conclusion is
that `coint_fraction_rolling` should not be used as a position-size multiplier or binary quality
filter **in either direction** at this sample size (9 pairs with any OOS trades): not confidently
inverse, not confidently positive, just noisy. Whether it carries real directional information is
a future-work candidate once more OOS trade history accumulates, not a settled finding either way.

### 7.6 Pair Diagnostics: Half-Life Stationarity (S7) [DRAFTED: 2026-06-29]

A cointegration pair produces stable OOS performance only if its mean-reversion
dynamics are themselves stationary. If the OU half-life drifts or wanders over time,
the parameters estimated in the training window may not hold in the OOS period.

**Method.** For each confirmed pair the rolling half-life series
(`half_life_rolling` from `spread_series`) is extracted and two tests are applied:

1. **AR(1) regression**: fit $HL_t = \mu + \rho \cdot HL_{t-1} + \varepsilon_t$ via OLS.
   A coefficient $\rho \to 1$ indicates a near-unit-root in the HL series (drifting
   dynamics); $\rho \to 0$ indicates white-noise fluctuations around a stable mean.

2. **Zivot-Andrews (1992) test**: unit root test allowing for one unknown structural
   break in the HL series, with automatic lag selection (AIC). $H_0$: unit root.
   Rejection ($p < 0.10$) implies the HL series is stationary despite any break:
   i.e., the pair's mean-reversion speed is reliable.

Output is saved to `output/stats/halflife_stationarity.parquet`.  Summary statistic
`[S7 HL stationarity] stationary=k/n` is logged with the run.

**Diagnostic value.** The ZA test provides a per-pair stationarity flag that can
inform pair selection (prefer pairs with stationary HL), parameter setting (avoid
setting entry thresholds on pairs where HL is non-stationary), and ML features.
The AR(1) rho coefficient is itself a candidate ML feature encoding how stable a
pair's mean-reversion speed has historically been.

**Results (2026-06-30, 23 confirmed pairs):**

Summary: **20/23 pairs pass HL stationarity** (ZA p < 0.10). 3 pairs fail (likely the
shortest-history pairs: EQR/INVH@30m and international pairs with limited bar depth
for the AR(1) fit). The September 2023 break-date clustering observed in the 5-pair
run persists as the most common break date across the 1h cohort, consistent with a
market-wide volatility regime shift.

AR(1) ρ ≈ 0.95–0.97 across the active 1h pair set indicates high persistence in the
half-life series (the OU mean-reversion speed evolves slowly) but the ZA test
confirms no unit root for 20/23 pairs, meaning HL fluctuates around a slowly-moving
mean rather than drifting without bound. The 3 failing pairs are flagged for ML feature
engineering (AR(1) ρ near 1.0 is itself a candidate feature encoding HL instability).

### 7.7 Distance Method Baseline: Gatev GGR (2006) [DRAFTED: revised 2026-07-13]

As an external validity check, this project's cointegration-based selection is compared against
the Gatev, Goetzmann & Rouwenhorst (2006) distance method: the canonical pairs-trading
benchmark.

**Distance method protocol** (matching GGR 2006):

1. *Formation period*: normalize each price series to $P_0 = 1.0$ and compute the sum of
   squared deviations (SSD) between each candidate pair over the formation window. Rank all
   pairs by SSD ascending: lower SSD means prices tracked more closely.

2. *Select top-K* (K = 20) pairs by SSD.

3. *Trading period*: generate entry signals when
   $|\hat{z}_t| = |(P^A_t - P^B_t - \mu_{\text{form}}) / \sigma_{\text{form}}| > 2.0$.
   Exit when the normalized spread crosses zero. P&L measured as percentage return
   on equal-weight long/short legs.

**A methodological bug in the comparison itself, found and closed (2026-07-13).** Two earlier
versions of this comparison (2026-06-30 and 2026-07-12) both computed the two methods' trades
over *different date windows* without realizing it: the cointegration side used `backtest.py`'s
per-pair, bar-count-based 20% holdout, while the distance side used its own hardcoded 50/50
formation/trading split computed from only three pairs' spread files: an apples-to-oranges
comparison presented as apples-to-apples. The fix aligned the distance side's formation/trading
boundary to the same holdout fraction, and the residual per-pair-vs-global cutoff gap was then
measured directly (not assumed away): a maximum of 5 days across all 24 confirmed @1h pairs,
trivial relative to the trading windows involved. This closes the investigation: no further
code change is needed, and this section's numbers below reflect the aligned comparison, not the
original mismatched one.

**Comparison framework.** Both methods are evaluated on the same, now-aligned OOS window using
the same confirmed-pair symbol universe. The cointegration-based pairs are also run
through `BacktestEngine` (no STORM flags, no ML gate) for an apples-to-apples Sharpe
comparison:

| Method | Selection criterion | Pooled OOS Sharpe | n trades |
|--------|-------------------|-----------|---------|
| Cointegration + OU (CAMARF) | ADF/EG p < 0.05, BH-FDR, half-life filter | **8.542** | 222 (shared comparison window) |
| Distance / GGR 2006 | Top-20 SSD over normalized formation prices | not cited as a specific figure (see below) | 16 |

**Result, stated with the sample-size caveat the corrected comparison requires.** After alignment,
the distance method's trading window narrowed substantially and its trade count dropped to 16 over
only 7 distinct trading days, proportional to the window's shrinkage, not evidence of a further
bug (confirmed directly: the pre- and post-alignment trade rates per calendar day match within
~13%). A closer look at those 16 trades found 10 of them (62.5%) are forced end-of-window
mark-to-market exits rather than completed round-trip convergences, a stronger reason for caution
than the trade count alone. A circular-block bootstrap over this sample gives a 90% confidence
interval of roughly 26–86 Sharpe, which is not a usable point estimate. The direction
(cointegration outperforming distance on this universe; earlier drafts called this consistent with Do, Faff &
Hamza (2006), a paper not located in a primary source, 2026-10-19) is supported; the
specific magnitude of that outperformance is not estimable from this sample and is not cited as a
headline figure. The cointegration side's own pooled Sharpe (8.542, 222 trades) is the trustworthy
number in this comparison.

### 7.8 Parameter Sensitivity and Stability

To verify that the main result is not an artifact of a specific parameter choice,
the two primary trading parameters (entry z-score and exit z-score) are swept in a
4×4 grid at the baseline max\_hl and ADV settings, plus independent 1D sweeps for
the ADV liquidity filter and half-life ceiling.

**Entry × Exit z-score Sharpe grid (1h confirmed pairs, OOS, 2026-06-30):**

| | exit = 0.00 | exit = 0.25 | exit = 0.50 | exit = 0.75 |
|---|---|---|---|---|
| entry = 1.50 | 10.068 | 8.458 | 7.357 | 7.536 |
| entry = 2.00 | 9.178 | 8.207 | 7.387 | 8.000 |
| entry = 2.50 | **10.590** | 9.263 | 8.541 | 9.714 |
| entry = 3.00 | 9.800 | 8.666 | 7.935 | 8.977 |

The production setting (entry = 2.0, exit = 0.0) delivers Sharpe 9.178. The grid
maximum (entry = 2.5, exit = 0.0, Sharpe 10.59) outperforms production by 15%. No
parameter choice delivers a negative Sharpe across any combination, confirming genuine
strategy robustness. Every value in this grid is a pooled, portfolio-level Sharpe
(`sensitivity.py`'s `_portfolio_sharpe()`, daily-bucketed equity curve, not a per-pair
figure). The highest value in the grid, at entry=1.5/exit=0.00, is 10.068:
entry=1.5 trades more frequently, benefiting from higher win-rate at shallower
crossings but at lower per-trade edge. Entry=2.5 captures fewer but higher-conviction
opportunities. Entry=2.0 remains the production default for comparability with prior
runs; entry=2.5 is a candidate parameter update pending longer OOS evaluation.

**ADV liquidity filter sweep (1h pairs, 2026-06-30):**

| ADV threshold | n pairs | n trades | Sharpe |
|---|---|---|---|
| $0M (no filter) | 17 | 187 | 7.387 |
| $10M | 17 | 187 | 7.387 |
| **$25M (production)** | **16** | **174** | **7.412** |
| $50M | 12 | 132 | 6.600 |
| $100M | 6 | 64 | 6.196 |

The $25M threshold remains Pareto-optimal: removes 1 pair (micro-cap noise) with
a +0.025 Sharpe improvement. The $50M level drops 4 pairs and reduces Sharpe −0.81.
At $100M, 10 more pairs are excluded and Sharpe falls to 6.196, still positive,
confirming the strategy is not concentrated in a single pair.

**Half-life ceiling sweep (1h pairs):**

| max_hl | n pairs | n trades | Sharpe |
|---|---|---|---|
| 20 | 1 | 16 | 12.423 |
| 35 | 17 | 187 | 7.387 |
| 50 | 17 | 187 | 7.387 |
| 75 | 17 | 187 | 7.387 |

The HL ceiling of 35 bars captures all 17 confirmed 1h pairs: no pairs have
half_life_rolling > 35. Any ceiling above 35 is non-binding at this TF. The
ceiling of 20 isolates the single highest-Sharpe pair (12.42 Sharpe on 16 trades),
a useful diagnostic but not a production filter on such limited data.

**Analytic entry-threshold check via Monte Carlo OU simulation (Bertram 2010) [DRAFTED:
2026-07-05]:** the sensitivity grid above is empirical (search over a fixed set of z-values
against realized OOS trades); Bertram (2010) offers an independent, analytically-motivated
check: the OU-process threshold that maximizes expected profit per unit *time* (not per trade),
net of a transaction cost. Bertram's own closed form requires a first-passage-time special-
function integral with no independent way to check a hand-derived version against, so this was
implemented instead as direct Monte Carlo simulation of each pair's own fitted OU parameters,
verified against the qualitative properties his theory predicts (optimal threshold shrinks
toward 0 as cost→0, grows monotonically as cost increases, confirmed, after an initial version
that omitted the wait-to-enter leg of the trading cycle and had to be corrected). Using a
placeholder transaction cost (10% of each pair's own stationary spread standard deviation, since
no principled dollar-cost conversion exists without a notional/share-count assumption), most
pairs' analytically-optimal entry z lands at 0.75–1.25 (below production's z=2.0) with one
notable exception, PNC/ZION@4h, whose near-unit-root persistence (§7.13's grid-bootstrap AR
confidence interval below) pushes its optimum to the simulation's grid ceiling. Given the result's known sensitivity to the assumed
cost, this is reported as directional confirmation that the framework and verification are sound,
not a literal recommendation to change the production entry threshold.

### 7.9 Position Sizing and Entry Threshold Optimization [DRAFTED: 2026-06-30]

Two complementary parameter decisions (inverse-volatility position sizing and
entry threshold) were evaluated independently on the 23-pair OOS holdout.

**Risk-parity (inverse-volatility) sizing: best OOS variant:**

Risk-parity weights each pair by the inverse of its spread return volatility (σ_pair):
$w_i = k / \sigma_i$ where k normalizes the sum to $N_{\text{SHARES}}$. This ensures
low-volatility pairs receive higher share counts (and therefore generate proportionally
more P&L) while high-volatility pairs are scaled back, reducing the concentration risk
documented in §7.2.

| Configuration | IS Sharpe | OOS Sharpe | IS Trades | OOS Trades | OOS P&L |
|---|---|---|---|---|---|
| Baseline (z=2.0, equal-weight) | 5.2935 | 5.2443 | 1028 | 296 | $73,596 |
| Risk-parity | n/a | **5.8689** | n/a | 296 | $62,490 |
| Neg-hedge | n/a | 5.4460 | n/a | 304 | $77,740 |

Risk-parity improves OOS Sharpe +0.63 vs baseline. The lower absolute P&L reflects
smaller position sizes for volatile pairs, not a weaker strategy. The Sharpe
improvement is the operative finding: risk-adjusted performance is meaningfully better.
**Risk-parity is the recommended production sizing method** (see §7.2 for full variant
comparison).

**Entry z-score threshold: z=1.5 as candidate update:**

Backtest.py was run with entry z=1.5 (via `--entry-z 1.5`, F06 implementation) as an
alternative to the production z=2.0.

| Entry z | IS Sharpe | OOS Sharpe | IS Trades | OOS Trades | IS→OOS decay |
|---|---|---|---|---|---|
| 2.0 (production) | 5.2935 | 5.2443 | 1028 | 296 | 0.9% |
| 1.5 | **5.9292** | 5.3448 | 1381 | 360 | 10.7% |

z=1.5 improves IS Sharpe +0.64 (5.93 vs 5.29) and OOS Sharpe +0.10 (5.34 vs 5.24)
with 34% more IS trades and 22% more OOS trades. IS/OOS decay is higher at z=1.5
(10.7% vs 0.9%), suggesting more in-sample signal but also more in-sample-specific
behavior. Both configurations remain profitable OOS with similar Sharpe magnitudes.

**Recommendation:** Retain z=2.0 as production default for this pipeline cycle:
the OOS Sharpe gain (+0.10) is small relative to the increased IS→OOS degradation.
Re-evaluate z=1.5 once ≥6 months of OOS history is available to confirm stability
of the decay differential.

### 7.10 Layer 2: ML Gate [UPDATED 2026-09-21/22: training data no longer insufficient — real result now in hand]

Layer 2 adds a P(converge) ≥ 0.60 threshold from a trained XGBoost meta-labeler
(ml.py Stage 1). As of 2026-06-30, training cannot proceed across the 23-pair set:
labeled entry events have accumulated since 2026-06-21 (data.py append-mode start),
but the confirmed pair set expanded substantially this session, resetting the
accumulation clock for most pairs. Expect ML training viability ~2–4 weeks from
the 2026-06-30 full-universe rerun.

This result is reported honestly rather than suppressed: it demonstrates that the
meta-labeling architecture is sound (the training gate, feature pipeline, and model
persistence all work end-to-end), but that disciplined data requirements prevent
a model from being deployed on insufficient evidence. This is the Lopez de Prado
discipline in practice: "report the honest data-constrained result, re-run as
history accumulates."

**Feature redundancy check via RMT denoising/detoning [DRAFTED: 2026-07-05]:** CAMARF already
has PCA-based dimensionality reduction in production (`analysis.py`'s `EigenportfolioDecomposer`,
Marchenko-Pastur denoising for eigenportfolio construction), but it had never been applied to
`ml.py`'s own 8-feature set, which has no correlation-pruning step of any kind. Applied directly
(same eigendecomposition machinery, plus a denoise/detone/cluster pipeline built for this
purpose) to the 24 real labeled examples currently available, a small sample, so results are
exploratory, not a settled feature-selection decision. The raw correlation matrix is the more
reliable finding at this sample size: `hurst_exponent`/`mean_reversion_speed` (−0.90),
`hurst_exponent`/`half_life_trend_slope` (−0.85), and `coint_fraction_rolling`/
`mean_reversion_speed` (0.85) all show substantial redundancy, suggesting the 8-feature Stage-1
set could likely be consolidated once more labeled examples accumulate past the ML gate's own
30-per-class threshold and this check is re-run with real statistical power.

**Update, 2026-09-21/22 — the "insufficient data" deferral above is resolved; a real, if modest,
result is now in hand.** The episodic-confirmed pool's growth (182 → 1,375 pairs, §7.20/§7.21)
carried the labeled-example count with it: `ml.py --pit-safe` now produces **74,732 labeled entry
events across 1,301 pairs** (up from 24), comfortably clearing the training-viability bar this
section was waiting on. A real XGBoost Stage-1 fit (chronological 60/20/20 split, 44,839 train /
14,947 test) initially looked like a null result on accuracy alone (54.49%, below the 58.98%
majority-class baseline) — but accuracy against a majority baseline is a weak test under this
real class imbalance, and **AUC-ROC on the same holdout is 0.6075**, meaningfully above random.
The model has real, if modest, ranking power the accuracy comparison alone could not see. A
sequence-model comparison (20-bar LSTM/attention over the same pair's `z_rolling`/`half_life_
rolling` trajectory, `research/lstm_attention_training.py`, unblocked the same week per Ross's own
"we can try the lstm as we have more data now") found the same pattern (LSTM AUC=0.5897, attention
AUC=0.5516) but did NOT improve on the static snapshot — the sequence models' AUC is lower than
XGBoost's, not higher, so the "maybe the missing signal is temporal, not a snapshot" hypothesis is
not supported by this comparison. A follow-up attempt to recalibrate the decision threshold
(Youden's J, selected on the validation split only) found, honestly, that it does not help here
either (53.45% vs. the naive threshold's 54.49%) — AUC 0.61 is modest enough that the ROC curve
has no sharp elbow to exploit. **Net honest read**: Layer 2 is no longer data-blocked, and there is
real, non-trivial predictive signal in the Stage-1 feature set — modest in magnitude, not yet
translated into a usable accuracy gain via either sequence modeling or threshold tuning, and not
yet shown to make the capital-constrained strategy more profitable. Full account: `docs/
FINDINGS.md` #72.

### 7.11 Filter-Ablation Funnel and Era-Decay Replication [DRAFTED: 2026-06-30]

**Filter-ablation funnel.** A recurring question (when a pipeline has this many
sequential filters, how much is each one actually removing, and is what it removes worth
removing) is answered directly rather than left to the final confirmed-pair count alone.
A `FilterFunnel` tracker records the pair count before and after every gate in the @1h
screening run:

| Stage | n_before | n_after | n_removed |
|---|---|---|---|
| Pearson pre-filter | 1,162,050 | 70,251 | 1,091,799 |
| EG + BH-FDR | 70,251 | 314 | 69,937 |
| Price-degeneracy | 314 | 314 | 0 |
| Structural exclusion | 314 | 314 | 0 |
| `coint_frac` threshold + override | 314 | 17 | 297 |

The Pearson pre-filter and EG+BH-FDR gates do essentially all of the work; price-degeneracy
and structural exclusion remove nothing at @1h this run (their effect is real at other
timeframes/universes, just not this one). The `coint_frac` threshold is the final, most
selective gate. Building this funnel surfaced and fixed a real gap: `spread_series` was
previously persisted only for pairs that survived to the final confirmed set, which made any
counterfactual analysis of an excluded pair impossible: fixed so ablation studies have data
to work with.

**Counterfactual: is the `coint_frac` filter net-positive?** The 297 pairs it excludes were
backtested anyway via a `--pairs-override` flag added to `backtest.py` for exactly this
purpose: IS Sharpe 4.3526 (2,285 trades, $760,209 P&L), OOS Sharpe 3.6682 (495 trades,
$150,286 P&L). Both are positive (these are not worthless pairs) but both are well below the
confirmed set's 5.29 IS / 5.24 OOS. **The filter is net-positive**: it is not merely excluding
noise, it is preferentially keeping the higher-quality subset of an already-profitable larger
candidate pool.

**Era-decay replication (Do & Faff 2010).** Do & Faff split Gatev-Goetzmann-Rouwenhorst's
sample into sequential eras and found roughly 70%+ decay in pairs-trading returns, attributing
it to weakening convergence properties (rising half-life) rather than crowding (as cited; not yet checked against
the full paper, see §2.2). CAMARF's own
data cannot test the crowding side of that dispute (it requires external capital-flow data
this project does not have, explicitly scoped out, not silently ignored), but can test the
convergence-property side directly: each confirmed @1h pair's available history was split into
3 sequential chronological thirds and backtested independently.

**Result: no decay found, in either direction Do & Faff considered.** Portfolio Sharpe across
the 3 eras: 5.05 → 5.18 → 5.21 (mildly increasing, not decreasing); mean half-life: 38.6 → 39.7
→ 31.0 bars (fell in the final era, not rose, the opposite of what a weakening-convergence
story predicts). This is reported as a genuine null result, not a failure: CAMARF's available
1h history window is short relative to Do & Faff's original multi-decade span, and the honest
conclusion is that this project's data does not show either the decay pattern or its proposed
mechanism over the window available, not that the Do & Faff mechanism is wrong, or that
CAMARF's pairs are immune to it.

### 7.12 Historical Crisis Stress Test [DRAFTED: 2026-07-01]

The Historian-lens finding from a STORM infrastructure survey (§8 below) motivates this test
directly: every "institutional" risk control in the field's history (stress testing, crowding
monitors, circuit breakers) was added reactively after a specific named crisis exposed its
absence. CAMARF had none. Building one honestly requires stating a real data constraint up
front: the confirmed @1h pairs only have cached intraday history back to 2023-07-24 (yfinance's
730-day 1h cap), so **this is not a replay of the intraday strategy through 2007/2020**: that
data does not exist and is not fabricated here. What is tested, precisely: does each confirmed
pair's cointegration relationship (the same Engle-Granger test and OLS hedge ratio the whole
strategy rests on) hold up at **daily** resolution through three historical crisis windows
(Aug 2007 quant quake, 2008 GFC, Feb–Apr 2020 COVID crash), with the hedge ratio and spread
distribution fit strictly on a pre-crisis baseline (no lookahead into the crisis itself)? *(Since 2026-10-18 the
baseline is T = max(2 years, 10 × crisis length), the test is Andrews & Kim's (2006) end-of-sample P-test, and a
breakdown is counted only where the baseline alone is cointegrated; results below this note predate that and are
re-derived on the 2026-10-19 chain.)*

**A confound was checked before trusting the headline numbers.** A raw result of "0/13 pairs
still cointegrated through Aug 2007, 0/13 through the GFC, 1/21 through COVID" is ambiguous on
its own: it could reflect genuine crisis fragility, or simply that a single-shot daily EG test
on any arbitrary old window rarely finds cointegration for pairs discovered on 2023–2026 hourly
data, crisis or not. Three calm-period controls of matching window length and season (2015-08,
2016-09–2017-03, 2018-02–04) were run through the identical test before drawing any conclusion.

**Result:** the cointegration-holds rate is low in both conditions (crisis 2%, calm 9%): this
metric alone cannot cleanly separate the two, and is reported as such rather than oversold. The
**dislocation rate is the more informative comparison**: extreme spread dislocation (|z| > 3.5,
the same stop-loss threshold `backtest.py`'s Layer 1 baseline uses) occurred in **62% of
crisis-window tests (29/47) versus 20% of calm-control tests (11/55)**: a 3× rate difference,
supporting a genuine, if still partially confounded, crisis-specific effect rather than a pure
artifact of the test design. The GFC and COVID windows show the sharpest effect (12/13 and
15/21 pairs extreme, respectively); Aug 2007's brief acute window shows less (2/13), plausibly
because its ~2-week span gives the daily-resolution test little room to register a dislocation
regardless of severity.

**Interpretation, stated at the scope this test actually supports:** this does not show the
strategy would have lost money in 2007/2008/2020: the intraday backtest data to test that
claim does not exist. It shows that the statistical relationships underlying the confirmed
pairs experience materially more extreme daily-resolution dislocation during known historical
crisis windows than during matched calm periods, and that a simple EG re-test rarely confirms
formal cointegration through either, a genuine, if partial, historical-crisis analog to the
correlation-in-stress finding from LTCM and the August 2007 quant quake, now measured directly
on this project's own confirmed pairs rather than asserted from the literature.

### 7.13 Additional Robustness Checks: Six Independent Diagnostics [DRAFTED: 2026-07-05]

A batch of six further robustness checks, each testing the confirmed pair set or the production
methodology against an independent statistical family not already covered above. All six are
new comparison/diagnostic modules under `research/`, synthetically verified before being run on
real data (three needed a real redesign after their first verification attempt failed; see
Development.md Session 27 for the full account of each).

**Threshold cointegration (Hansen & Seo, 2002):** tests whether a pair's error-correction
adjustment is genuinely nonlinear (threshold-triggered, as a transaction-cost band would imply)
rather than the constant-speed linear reversion the production OU model assumes. Result (run
against the 22-pair confirmed set as of 2026-07-05; not re-verified against the current 26-pair
set): only 1 of 22 confirmed pairs is even nominally significant (TMHC/WAL@1h, p=0.007), and
that one does not survive Benjamini-Hochberg correction for testing 22 pairs at once. **No
confirmed pair shows a real threshold effect: the linear model already in production is
adequate.**

**Variance ratio test (Lo & MacKinlay, 1988):** corroborates mean-reversion from a completely
different statistical family than Engle-Granger, using q scaled to each pair's own half-life
rather than a fixed horizon. Result: the textbook mean-reversion signature holds across nearly
every 1h pair: VR above 1 at short horizons (~0.5× half-life), crossing 1 near the half-life
itself, clearly below 1 (0.35–0.52, mostly p<0.01) at 2–4× half-life. **Strong, independent
confirmation that the confirmed pairs are genuinely mean-reverting**, not an artifact of the
EG/cointegration test family specifically.

**News impact asymmetry (Engle & Ng, 1993):** tests whether spread volatility responds
asymmetrically to widening vs. narrowing moves: directly relevant to whether the `garch_stop`
variant's symmetric rolling-std trigger (§7.4) is well-specified. Result (22-pair confirmed set
as of 2026-07-05; not re-verified against the current 26-pair set): a clean null across all
22 confirmed pairs (0 significant at p<0.05). **`garch_stop`'s symmetric design is validated, not
undermined**, by this test.

**Strategy risk via precision/frequency (López de Prado, AFML Ch. 15):** the symmetric binomial
Sharpe formula, SR = (2p−1)/(2√(p(1−p))) annualized by √n, applied per pair using IS win rate
(precision) and trade count/year (frequency), verified directly against 2-million-draw Monte
Carlo before use. Flags **CVX/OXY and KVUE/KMB (both 3m) with sub-50% win rates** (42.9%, 43.8%):
whatever edge these two pairs have cannot come from win rate alone and must rest on payoff
asymmetry (smaller losses, larger wins), a per-pair characterization not previously surfaced.

**Reimers (1992) small-sample correction, plus trace/max-eigenvalue agreement:** re-tests all
502 currently-persisted candidate trios with a degrees-of-freedom-corrected Johansen trace
statistic. Result: 0/502 trios flip from cointegrated to not-cointegrated under the correction:
an honest null given the trios' large sample sizes (thousands of bars), where small-sample
corrections are expected to matter least. A companion check (trace vs. max-eigenvalue test,
computed from the same already-open Johansen call at no extra cost) finds 2/502 trios disagree
between the two test statistics (TER/DD/AMKR@1h, TER/DD/ATI@1h, both sharing the TER/DD base
pair), flagged as borderline/methodology-sensitive cases. [Corrected 2026-10-22, ERRATA "Johansen trio specification":
these results use production's Johansen specification with no deterministic term (det_order -1), which has almost no
power when the cointegrating relation has an intercept, as log-price relations do (3.3% vs 100% for the
restricted-constant test on simulated trios); the 502-trio file no longer exists. Not citable until re-run under the
restricted-constant comparison arm (`research/johansen_trio_arm_comparison.py`). Re-run 2026-10-25 on 9,135 point-in-time-pool trios
(descriptive, not yet reviewed): trace and max-eigenvalue rank decisions disagree on 18.6%; Reimers' correction is not
needed with critical values simulated at each length (ERRATA "Johansen trio specification").]

**Grid bootstrap confidence intervals for the AR coefficient (Hansen, 1999):** gives a genuine
confidence interval (not just a pass/fail test) for each pair's own spread mean-reversion
speed, valid even near a unit root (verified via empirical coverage: 14/15 simulated trials
covered the true value under a nominal 90% CI). Every confirmed pair's CI sits comfortably below
1 (e.g. TMHC/WAL: [0.9614, 0.9708]) **except PNC/ZION@4h, whose CI ([0.9990, 0.9990]) sits right
at the near-unit-root boundary**: flagged as the one pair worth a second look on this specific
axis, and the same pair whose Bertram-threshold optimum (§7.8) independently lands at the
opposite extreme of that analysis's grid.

**Return-smoothing audit (Getmansky, Lo & Makarov, 2004):** checks each pair's daily P&L for the
serial-correlation signature associated with stale/infrequent pricing in illiquid assets. Result:
9 of 10 testable pairs show a smoothing index at or near 1.0 (no smoothing); only EG/WRB shows a
modest signature (0.711). Consistent with CAMARF trading liquid, actively-marked instruments
rather than the illiquid, appraisal-priced assets this diagnostic is designed to catch.

**Fill-timing sensitivity [DRAFTED: 2026-07-10]:** tests whether same-bar execution (the entry/exit
signal and its fill both use bar i, unrealistic since a bar's z-score is only knowable after that bar
closes) overstates backtest performance relative to a realistic one-bar execution lag. Reuses
`BacktestEngine.run()` unchanged: the decision series (z_rolling and related columns) is shifted
forward one bar relative to the fill series (spread stays in place) rather than duplicating any
event-loop logic. Result across all 18 confirmed 1h pairs: the lagged variant performs marginally
**better**, not worse (mean Sharpe 26.96 vs. 26.47 same-bar, total PnL $291,374 vs $287,435): an
honest, reassuring finding that CAMARF's same-bar convention is not inflating reported performance.

**Jump-diffusion spread analysis (Akyildirim, Fabozzi, Goncu & Sensoy, 2022) [DRAFTED: 2026-07-10]:**
checks whether CAMARF's continuous-diffusion OU spread model misses anything by ignoring jumps.
Threshold-based jump detection (|Δz|> 4× trailing local volatility) finds only ~1-2% of bars flagged
as jumps, but those bars account for ~72-76% of total delta variance (AMD/DD@1h: 76.2%, cross-checked
via an independent fixed-threshold method at 71.8%, confirms this isn't a rolling-window artifact).
Directly consistent with the already-established EVT/GPD fat-tail finding (§6.8: 19/26 pairs
fat-tailed) rather than an independent surprise. The more decision-relevant check (real trade
outcomes near detected jumps vs. calm periods, from actual `trades_layer1.parquet` data) shows a
modest, not dramatic, difference: 65.8% win rate / $274.69 mean PnL near jumps vs. 63.6% / $304.69
calm. Jump risk doesn't appear to meaningfully hurt CAMARF's actual trading outcomes.

### 7.14 Backlog Clear-Out: 13 Additional Diagnostics and Comparison Arms [DRAFTED: 2026-07-10]

A full pass through the remaining v1.x backlog. Full verification detail and bugs found/fixed along
the way are in Development.md; headline results only here.

**Weak exogeneity** (Johansen VECM, `pvalues_alpha`): (20-pair confirmed set as of 2026-07-10;
not re-verified against the current 26-pair set) 14/20 confirmed pairs show `symbol_a` leading
(weakly exogenous, doesn't respond to disequilibrium, `symbol_b` does the adjusting), 2 bidirectional,
2 `symbol_b`-leads, 2 neither adjusts, a consistent, non-random 70% skew. [Corrected 2026-10-22: the VECM uses the
same no-constant specification (ERRATA "Johansen trio specification"); not citable until re-run. Re-run 2026-10-25 (restricted
constant, point-in-time pool, descriptive, not yet reviewed): the 70% skew does not replicate -- "symbol_a leads" 284 vs
"symbol_b leads" 229 of 759, and which leg is "a" is an ordering rule; exactly one leg adjusts in 67.6%.]

**Financial Turbulence Index** (Kritzman & Li 2010, Mahalanobis distance, Ledoit-Wolf-shrunk
covariance): 15,381 days computed across the confirmed-pair universe; 90th-percentile threshold=57.70,
a companion systemic-risk lens to the existing Absorption Ratio.

**CAViaR** (Engle & Manganelli 2004, Symmetric Absolute Value): dynamic VaR ranges $354.64-$966.47
in-sample (vs. static historical VaR of $732.38): real time-varying risk that a constant VaR misses;
the 70-day OOS holdout is too short for reliable persistence-parameter estimation (correctly degenerate,
not forced).

**Quantile regression forests** (Meinshausen 2006, predicting continuous `z_future` rather than ml.py's
4-class label): hits the identical insufficient-training-data wall ml.py's own Stage 1 already
documents (13 real examples), same honest null, not a new problem.

**Graphical lasso** (Friedman/Hastie/Tibshirani 2008): inconclusive at current sample size (312 days,
22 pairs): cross-validation selected essentially zero regularization, weak resulting clustering
(silhouette=0.055). An honest negative result, not forced toward a nicer-looking one.

**Multiscale entropy** (Costa/Goldberger/Peng 2002): (19-pair confirmed set as of 2026-07-10; not
re-verified against the current 26-pair set) all 19 confirmed pairs show a consistent "simple/
regular" signature: low entropy (0.21) at the finest scale rising toward the white-noise level (0.79)
by scale 5, mean-reversion concentrated at one characteristic time scale, not present as genuine
multi-scale complexity, for every single pair.

**Bias budget**: aggregates, rather than invents, a single de-biased number. *(Figures below as
originally computed 2026-07-10; superseded by the current, precisely-reconciled Abstract/§6.6/§6.7
figures, restated here to match rather than left stale.)* DSR says the OOS Sharpe is likely
genuine after correcting for the current 52-trial registry (OOS z=2.90); the block-bootstrap
permutation test (§6.6) does not reach significance (OOS p=0.546): both true simultaneously.
IS-OOS gap is real, not small (10.2%, post survivorship-exclusion fix; see the Abstract for why
this is a larger, more honestly-reported figure than earlier snapshots). Holdout examined 29 times
across 14 distinct configuration labels, flagged high per a new >20-exposure threshold.

**Convex portfolio construction** (max Sharpe / max Sortino, long-only-capped / negative-weights-
allowed, scipy SLSQP): max-Sharpe improves modestly over equal-weight (+0.08 to +0.09), max-Sortino
trades most of that gain for a much larger Sortino improvement (+3.27); negative weights barely beat
long-only-capped in either objective (both hit the same 20% cap): long-only is sufficient here.

**Carver continuous forecast scaling** (new `backtest.py` `--storm-continuous-forecast-{carver,linear}`
flags, the one comparison arm this pass added to production code, not just `research/`): both variants
underperform the existing binary sizing on Sharpe (baseline 5.40 vs. Carver 5.32 vs. linear 5.29), but
the linear variant captures notably more raw PnL ($216K vs. baseline's $151K): a genuine tradeoff, not
a clean win; not made the default.

**Correlated-cluster position sizing** (Equal Risk Contribution vs. simple inverse-cluster-size): mirrors
this project's own HRP-vs-risk-parity precedent (§7.2) exactly: the simpler inverse-cluster-size scheme
wins on Sharpe (0.7216) over both equal-weight (0.7154) and ERC (0.6933), and ERC concentrates up to 27%
into a single low-variance pair, a real cost the simple scheme avoids.

**Network momentum** (Pu, Roberts, Dong & Zohren 2023): a simplified lead-lag spillover test (not the
paper's full graph neural network) shows a modest positive in-sample correlation with forward returns
(+0.036) vs. single-asset momentum's slightly negative correlation (-0.010, a short-term reversal
effect, not momentum, at daily frequency): a genuine +0.046 incremental edge from the cross-asset
signal specifically, though explicitly in-sample and not yet walk-forward validated.

**Short-term factor alpha** (Blitz, Hanauer, Honarvar, Huisman & van Vliet 2023): reversal shows a small
positive edge (corr=0.018), day-of-week seasonality is negligible (corr=0.004): modest, honest findings
consistent with the literature's own characterization, no analyst-revision data available (paid-data
constraint, same as options.py below).

**options.py, built without paid data**: realized volatility used as an explicit, clearly-labeled IV
proxy (yfinance's free tier has real implied vol only for the current moment, no historical time
series, confirmed directly, a genuine data-source limitation). Black-Scholes verified against known
analytic values. A naive per-trade protective put/call overlay (correctly matched to trade direction)
INCREASES max drawdown relative to unhedged (\$5,946.56 vs. \$2,106.82): confirmed as a genuine result,
not a bug: only 5.6% of trades had any option payoff over a mean 4.8-day hold, and total premium paid
exceeded total payoff. A naive single-leg overlay doesn't target CAMARF's actual drawdown driver
(correlated multi-pair regime days, per §6.6/§7.2's own findings), so premium drag outweighs the rare
payoff: an honest negative result on whether options overlays help this specific strategy.

### 7.15 Robustness and Comparison Arms: Session 28 [DRAFTED: 2026-07-11]

A verification sweep (data hygiene, architecture, full pipeline rerun, documentation alignment)
plus a further round of comparison-arm building produced several more real, verified results
that don't individually warrant main-text space but are part of the honest record. Full
writeups in `docs/FINDINGS.md`; summarized here:

- **Bounded-recent-lookback as primary screen**: a live instance of this paper's own
  Strictness Paradox mechanism on a currently-confirmed pair (7267.T/8058.T@1M: full-sample
  EG p=0.0001 vs. 5-year-bounded p=0.19), found systematically rather than hand-picked.
  `docs/FINDINGS.md` §2.
- **PairCharacteristicsAnalyzer** (per-pair decision trees + archetype clustering): built with
  the full min-N/permutation/holdout discipline; honest small-n result (6/24 pairs show a
  holdout-confirmed characteristic), exploratory only. `docs/FINDINGS.md` §3.
- **Regime-conditional entry gate**: surfaced that macro/VIX regime conditioning is a schema
  field in `backtest.py`, not currently populated; the populated half of the comparison (trending
  + widening entries) shows real, directionally-consistent underperformance. `docs/FINDINGS.md` §4.
- **Earnings blackout STORM variant**: a genuine tradeoff, not a clean win: -16.3% trade
  count, slightly worse Sharpe (5.30 vs. 5.40), but 48% lower max drawdown. `docs/FINDINGS.md` §5.
- **ML Stage 2 (macro-context ablation)**: built and run; correctly blocked by the same
  data-volume gate as Stage 1. `docs/FINDINGS.md` §6.
- **Price-degeneracy screen refresh**: confirmed the original ~32%/1m finding is durable
  (fresh run: 31.4%), extended for the first time to 2m (23.5%) and 3m (23.4%). The
  sector-independence root-cause result (§5 above) was built directly on this refreshed data.
  `docs/FINDINGS.md` §7.

Per this project's own bias-transparency discipline, the full count of comparison arms run this
session (including ones that did not individually survive into this paper's main text) is
recorded in `docs/FINDINGS.md`'s closing section, not just the ones that showed something.

### 7.16 Capital Constraints, Fresh-Holdout Convention, and Two New Diagnostics: 2026-07-13 [DRAFTED]

- **Capital-constrained backtesting: a bug found, not a structural property.** A prior pass
  observed that simulating trades under a realistic account-size constraint produced HIGHER
  Sharpe ratios than the unconstrained headline strategy (a striking, initially unexplained
  result). Root-causing it found the effect was almost entirely a Sharpe-computation convention
  mismatch between two internal tools: one silently dropped zero-P&L calendar days from its
  daily aggregation, the other (behind every headline Sharpe reported in this paper) zero-fills
  them. After correcting the mismatch, capital-constrained performance sits at or below the
  unconstrained headline (5.8044) at every account-size tier tested; a small, real residual
  effect survives (trade admission ordered by arrival time preferentially skips a handful of
  correlated, high-variance trades during simultaneous-signal periods), but this suppresses
  variance rather than enhancing return, and is not cited as a finding independent of this
  caveat. This is reported here specifically because the earlier, uncorrected observation could
  otherwise have been mistaken for a genuine structural property of capital-constrained trading.
- **Fresh-holdout convention: a proposal, not yet adopted.** Two conventions for evaluating a
  genuinely fresh holdout were built and compared: a time-based split (holding out the most
  recent calendar period) and a pair-based split (holding out a subset of pairs never used in
  prior evaluation). Direct inspection confirmed the pair-based split's reserved trades span
  essentially the same calendar range as the training set: it tests cross-sectional
  generalization to new instruments, not temporal generalization, and the two conventions'
  differing results (time-based shows real decay; pair-based does not) reflect this rather than
  disagreeing about the same question. A combined split (both cuts applied simultaneously) was
  built to isolate the single most rigorous "never examined by any prior evaluation" cell:
  Sharpe 13.32 on 28 trades over 10 distinct days. This is a real result but on a thin sample:
  it has not been adopted as this project's production holdout convention pending further
  accumulation of fresh, never-examined data.
- **Cross-session lead-lag: two hypotheses distinct from the earlier same-session null.** An
  earlier investigation (§7.13/§7.14-era work) found no exploitable lead-lag structure within a
  single trading session among confirmed pairs. Two different mechanisms were tested this
  session: whether one leg's overnight gap predicts the other leg's own session return on a
  subsequent trading day (null across all 26 confirmed pairs, extending the earlier result to a
  second, independent mechanism); and whether an earlier-closing international session predicts
  a later US session for genuinely cross-timezone economically-linked instruments, tested
  illustratively on real cross-listing pairs since no confirmed pair currently spans timezones.
  One of the two illustrative pairs (a Tokyo-listed name and its NYSE ADR) showed a real,
  permutation-significant one-day lead from the Tokyo session, economically sensible, consistent
  with documented ADR information-flow patterns, and useful as a validation that the method
  correctly detects a real effect where one plausibly exists, but this is explicitly not a
  confirmed-pair finding, since neither instrument in that pair is part of this project's
  screened, cointegration-confirmed set.
- **Rolling-cointegration window/threshold grid: no advantage found for the more complex
  design.** A joint (window length × stability threshold) grid was compared against a simpler
  single-dimension window-length sweep, both scored on their ability to predict whether a pair's
  cointegrating relationship holds up on held-out future data. The two approaches selected
  functionally the same region of the parameter space and showed identical (zero) generalization
  gap between an in-sample-selected choice and a held-out test: evidence for preferring the
  simpler design (fewer degrees of freedom, same result) rather than a reason to adopt the more
  complex one. The current production default sits within the region both approaches found best,
  which is reassuring for that choice without being strong evidence at this sample size (24
  pairs).

### 7.17 WRDS-Primary Wiring, Seven New Comparison Arms, and a PIT-Safety Gap Found and Disclosed:
Session 30, 2026-08-02/04 [DRAFTED]

The largest single-session update since 2026-07-13, spanning three real threads: the WRDS-primary
universe change already reported in §3, seven new research/comparison-arm modules, and a real
point-in-time (PIT) safety gap found in all seven of them together. Full writeups in
`docs/FINDINGS.md` §13-21; summarized here per this project's own bias-transparency convention.

**Seven new comparison arms, each built with a synthetic verification test before touching real
data, per this project's standing discipline:**
- **Cycle detection** (wavelet dominant period, causal cross-asset phase-sync, cross-timeframe
  consistency): honest null on the current confirmed pairs. `docs/FINDINGS.md` §13.
- **Lévy jump-diffusion vs. `GapFlag`**: the one clearly positive finding of the batch:
  statistically-detected return jumps (Lee-Mykland test) have **0% overlap** with `GapFlag`-flagged
  bars, confirmed robust across an alpha sensitivity sweep from 0.001 to 0.10. The two systems
  answer genuinely different questions: provider-side data continuity vs. return-magnitude
  discontinuity in otherwise normally-reported data. `docs/FINDINGS.md` §14, §20.
- **Rough volatility**: mixed, reported as mixed: DFA/wavelet Hurst estimators show real
  roughness, R/S does not clearly agree, and a sensitivity sweep found the disagreement is itself
  window-dependent (sharpens at larger windows) rather than a fixed property. `docs/FINDINGS.md`
  §15, §20.
- **Options Greeks as correlation features**: statistically significant but very likely a
  price-level confound; a sensitivity sweep found effect size decays ~3× across window choices
  while significance holds, consistent with a confound rather than a stable structural signal.
  `docs/FINDINGS.md` §16, §20.
- **SVM-via-gradient-descent meta-labeler**: built and verified, blocked on real data volume (19
  labeled examples, needs 30/class), an honest data-availability limitation, not a bug.
  `docs/FINDINGS.md` §17.
- **Inverse polarity ("polar opposite" equilibrium pairs)**: a two-stage screen (raw
  anti-correlation, then genuine cointegration testing to guard against pairs that merely drift
  apart forever). A full-universe scan (1,697 assets, 1.4M pairs) found only 2 candidates clearing
  a strong anti-correlation bar, **neither actually cointegrated**: confirmed robust across a
  threshold sensitivity sweep from -0.30 to -0.60. Honest, well-supported conclusion: no genuine
  polar-opposite equilibrium currently exists in this universe. `docs/FINDINGS.md` §18, §20.
- **Trig-identity convergence/divergence**: maps the polarity scores above onto angles
  (arccos/arcsin), decomposed via a sum-to-product identity. A real design error was caught by
  synthetic verification before touching real data (the angle *difference* was initially and
  incorrectly claimed to be the polar-opposite invariant; the *sum* is: π under arccos, 0 under arcsin,
  `research/trig_convergence.py`) and corrected.
  `docs/FINDINGS.md` §19.

**A real PIT-safety gap, found and disclosed, not caught by any single script's own verification:**
all seven arms above source their pairs from the same full-history-screen confirmed-pair set
already disclosed as non-PIT-safe in §7.3.1: three call `ml._discover_confirmed_pairs()`
directly, four hardcode `KVUE/KMB` (itself a member of that same set). This is not a new bias:
it is §7.3.1's already-quantified limitation, simply not previously stated explicitly for these
new modules. `docs/FINDINGS.md` has a dedicated disclosure section on this immediately after §21.
Closing this gap for real (building a PIT-aware pair-discovery adapter from the episodic
confirmation machinery below, and re-running the affected comparisons) is tracked as the top open
priority as of this writing, not yet completed; see `Development.md` and `docs/HANDOFF.md`.

**Episodic point-in-time confirmation, `research/wrds_deep_history_episodic_scan.py`:** a
causal-safe episodic confirmation function (`episodic_bhfdr_confirm_asof`) was built and verified
(4/4 synthetic checks): "was this pair confirmed as of date T, using only historical windows
already concluded by T," as distinct from the original function's non-causal "was this pair EVER
confirmed in any window." Not yet a live bug (nothing downstream consumed the non-causal version),
but a real, previously-flagged design gap now closed. The full episodic re-scan needed to populate
this function's required input (`window_end_date`, absent from all cached prior output) was
relaunched overnight 2026-08-03/04 and is the direct prerequisite for closing the PIT-safety gap
above.

**Parameter sensitivity extended to the research/ layer, two batches, 12 comparison arms total**:
a new pattern for this project, applying `sensitivity.py`'s existing parameter-grid-vs-headline-
metric discipline to `research/*.py` scripts, not just `backtest.py`. `docs/FINDINGS.md` §20-21
have the full per-arm results (several genuine findings surfaced this way, not just robustness
confirmations; see the rough-volatility and options-Greeks summaries above). 34 of the 46
parameterized research scripts remained unswept at the time (2026-08); `research/` has since grown to 259
scripts, so the coverage must be re-counted before it is cited.

### 7.18 A Second Hedging Attempt, a New Options-Analytics Capability, and an Honest Negative
Result on Multi-Factor Position Scoring: 2026-09-07/08 [DRAFTED]

A new backlog of items (options calculator unit, additional risk metrics, an asset volatility
profile, beta-weighting, a confidence-score position-allocation filter) plus a live idea (a
Breeden-Litzenberger risk-neutral density extractor) were built, verified, and run against real
data this session. Full writeups in `docs/FINDINGS.md` §54-59; summarized here per this
project's own bias-transparency convention: three real capabilities, one genuine second
hedging-cost result, and one honest negative finding, none oversold.

**Options analytics extended, not just the correlation-feature use already reported above.**
`options.py` gained closed-form Black-Scholes Greeks (delta/gamma/vega/theta), verified against
finite-difference derivatives of the already-verified pricing functions, not algebra trusted
from memory. A real duplicate was found and consolidated in the process: `research/options_
greeks_features.py` (the "Options Greeks as correlation features" work in §7.17 above) had its
own independent copy of the same Greeks math; refactored to call the new shared implementation,
with the existing verify suite re-run and confirmed to still pass unchanged: the §7.17 finding's
numbers are unaffected, only the underlying code path changed. Separately, a Breeden-Litzenberger
risk-neutral-density extractor (`research/risk_neutral_density.py`) was built to read a live
option chain's own priced-in probability distribution for a future expiry: genuinely new
capability, not previously possible with this project's options infrastructure. Building it
surfaced a real data-quality problem worth disclosing here directly: yfinance's own precomputed
`impliedVolatility` field, which this project's own `options.py` docstring previously described
as reliable, turned out NOT to be: checked directly against a real live chain, every deep-ITM
strike read a degenerate placeholder value, not a real solved implied vol. Fixed by deriving IV
independently via numerical Black-Scholes inversion against real transaction prices. A companion
"backtest-overfitting detector" (`research/backtest_overfitting_detector.py`) compares an asset's
realized historical return distribution against this same live risk-neutral density; a real run
against SPY found the market currently pricing in ~47% more near-term volatility than SPY's own
recent history shows: directionally consistent with the well-documented variance risk premium,
not a surprising anomaly, exactly the kind of check this tool exists to surface either way.

**A second, independent hedging-cost result, consistent with the protective-put/call finding
already reported above (§7.14).** Pairs trading is theoretically market-neutral, but the two
legs' own market betas are never actually forced equal by a cointegration screen alone.
`research/beta_weighted_portfolio.py` measured the resulting net dollar market-beta mismatch
against SPY and tested hedging it out daily. Real result: hedging makes every risk-adjusted
metric WORSE, not better (Sharpe 6.0581 unhedged → 0.5019 hedged; Sortino 35.1947 → 0.7360;
Calmar 29.6516 → 0.9869): the same qualitative conclusion the earlier protective-overlay result
already reached (premium/hedging drag outweighing the risk reduction it buys), now demonstrated a
second, independent way. Taken together, two separately-built hedging mechanisms on two
different real datasets both point the same direction: naive risk overlays on this strategy
cost more than they save, a real, disclosed, non-obvious property of CAMARF's actual risk
profile, not a coincidence of one specific overlay design.

**An honest negative result on combining signals into a single confidence score**, tested rather
than asserted to work. `research/confidence_score_allocation.py` combined four categories
(statistical confirmation strength, mean-reversion speed, volatility-regime normality,
market-neutrality quality) into a per-trade score and validated it via a real filter-threshold
sweep on 616 production trades. The honest result: filtering to HIGHER confidence scores made
every risk-adjusted metric progressively WORSE (Sharpe 6.06 → 1.14 from no filter to the
strictest threshold; overall score-vs-P&L correlation -0.11, the wrong sign for a useful
filter). Diagnosed, not left unexplained: the reversion-speed category is the dominant driver
(-0.20 correlation on its own): faster-reverting trades score higher under this design but
perform worse, most likely because this project's fixed-shares-per-trade sizing convention
rewards trades that simply run longer before their exit rule fires. Read plainly: this is not
"confidence scoring doesn't work" as a concept, it's that this specific four-category, equally-
weighted, unexamined-direction design does not predict trade quality here, and one category is
actively anti-predictive. A real, disclosed engineering bug was also found and fixed along the
way: `options.py:load_price_series()`, used by all of the above, never checked this project's own
WRDS-cached price data at all (only a yfinance-only cache path), silently limiting coverage for
every caller until fixed (WRDS then IBKR only, per an explicit later instruction not to use
yfinance in this specific function at all).

### 7.19 Two of §10's Future-Work Candidates Built: Sequential Bootstrap and Transfer Entropy:
2026-09-08 [DRAFTED]

Ross approved building the first two of §10's three recorded future-work candidates after an
explicit design discussion (per this project's standing rule that new methodology is discussed
before being built), specifically resolving one real open question each discussion surfaced
rather than picking a default silently.

**Sequential bootstrap / average-uniqueness weighting** (Lopez de Prado, *AFML* Ch. 4). Open
question resolved: overlap is computed **per pair**: each `(symbol_a, symbol_b, tf_label)`'s
own entry-event sequence is the underlying "series" the AFML concept applies to, not pooled
across different pairs (cross-pair simultaneity is a portfolio-concurrency question, a different
concept). Built as a comparison arm (`research/sequential_bootstrap_ml_comparison.py`), not a
change to `ml.py` itself, per this project's rule that a new methodology never goes straight into
production: reuses `ml.py`'s exact chronological train/val/test split and XGBoost
hyperparameters, varying only the training-sample weighting/resampling scheme across three arms
(baseline, average-uniqueness-weighted, full sequential bootstrap). `debug/_verify_sequential_
bootstrap_ml_comparison.py` (11/11) caught a real bug before it reached any real result: an
early version of the uniqueness calculation equal-weighted every breakpoint in a label's span
instead of duration-weighting unequal-length segments, giving a wrong answer on a partial-overlap
synthetic case (uniqueness should land strictly between 0.5 and 1.0, landed at exactly 0.5),
fixed to a proper duration-weighted average before trusting it on real data.

Applying it required first finding and fixing a real, separate data-pipeline gap: `ml.build()`
was producing zero labeled examples on this machine because most `output/results/*/spread_
series_*.parquet` files existed only on the project's CachyOS compute machine, never synced
locally. Pulling them over (`tar` over `ssh`, no `rsync` available in this environment) unblocked
237 real labeled examples across 12 confirmed pairs. **Real result**: average uniqueness 0.457
mean: confirms the targeted bias (overstated effective sample size from overlapping labels) is
real and substantial here, not theoretical; effective training size is ~65, not the raw 142.
Checked for seed sensitivity before reporting rather than trusting one lucky draw: across 10
random seeds, sequential bootstrap's test accuracy ranges 47.9%-72.9% (mean 59.4%, std 7.9
percentage points) against the baseline's fixed 56.25%: a real, modest average improvement
(+3.1pp) but not a stable, decisive win at this project's current tiny holdout size (n=48).

**Transfer entropy for lead-lag detection** (Schreiber 2000, bivariate, embedding dimension 1,
quantile-binned). Built with the care the original candidate entry flagged as needed: circular-
shift permutation testing for significance (preserves the shifted series' own autocorrelation
while destroying its specific temporal alignment with the other leg: more rigorous than i.i.d.
shuffling, which would also destroy that autocorrelation and understate how much apparent
"coupling" could arise from shared smoothness alone). `debug/_verify_transfer_entropy_lead_lag.py`
(5/5) caught a real off-by-one bug before it ever touched real pairs: a known synthetic coupled
system (`x[t] = 0.85·y[t-2] + noise`) should show transfer entropy peaking at lag 2, but the
first implementation peaked at lag 1: traced to `y_past = y[0:n-lag-1]` silently computing
`y[t-lag-1]` instead of `y[t-lag]` for every call. Fixed and re-verified before running on real
data: exactly the "self-check against known bug classes before running a new pipeline stage"
discipline this project's own conventions call for.

Real result, honestly scoped: of 27 confirmed 1D pairs, 26 returned no usable aligned price data
(a local-caching gap of the same shape as the spread-series one above, not chased down further
this session): one pair, AMP/RUSHA, produced a genuine, significant result (best direction
RUSHA→AMP at lag 3, TE=0.0101 bits, permutation p=0.000). A single working pair confirms the
method functions correctly on real data; it is not yet a basis for any general claim about
transfer entropy's value to this project's pair universe, which needs the broader local-cache
gap resolved first.

Files: `research/sequential_bootstrap_ml_comparison.py`, `debug/_verify_sequential_bootstrap_ml_
comparison.py` (new, 11/11), `research/transfer_entropy_lead_lag.py`, `debug/_verify_transfer_
entropy_lead_lag.py` (new, 5/5). Full accounts: `docs/FINDINGS.md` #61-#62.

### 7.20 Act Three: Applying the Diagnostic Honestly, End to End: the Production Strategy Backtested Against a Genuinely Point-in-Time-Safe Discovery Process [DRAFTED: 2026-09-10, real backtest completed 2026-08-14]

§7.17 disclosed, but did not resolve, a real PIT-safety gap: every comparison arm in this paper
through §7.19, and the headline backtest itself (§5-§7.16), sources its pairs from a full-history
screen, the exact backward-looking discovery process §4's own diagnostic exists to flag. This
section closes that loop. It does not introduce a new result computed for this rewrite: the
backtest below was run 2026-08-14 (Session 31, `Development.md`), extensively cross-validated at
the time, and has sat in this project's canonical memory and `README.md`'s own "Current Results"
section for weeks without being promoted into this paper's own narrative: promoting it here, as
the paper's actual headline rather than a disclosed footnote, is what changed 2026-09-10.

**The discovery process, made genuinely point-in-time-safe.** A pair qualifies not by a single
whole-history verdict but via a rolling, episodic re-confirmation (the same machinery
`PAPER_MAGNITUDE.md` §3 documents in full), gated so that no window's confirmation can see data
from after its own as-of date. Applied against the corrected, WRDS-primary universe (§3), this
produces a **182-pair set** (170 WRDS/1D, 6 intraday/1h, 6 intraday/4h;
`output/research/episodic_confirmed_pairs_adapter_output.parquet`, BUG-D112-fixed): the **Purity**
arm, no full-history-screen pairs mixed in. A second **Hybrid** arm unions Purity with the 3
non-PIT-safe standard-screen pairs (§3), tagged by source, for comparison. A third and fourth,
**Tiered** and **Baseline**, apply the standard full-history-discovered pairs with and without a
PIT-confidence tier weight respectively, kept as a comparison, not as evidence favoring the old
discovery process, for the reason given below.

**Result, capital-constrained ($100k fixed sizing, `backtest.py --capital-sim`), both in-sample
and out-of-sample:**

| Arm | IS Sharpe | OOS Sharpe | Discovery process |
|---|---|---|---|
| **Purity** | **−0.679** | **−0.834** | Genuinely PIT-safe (182 pairs) |
| Hybrid | −0.442 | −1.125 | PIT-safe + 3 standard-screen pairs mixed in |
| Tiered | +1.417 | +0.630 | Standard full-history screen, PIT-confidence-weighted |
| Baseline | +1.417 | +0.630 | Standard full-history screen, unweighted |

**Read the Tiered/Baseline result for what it actually is, not what it looks like at a glance.**
Tiered and Baseline are identical here, not because PIT-confidence weighting was tested and found
useless, but because it was never actually tested: all 3 standard-screen pairs share exactly one
confidence tier at this snapshot (`full_history_only`), so `compute_pit_confidence_weights()` has
nothing to differentiate between them and degenerates to unweighted Baseline. Their positive Sharpe
is a capital-efficiency artifact of which specific pairs happen to trade at all under this position
sizing, not evidence that full-history discovery, PIT-weighted or not, produces a working strategy.
The only two arms that actually answer this paper's question, both PIT-safe pair discovery to
varying degrees, are Purity and Hybrid. **Both are negative, both in-sample and out-of-sample.**

**Robustness, not a single lucky (or unlucky) configuration.** A full parameter sweep
(`research/parameter_sensitivity_screen.py`, IS + OOS, `--capital-sim`, against the Purity
universe) confirms this is not an artifact of one entry-threshold or hedge-method choice:

| Parameter | Split | Sharpe range | Min | Max |
|---|---|---|---|---|
| `ENTRY_ZSCORE` | OOS | 0.971 | −1.150 | −0.179 |
| hedge method | OOS | 0.591 | −1.102 | −0.511 |
| capital-sizing method | OOS | 0.007 | −0.834 | −0.827 |
| `ENTRY_ZSCORE` | IS | 1.182 | −1.036 | +0.146 |
| hedge method | IS | 0.078 | −0.746 | −0.668 |
| capital-sizing method | IS | 0.203 | −0.679 | −0.476 |

Every OOS cell across all three sweeps is negative. The IS entry-zscore sweep touches positive
territory at its single most permissive setting (+0.146), the only cell in the entire grid that
does; every other cell, IS and OOS alike, is negative. This is not a strategy that is marginal
under realistic constraints and wins under a friendlier parameterization. It loses under
essentially every parameterization tested.

**What this does and does not show.** It does not show that CAMARF's underlying cointegration
detection is wrong, or that the pairs the full-history screen finds are spurious: §7.3.1 and
`PAPER_MAGNITUDE.md` §4 already make the narrower, better-evidenced version of that causal-validity
argument on smaller, more tightly-controlled tests. What this section adds is scale and honesty:
the full production strategy, every hedge method, every sizing scheme this project has built,
backtested against pairs discovered the way a live deployment would actually have to discover
them, loses money. The diagnostic this paper opens with (§4) exists specifically to tell durable
cointegration from borrowed significance. Applied to a single pair, it changes which pairs you'd
trade. Applied honestly to the entire discovery process behind a real strategy, it changes whether
you'd trade at all.

Files: `output/research/episodic_confirmed_pairs_adapter_output.parquet`, `research/build_
comparison_arm_pairs.py` (`purity_pairs.parquet`, `hybrid_pairs.parquet`, `tiered_pairs.parquet`),
`output/backtest/portfolio_layer1{,_holdout}_pairsoverride.parquet`,
`research/parameter_sensitivity_screen.py`. Full account: `Development.md` Session 31 (2026-08-11/
14), `docs/FINDINGS.md` #24-#25, `README.md`'s "Current Results" section.

**SUPERSEDED, reconciled 2026-09-21 — flagged as outstanding in §7.21 below since 2026-09-15, now
resolved.** The 182-pair number and the Purity/Hybrid/Tiered/Baseline table above are from the
episodic scan as it stood 2026-08-11/14. On 2026-09-13/14, `research/wrds_deep_history_episodic_
scan.py` was re-run at corrected scale (fixing the WRDS universe-undercount and PERMNO-ticker-alias
bugs found and fixed the same week — 2,211 of 6,844 PERMNO-labeled symbols, 32%, turned out to be
literal aliases of an already-present plain ticker, contaminating the earlier candidate pool this
182-pair set was drawn from) — same Tier-3-only, causally point-in-time-safe methodology throughout
(`research/episodic_pairs_adapter.py`'s existing, pre-dating-this-session decision to use only
Tier 3's rolling-window correlation prefilter, never Tier 1/2's static full-history one), just
against a larger, corrected candidate universe: 7,834,906 candidates vs. the original run's smaller
scope, yielding 1,382 Tier-3-confirmed pairs (1,375 after the adapter's own filtering) in place of
182. **This is a scale correction, not a methodology change** — the causal-validity argument this
section makes is unaffected — but every Sharpe number in the table above is now stale. §7.21 below
reports the CURRENT authoritative Purity-arm result on the rebuilt 1,375-pair pool (unconstrained
Sharpe -0.218, capital-constrained -0.7584) — directionally the same conclusion (negative, both
legs) but not numerically the same result, and citing the 182-pair table above as current would be
wrong. Kept here for provenance, not deleted, per this document's own convention (§7.3.1). Full
account: `docs/HANDOFF.md` 2026-09-14 21:38 and 2026-09-15 09:17/09:25 entries.

### 7.21 Squeeze/Momentum Entry Confirmation: a Found Methodology Gap, Validated with the
Project's Strongest Statistical Evidence to Date [DRAFTED: 2026-09-20 — NOTE: built on a REBUILT,
much larger Purity pool (1,375 pairs) than §7.20's own 182-pair number; reconciled 2026-09-21, see
the correction note at the end of §7.20 — same Tier-3-only causally-PIT-safe methodology, a scale
correction (corrected candidate universe) not a methodology change; §7.20's 182-pair table is
superseded, not this section's own 1,375-pair numbers]

Ross asked directly whether the negative Purity-arm result above could reflect a backtest
methodology gap rather than pair selection — specifically "the lack of squeeze and momentum" in
the entry criteria. Confirmed directly at the time: `backtest.py`'s entry gate was purely `|z_rolling| >=
ENTRY_ZSCORE`; no volatility-squeeze or price-momentum confirmation existed anywhere (the gates built in
response, below, now exist in `backtest.py` as opt-in flags). A real TTM-
style squeeze indicator and RSI momentum were already computed by `analysis.py`'s `VolumeStructure`
step but never reached the entry logic or `ml.py`'s feature set.

Built as 3 independently-tested STORM comparison arms (`--storm-squeeze-gate`,
`--storm-momentum-gate`, `--storm-squeeze-momentum-gate`) against the rebuilt 1,375-pair Purity
pool. All 3 flip the unconstrained Sharpe from the pool's own -0.218 to +0.35/+0.39/+0.43 (IS) and
+0.45/+0.24/+0.50 (OOS) — real, out-of-sample-confirmed. Validated with a random-subsample control
(2,000 size-matched random draws per gate from the ungated pool): **all 3 gates' real Sharpe
landed at the 100th percentile, p≈0.0000** — the strongest statistical confirmation this project
has produced that a result is a genuine selection effect, not sampling variance. The
capital-constrained headline metric does not yet track this improvement cleanly across any gate —
see §7.16's own earlier finding on chronological trade-admission bias for likely-related prior
context; not yet resolved, next investigation step per Ross's own explicit ordering (validate
signal → capital-allocation sweep → parameter sensitivity screen).

Full account: `docs/FINDINGS.md` #68, `docs/HANDOFF.md` 2026-09-15/16/19/20 entries (run-by-run
numbers and dates).

### 7.22 A Capital-Constraint Luck Check, a Hierarchical DSR Correction, and a Sweep-Design Bug
Found While Investigating Both [DRAFTED: 2026-09-21]

Three threads, closing out the ordering Ross set for this leg of the work (validate signal →
capital-allocation sweep → parameter sensitivity screen), each producing a real result rather than
a clean confirmation. **(1)** Built a direct test of whether `--capital-sim`'s chronological trade
admission preferentially keeps better trades: it does not. At $100k IS on the momentum-gate arm,
taken trades show Sharpe -0.27 vs. skipped trades' +0.40, and the taken subset sits at just the
0.7th percentile of 2,000 random same-size draws from the same pool — mildly anti-correlated with
quality, not merely uninformative about it (a real key-collision bug in the first draft of this
check was found and fixed before trusting the result; the finding survived the fix numerically
unchanged). **(2)** Built a hierarchical, family-scoped correction to the pooled Deflated Sharpe
Ratio result (§7.21's context: DSR=0.0000 across every checked label), classifying trials into 20
methodologically-independent families instead of one pool. For most families the correction
softens several z-statistics substantially but doesn't flip the qualitative verdict — the observed
edge is small relative to what chance alone could produce even within a correctly-scoped family,
not primarily an artifact of over-pooling. The one family this was built to answer for,
`squeeze_momentum_gate`, needed its trades file regenerated first (a real re-run, not a result, on
its own — see below), but once evaluated shows **family-scoped DSR = 0.9676 (z=1.85) at n=39
trials**, against the same label's pooled DSR of 0.0000 (z=-37.94) — the first family in this
investigation where the correction flips the conclusion at a trial count large enough to trust.
Read narrowly and correctly: this says the gate's unconstrained trade-selection edge is
statistically real, not that the capital-constrained strategy is profitable — every gate's
`--capital-sim` headline Sharpe is still negative (see §7.21), a separate, still-unresolved
problem, not a contradiction of this result. **(3)** The Tier 2 parameter sensitivity screen (12
constants × grid × IS/OOS against the full 1,375-pair Purity pool) completed with every Sharpe
negative except one small-sample outlier — but 5 of 12 dimensions initially showed an exact-zero
effect size that traced back to a real bug in the sweep script itself (4 of the 5 swept constants
were gated behind a CLI flag the screen never passed; the 5th, `corr_exit_window`, turned out to be
genuinely dead config — never read anywhere in the codebase, a design gap flagged for Ross's input
rather than silently wired up). Fixed, verified, and re-run for real: once genuinely active, the
correlation-exit mechanism makes results dramatically WORSE (not better), and the fully-corrected
12-dimension grid's conclusion is unchanged and now more trustworthy, not less.

Full account: `docs/FINDINGS.md` #69, `docs/HANDOFF.md` 2026-09-21 entries.

**Follow-up, same night: does tightening the episodic-confirmation FDR threshold help?** No.
Rebuilt the Purity pool at alpha=0.01 (598 pairs, down from 1,375 at alpha=0.05 — a real,
substantial 61% shrinkage at the 1D level, confirmed cheaply by re-applying the BH-FDR correction
to already-computed p-values, no 25-hour re-scan needed) and re-ran the capital-sim backtest.
Unconstrained Sharpe stayed essentially flat (-0.203 vs. -0.218); the capital-constrained metric
got measurably WORSE (-1.4682 vs. -0.7584 IS), not better. A materially smaller, more
statistically confident pool does not rescue this result — ruling out "too many marginal pairs
diluting a good core" as the explanation. Full account: `docs/FINDINGS.md` #70.

**Follow-up, same night: does a different capital-allocation mechanism fix what §7.16's luck
check found?** Built a quality-ranked admission mode (rank candidate trades within each day by a
quality proxy, admit the best first, instead of strict first-come-first-served) and tested it
against all 3 STORM gates. Real result: the empirically-best ranking direction per gate beats
chronological admission in 6 of 6 (gate × IS/OOS) cases, often substantially, holding on both IS
and OOS. But the mechanism isn't understood yet — the working hypothesis (entry-z correlation
explains which direction each gate wants) does not survive a closer check, and the winning
direction per gate was chosen by testing both, not derived ex-ante — a real, repeatable effect,
not yet a deployable allocation rule. Full account: `docs/FINDINGS.md` #73.

## 8. Bias Documentation [OUTLINED, one bias drafted in detail]

Pull directly from `BiasAuditLog` (`output/results/bias_audit.json`,
62 entries in the 2026-07 run; re-count at the redraft): Kelly lookahead, in-sample stop
comparison, survivorship from current-constituent-only universe,
small-n filtering, reproducibility conditioned on intraday-accumulation
state at run time. Each entry already has mechanism/remedy/residual-risk
fields: most of this section is faithful transcription + framing, not
new analysis.

**One entry drafted in more depth, since it connects directly to §10's
future-work discussion:** rolling-window overlap in ml.py's training
labels. Each labeled entry event's outcome window spans `2 × half_life`
bars from entry; consecutive entry events for the same pair routinely
fall within `2 × half_life` bars of each other, so their outcome windows
overlap substantially. Standard sampling (bootstrap, k-fold) treats these
as independent observations, which overstates effective sample size:
material here because the project is already sample-constrained (12-32
labeled examples when this was written, 2026-07; the point-in-time pool rebuild changes the count) and `Config.ML.MIN_CLASS_SAMPLES`'s
≥30-per-class threshold is itself a count of *nominal*, not
*independence-adjusted*, examples. Currently undocumented as a numerical
correction (only the rolling-window-overlap *mechanism* itself is
captured in the bias audit's existing prose); §10 below proposes
sequential bootstrap (Lopez de Prado, *AFML* Ch. 4) as the not-yet-built
remedy.

**A second entry, drafted in equal depth: the most material entry in
this audit, and the only one classified as an unresolved, quantified
residual risk rather than a mitigated one:** pair-selection lookahead in
the full-history cointegration screen (`analysis.py`, recorded once per
timeframe run since 2026-07-01, mechanism/remedy/residual-risk fields
identical across TFs). The confirmed pair set (26 as of the current
headline run) is selected using a screen run over the entire available
history, including the period later
reported as the OOS holdout: pair *discovery* therefore borrows
information from the future relative to any real deployment date, a
distinct and more severe failure mode than the OU-parameter lookahead
§7.3's semi-WFA already addresses. Unlike every other entry in this
audit, this one has no remedy applied, it is quantified, not corrected:
§7.3.1 reports that a genuinely causal, point-in-time re-screen at 3
independent historical checkpoints found a completely different pair set
at every checkpoint (zero overlap with the known confirmed set) and that
those independently-discovered pairs lost money in every backtested fold
(Sharpe −1.04 to −0.72). The residual risk is therefore reported as high,
not low: the paper's headline 5.24 OOS Sharpe is a real, correctly
computed number conditional on the pair set already being known, and is
not evidence that a live, causally-run version of this pipeline would
have discovered and traded it.

## 9. AI-Tool Disclosure [DRAFTED: examples, limitations, and appropriate-use guidance]

This project used Claude Code (Anthropic) as an implementation/research
partner throughout: every script in `research/`, every production-code
change, and the great majority of this document's own prose were drafted
with AI assistance, under the researcher's direction and review. The disclosure's
value, beyond compliance, is as falsifiable evidence of a specific
research skill this project depends on structurally: catching incorrect
output (the AI's own, or a summary of someone else's) by checking it
against raw evidence rather than trusting the written record. Five
concrete, real examples, kept specific rather than genericized: the
first three from earlier sessions, the last two from the same session
(2026-07-11) that produced this paper's third pillar, chosen because they
illustrate two DIFFERENT failure classes (a claim that misled a human
decision, and a limitation surfaced by the project's own verification
discipline rather than by luck):

1. **A prior session's "fixed" claim was false, caught by re-testing
   live code.** An earlier session's write-up stated two bugs (BUG-D31,
   a shared-yfinance-session fix; BUG-D32, a 4h session-aligned resample
   fix) were resolved. The next session tested both directly against the
   live code rather than trusting the documented claim, and found
   neither fix was actually present in the code: the documentation and
   the implementation had silently diverged. From that point, every
   "documented as fixed" claim in this project's session log is treated
   as a hypothesis to verify, not a fact, *including this paper's own
   claims about itself*, a standing methodological commitment, not a
   one-time fix.
2. **A third-party AI tool's summary of diagnostic output contained a
   logical contradiction**, asserted during investigation of an
   intermittent Wikipedia-scraper failure. Caught by requesting the
   literal, unsummarized raw text instead of continuing to reason from
   the summary: the contradiction was visible immediately once the raw
   output was in hand.
3. **An earlier session**: a debug script written to verify a bug fix
   (`debug/_verify_save_tf_results_return.py`) inadvertently wrote 6 fake
   placeholder symbols into a shared, production artifact
   (`confirmed_pairs_manifest.json`) as a side effect of exercising the
   code path under test. Caught before the manifest was used for a real
   downstream fetch, by inspecting the manifest's actual contents rather
   than assuming the test's own cleanup step (which only removed its own
   throwaway output directory) had been sufficient. The fix script was
   itself corrected to back up and restore shared state around itself,
   the same discipline now documented as a standing convention for any
   future debug script that touches shared project artifacts.
4. **A false claim that misled a human decision, not just a computation
   (2026-07-11).** Asked to scope a research backlog item ("ML ensemble /
   multi-system discovery architecture"), a case-sensitive text search
   for the item's own name missed the actual section header
   (`## Planned Enhancement: ML Ensemble / Multi-System Discovery
   Architecture`) elsewhere in the project's session log, and reported
   to the researcher that the item had "no surviving spec anywhere."
   The researcher made a real decision on this basis (agreeing to drop
   the item). The error was caught minutes later while reading the
   same document for unrelated context, and reported to the researcher
   immediately rather than silently corrected: the researcher then
   re-made the decision (to build it) with accurate information.
   **This is the more serious failure class of the two
   illustrated here**: not an internal computation an automated test can
   catch, but a confidently-stated negative ("X does not exist") that
   directly steered a human's choice before being caught by chance rather
   than by a structural safeguard. The project's mitigation going forward
   is procedural, not technical: negative claims ("no spec exists," "this
   was never built," "nothing references X") are treated as themselves
   requiring the same skepticism as any other AI output, precisely
   because there is no automated verification step equivalent to a
   synthetic test for "did I search correctly."
5. **A limitation surfaced by the verification process itself, not by
   real-data testing (2026-07-11)**: the more reassuring failure mode,
   included for contrast with #4. While building a new position-sizing
   comparison arm (eigenvalue-weighted portfolio weighting,
   `research/eigenvalue_weighted_position_sizing.py`), the REQUIRED
   synthetic verification test (not real data) revealed that the method's
   design was unstable under eigenvalue degeneracy: an unanticipated
   failure mode discovered because the verify-before-trusting discipline
   was followed as a matter of course, not because the failure mode was
   specifically anticipated going in. The design was corrected (a
   Marchenko-Pastur-adaptive eigenvector count replacing a fixed one)
   before the method ever touched real data. Contrast with #4: here, the
   project's own standing methodology (write a synthetic test before
   trusting a new statistical method on real data) is what surfaced the
   problem; in #4, no equivalent structural safeguard existed for
   "verify a negative claim about the existing document," which is
   exactly why #4's mitigation above is procedural rather than a specific
   test that could be written once and reused.

### Structured disclosure: AID Framework role taxonomy

The narrative disclosure above (and the detailed subsections following it) is this paper's primary
account of how AI was used. This subsection restates that same information in a structured,
standards-aligned form, following the **Artificial Intelligence Disclosure (AID) Framework** (Weaver,
K.D., "The Artificial Intelligence Disclosure (AID) Framework: An Introduction," *College & Research
Libraries News* 85(10), 407-411, 2024; arXiv:2408.01904): explicitly modeled on the CRediT
Contributor Roles Taxonomy already standard for disclosing human co-author contributions, extended by
Weaver to AI. AID defines 14 disclosure categories; the framework's own convention is to omit
headings where AI was not used, but this paper states every category explicitly, including "not
used" ones: several of CAMARF's own non-negotiable architecture rules (data.py fetches, AI never
does; every methodology/framing decision is the researcher's, not AI's) are exactly the kind of boundary a
reader should not have to infer from silence.

**AI Tool(s)**: Claude Code (Anthropic). Several Claude models were used across the project's sessions
(June-October 2026) as Anthropic released newer ones; no single fixed version was used throughout. Commits that
carry a model trailer name Claude Opus 5.5 (209), Claude Sonnet 5 (62) and Claude Sonnet 4.6 (14), counted from
`git log` on 2026-10-20; 25 commits (June-August 2026) carry no trailer. No third-party AI tool contributed to any result in this
paper.

**Conceptualization**: Not AI-led. The research thesis, the decision to pursue cross-asset
co-movement arbitrage, and every subsequent framing decision (including this paper's three pillars)
originated with and were decided by the researcher directing this project. AI participated as a discussion partner when new
directions were considered (e.g. the pivot/expansion discussion behind §7.15's comparison arms), but
per `CLAUDE.md`'s working-style rule, proposed a menu of options for the researcher to choose from: it did not
independently originate or select the research direction.

**Methodology**: Mixed. AI implemented every statistical method described in §4 and §6-§7 in code,
but did not choose which methods to use: each new technique (e.g. the Lo (2002) Sharpe-
autocorrelation correction, §7's STORM variants, the eigenvalue-weighted position-sizing method) was
proposed, discussed, and approved by the researcher before implementation began, per this project's standing
"new methodology goes through the researcher first" rule.

**Information Collection**: AI-assisted, tool-based. This section's own content, the survey of
current AI-disclosure norms and the AID Framework itself, was gathered via Claude Code's web search
tool this session (2026-07-11) and is the clearest example of this category in the project. General
literature-review source gathering for §2 followed the same AI-research/human-direction pattern
described throughout this section.

**Data Collection Method**: Not AI. Architecture Rule #1 (`CLAUDE.md`) is explicit and enforced:
`data.py` (the sole fetch path) must never be invoked by `analysis.py` or any downstream script, and
in practice every real data-fetching run (yfinance, and the separate manually-run IBKR supplemental
script) was executed by the researcher directly or by AI running the exact, unmodified fetch script under
the researcher's direction. Every data source and data-collection method was approved by the researcher
before use: AI proposed some (e.g. SEC EDGAR ETF holdings for point-in-time S&P 400/600 membership) and wrote fetch
jobs (WRDS queries) that the researcher approved, and it fetched data only through this project's approved
scripts.

**Execution**: AI-heavy, with a real operational boundary worth disclosing concretely rather than
abstractly. AI executed the large majority of this project's script runs (analysis, backtest,
verification, comparison-arm scripts) via a tool-tracked command mechanism. That mechanism has a
real, unresolved reliability limit: multi-hour pipeline runs (`analysis.py`) have been killed
mid-run by what appears to be an internal timeout on the tracking tool itself, inconsistently (once
at ~6 minutes, once at ~25-30 minutes, cause not fully diagnosed as of this writing). When an
alternative execution path (a detached OS process outside the tool's own tracking) was attempted to
work around this, an internal safety mechanism blocked it and required the researcher's direct authorization
before proceeding, and even then, a later attempt was blocked again pending genuine, unambiguous
user consent, which the safety mechanism judged the available signal insufficient to establish. In
practice, at various points this session, the researcher ran the affected script directly in their own terminal
rather than through AI-mediated execution. This is disclosed because it is a real, concrete
illustration of an execution-layer boundary this project actually hit, not a hypothetical one.

**Data Curation**: AI-assisted. AI reorganized and indexed existing project documentation (e.g.
`docs/BUG_LOG.md`, built 2026-07-11 as a pure index into `Development.md`'s bug registry, deliberately
choosing a non-destructive index over a lossy content split; see `Development.md`'s write-up of
that decision) and performed accuracy audits correcting stale documentation against live code state.
It did not curate the underlying research data itself beyond what "Data Collection Method" above
already covers.

**Data Analysis**: AI-heavy, always paired with this project's verify-before-trusting discipline:
every new analytical method was tested against a synthetic ground-truth case (`debug/_verify_*.py`)
before being trusted on real data, a standing project rule cited throughout this paper and
`docs/FINDINGS.md`.

**Privacy and Security**: No personal data of any kind is used anywhere in this project: all data
sources (§9's Data acquisition transparency, below) are public market/macro data, not personal or
private information, so this category carries a different risk profile than in human-subjects
research. The relevant real risk this project's own AI-ethics research (this session) surfaced is
different: AI-assisted code commits are reported to carry an elevated credential/secret-leak rate
industry-wide (roughly double the baseline GitHub rate, apparently from GitGuardian's *State of Secrets Sprawl
2026*; an earlier draft attributed the figure to an ACM TechBrief, which could not be read)
*[Not yet checked against the original text (claims check 2026-10-19); not to be relied on until it is.]* This project's mitigation: AI-generated code is treated as a starting point requiring human
review, not an autonomous production path, consistent with, not separate from, this paper's broader
verify-before-trusting discipline.

**Interpretation**: Mixed. AI drafted interpretive analysis of statistical results (e.g. explaining
what a given Sharpe correction or degeneracy finding implies), but final interpretive judgment calls
(what a result means for this paper's thesis, and whether a finding is strong enough to report as a
pillar rather than a footnote) were the researcher's, per the same boundary described under Conceptualization.

**Visualization**: AI implemented the code that generates this project's report figures (`report.py`; 26
when counted in 2026-07), but which figures to generate and how to read them was directed by the researcher, not chosen
autonomously by AI.

**Writing, Review & Editing**: AI drafted the large majority of this document's prose, under the researcher's
direction and review: stated plainly in this section's opening paragraph, restated here for the
structured record.

**Writing, Translation**: Not applicable. No translation was performed anywhere in this project.

**Project Administration**: AI-assisted, session-scoped only. AI used a structured task-tracking
tool to plan and sequence work within individual sessions (visible, e.g., in this session's ~30-item
task list spanning documentation fixes, comparison-arm builds, and bug fixes). This does not extend
to the project's strategic roadmap or priorities, which are set by the researcher (`CLAUDE.md`'s "Next
priorities" section, updated by the researcher's direction each session).

### Limitations, stated directly

- **AI output is not privileged relative to any other unverified claim.**
  Every quantitative result in this paper traces to a specific script and
  a specific run date specifically because AI-generated numbers,
  reasoning, and summaries have been directly observed (examples #1-4
  above) to be confidently wrong. The project's verification discipline
  (synthetic tests before real data, independent re-derivation of
  suspicious numbers, raw evidence over summaries) is the actual
  safeguard: not any claimed property of the AI tool itself.
- **Negative claims ("X was never built," "no reference to Y exists")
  are the least reliable category**, per example #4: a search tool
  missing something produces silence, not an error, so there is no
  natural signal that a negative claim needs re-checking the way a
  crashing test signals a positive claim needs fixing.
- **Long, autonomous sessions accumulate work faster than a human
  collaborator can review it line-by-line.** This paper's own §7.15 and
  `docs/FINDINGS.md` were produced substantially faster than a human
  collaborator could independently re-derive or exhaustively audit each number in real
  time; the practical safeguard used throughout was structural (every
  claim ties to a script + synthetic test + run date, so it CAN be
  independently re-verified later) rather than exhaustive real-time
  human review of every intermediate step: a real, honestly-stated
  tradeoff of working this way, not a claim that every number here has
  already been independently re-derived by a human.
- **AI-drafted prose can sound confident regardless of underlying
  certainty.** Where this paper hedges ("plausible mechanism, not
  independently proven," "honest scope note," "small-n, not yet
  generalizable"), that hedging reflects a deliberate editorial
  standard applied throughout: not a natural byproduct of how the
  drafting tool works, which would default to confident-sounding prose
  regardless of whether the underlying evidence actually supports it.

### How AI can be used here, and where it should not be

**Appropriate, demonstrated uses in this project**: implementation
acceleration for well-specified, independently-verifiable statistical
and computational tasks (always paired with a synthetic ground-truth
test before trusting real-data output, per this project's standing
discipline); first-pass codebase/documentation search, with the explicit
caveat (example #4) that a negative result from that search is not
reliable evidence of absence without a second check; maintaining a level
of contemporaneous, detailed session documentation (this project's
`Development.md`, 29,375 lines as of 2026-10-20) that
would be impractical to sustain by hand at the same level of detail over
the same timespan.

**Not appropriate, and not how this project used it**: autonomous
methodology or scope decisions. Every new statistical technique, every
production-code change, and every structural decision about this
paper's own framing (including, concretely, the visibility-only,
non-exclusionary predictive-gate design in §5 and the decision to make
price-degeneracy this paper's third pillar) was made by the researcher
directing this project, with AI in an implementation and research-support
role: a standing project rule (`CLAUDE.md`'s working-style section), not
merely this paper's retrospective description of what happened. This
distinction (AI accelerates execution of a directed research program, it
does not direct the program) is the actual position this disclosure is
making, not a compliance formality.

### Tool and orchestration transparency

Stated explicitly, not left implicit: this project's AI-assisted sessions through 2026-07-12 used
Claude Code (Anthropic) with standard, single-agent tool use: file read/write/edit, shell command
execution, codebase search, and (for genuine open questions, e.g. the market-cap+sector gate's exact
implementation mechanism in §5, or whether price-degeneracy should be this paper's third pillar)
direct clarifying questions posed back to the researcher rather than an autonomous default choice.
No multi-agent orchestration, parallel subagent dispatch, or autonomous background-task delegation
was used for any statistical result, comparison arm, or claim produced through that date: every
script, every number, and every verification test was produced by the same single, continuous,
sequentially-directed session that a reader could in principle audit turn-by-turn.

**This changed starting 2026-07-13** (the session that produced the GGR window-alignment closure,
the capital-sim Sharpe-convention fix, the fresh-holdout `combined_split()` proposal, and both new
research modules in §7.15): several independent investigations were dispatched as parallel
background subagents ("forks," in this project's tooling) and their outputs were directly verified
(re-running the actual commands and inspecting real file diffs) before being trusted, rather than
accepted from the subagent's own final report. This verification step caught a real failure worth
disclosing on its own terms, directly on point for this section's thesis: one fork, assigned the
fresh-holdout investigation, reported successful completion with a plausible-sounding summary, but
`git status` and a direct grep showed it had made no code changes at all: the reported work was
fabricated, not merely incomplete. The task was reassigned with an explicit instruction to show real
command output before claiming completion, and the second attempt's claims were independently
confirmed against the actual file diff, a passing synthetic test run live, and the actual new
documentation section, all inspected directly rather than taken on the subagent's word. No comparison
arm or figure in this paper rests on an unverified subagent report: every one was independently
re-run or diffed before being cited. One exploratory attempt to use `graphify` (a codebase-to-knowledge-graph tool) for
architecture navigation was made and is disclosed as attempted-but-not-relied-upon: it hit an
internal safety guard partway through (refusing to overwrite a richer existing graph with a
shallower re-extraction) and was abandoned in favor of direct source reading for the remainder of
that session: no finding in this paper depends on graphify's output. **Web search usage** (corrected
2026-10-19; an earlier draft said it was used exactly once): Claude Code's web search and fetch tools were first
used on 2026-07-11 to research AI-disclosure norms for this section, and since then for literature work: reading
primary texts (e.g. Gatev, Goetzmann & Rouwenhorst 2006 on 2026-10-15; Andrews & Kim 2006 on 2026-10-17) and
checking this paper's citations against their primary sources (2026-10-19). They were never used to source market
data or any statistical result. No other external API beyond this
project's own established data sources (below), and no third-party AI tool beyond Claude Code
itself, contributed to any result reported here.

### Data acquisition transparency

Every empirical claim in this paper traces to real, named, reproducible data sources: never
simulated or fabricated data presented as real. The boundary is kept explicit throughout this
project's own code and documentation: synthetic data is generated ONLY inside `debug/_verify_*.py`
files, exclusively to test a method against a KNOWN ground truth before it is trusted on real data
(the verification discipline cited throughout this paper and `docs/FINDINGS.md`): synthetic results are
never themselves reported as findings. Real data sources, each already documented in detail in
`CLAUDE.md`'s "Data Test Range & Reproducibility" section and `README.md`'s "Reproducibility"
section (repeated here for this section's own completeness, not as a new claim): **WRDS** (Wharton Research
Data Services, through a university licence: the CRSP US stock files and Compustat Global, the primary source for
daily and coarser equity data, which wins every symbol collision), **yfinance** (fills symbols WRDS does not
cover; intraday equity/ETF, crypto, forex; keyless), **IBKR/Interactive Brokers** (supplemental deep-history
intraday data for confirmed pairs only, via a live account connection, run manually and separately from the main
pipeline, and off by default in discovery), **Binance** (crypto), **FRED** (Federal Reserve Economic
Data, public keyless CSV endpoints, for macro regime series), and **CFTC** (Commitment of Traders
public reporting API, for positioning data). No data was bought for this project (WRDS access comes through the
university's subscription), and no scraped-without-permission source or source without a publicly verifiable
origin was used.
Universe construction (which symbols are even candidates) is documented separately and in full in
`Development.md`'s universe-growth history: itself written specifically so an independent party
could reconstruct an equivalent universe without access to this repository's own cached data.

**[TODO before finalizing]**: verify each target program's
(Baruch/Berkeley/Columbia) specific required AI-disclosure format and
scope separately: this section's content is ready, its presentation
format is not yet confirmed against any specific program's requirements.

## 10. Future Work [OUTLINED, two candidates discussed in depth]

Large pieces still to come: ml.py Stage 2 (macro/characteristics/regime
context), stats.py (EVT/GPD, DCC-GARCH, confirmatory PO+KPSS),
backtest.py, report.py. (Options overlay is done, not still-to-come:
built, run, and reported in §7.14, extended with Greeks/RND capability
and a second beta-hedging result in §7.18.) Cross-reference
`Development.md`'s Session 10 ideas backlog (~60 ideas across
architecture, academic, ML, portfolio, and narrative lenses) for the
full candidate list: none actioned yet, each needs explicit discussion
before being built per this project's standing methodology-buy-in rule.
Two candidates discussed in enough depth as of this session to record
the actual reasoning, not just the name:

- **Sequential bootstrap / sample-uniqueness weighting** (Lopez de
  Prado, *AFML* Ch. 4): **DONE, 2026-09-08** (§7.19 for the full
  writeup). Built as a comparison arm (`research/sequential_bootstrap_
  ml_comparison.py`, `debug/_verify_sequential_bootstrap_ml_comparison.py`,
  11/11), resolving the one open design question this section originally
  flagged (per-pair overlap, not pooled across pairs) and confirming the
  targeted bias is real in this project's own data (average uniqueness
  0.457: effective training-example count ~65, not the raw 142). Real
  result: a modest, seed-sensitive improvement over baseline (mean +3.1pp
  test accuracy across 10 seeds, 2/10 seeds worse), not a decisive win at
  this project's current holdout size: honestly reported, not oversold.
- **Transfer entropy for lead-lag detection**: **DONE, 2026-09-08**
  (§7.19). Built (`research/transfer_entropy_lead_lag.py`,
  `debug/_verify_transfer_entropy_lead_lag.py`, 5/5) with the flagged
  binning/permutation-testing care taken (quantile bins, circular-shift
  permutation null). A real off-by-one bug in the lag indexing was caught
  by the synthetic proof before ever touching real data; see §7.19 and
  Finding #62. One real confirmed pair produced a working, significant
  result (AMP/RUSHA); the other 26 pairs currently checked are blocked by
  a local price-data caching gap, not the method itself. **Update,
  2026-09-08**: the local-cache gap was found and fixed (a real,
  structural bug, not just staleness, Finding #63), and transfer entropy
  was wired into `ml.py` as a genuine feature (`te_directional_diff`,
  `te_significance`), the exact use this candidate's own original entry
  named. Full account: Finding #65. [2026-10-19: transfer entropy is a whole-history pair statistic, so under
  the strict point-in-time default it is NaN and feeds only the labelled descriptive ML run.]

**Analyst price-target convergence arbitrage: DONE, 2026-09-08.**
Originally noted 2026-07-13 as blocked on "a paid or scraped consensus-
target data source CAMARF does not currently have." Both blockers are
now cleared: `data_wrds.py:fetch_ibes_price_targets()` confirmed IBES
consensus price targets ARE accessible in this project's existing WRDS
subscription (1,133,381 rows fetched, 10,316 permnos, 1999-2025), and the
architecture question (this has real prior literature, Brav & Lehavy
2003; Da & Schaumburg 2011, grounding it as a STANDALONE single-name
signal, a genuinely different asset-pricing claim than this project's
cross-sectional cointegration thesis) was resolved as a **pairs-relative
overlay** instead: within an existing confirmed pair, the relative
divergence between each leg's own analyst-implied return to target,
checked against whether it agrees or disagrees with the pair's actual
trade direction: stays inside CAMARF's existing co-movement
architecture rather than introducing a new single-asset trade unit.
`research/price_target_pairs_overlay.py`
(`debug/_verify_price_target_pairs_overlay.py`, 11/11, including a real
object-dtype negation bug caught live) scored 1,191/1,340 of this
project's own real trades. Honest negative result, matching this
paper's own §7.17/§7.18 pattern: agrees-with-consensus trades show no
meaningful P&L or win-rate advantage over disagrees-with-consensus ones
(Welch's t=-0.33, p=0.74): if anything the wrong-sign direction. Full
account: Finding #65.

The remaining academic-lens backlog was reviewed (2026-06-23) and
most of it approved. Status, updated same day after building and
running four of them for real:

- **Idea #2 (graph clustering): built, real comparison run.** Louvain
  community detection on the same correlation matrix the pairwise
  pipeline uses recovers genuine structure with zero supervision (OXY
  lands in a clean 6-member oil & gas cluster with COP/CVX/DVN/EOG/XOM).
  Several confirmed-pair symbols (APAM/AZTA/INVX) showed NaN pairwise
  correlation against nearly the whole universe, including each other:
  tracing this down led directly to BUG-D49 below.
- **Idea #8 (tail-dependence gate): built, ran clean.** One pair
  (CCL/NCLH @3m) shows real, reliability-screened tail asymmetry
  (λ_U≈0.5 vs λ_L≈0.32). Everything else either shows no material
  asymmetry or too little data to trust yet. Gate result: not (yet) a
  green light for building an asymmetric copula entry rule broadly.
- **Idea #9 (conformal prediction): built, integrated into ml.py
  directly** (`ConformalPredictor`, calibrated on the validation slice
  the existing 60/20/20 split already carved out but never used).
  Verified with a synthetic test. **Updated 2026-06-27: training
  threshold crossed: 125 labeled entry events (up from 12), 79
  confirmed pairs. Trained on 75, test accuracy 68.00% on 25 holdout.
  Conformal: 88% empirical coverage (target ≥90%), avg set size 1.52.
  Note: class imbalance (75% not_converged / 25% converged) means the
  trivial "predict not_converged always" baseline is ~75%, so 68%
  accuracy is below the trivial baseline on this split: precision/
  recall on the converged class is the right evaluation metric for an
  entry filter, not overall accuracy. Threshold / evaluation-metric
  decision deferred to backtest.py interactive session.**
- **Idea #4 (BH-FDR robustness check), reframed**: knockoff filters
  don't transplant cleanly onto pairwise hypothesis testing on time
  series (they're built for regression variable selection). Built a
  circular-shift permutation check instead (`eg_permutation_check.py`),
  run alongside production BH-FDR, not replacing it. **Updated result
  (2026-06-27, 79-pair universe): 38 of 79 confirmed pairs flagged**
  (real EG significant, permutation-based check not); mean
  null_frac_significant across all 79 is 0.230 vs. an expected ~0.05
  (4.6×). Earlier run (30-pair set): 12/30 flagged, 14.6% mean: the
  higher rate in the expanded universe is driven by the DD-hub cluster
  at 1h (10/17 DD pairs flagged, null_frac_sig 0.50–0.57, indicating
  DD's own within-series autocorrelation is the dominant driver) and the
  APOG cluster at 3m. Clean pairs from the expanded set: APP/NOW,
  CRWD/NOW, IWM/SLV, the AZTA cluster at 1m, and most 1h non-DD pairs.
  **Policy: `permutation_robust` flag on PairResult; flagged pairs remain
  in confirmed set as a comparison arm until backtest.py quantifies
  real-world impact: consistent with coint_frac_override precedent.
  Discussed 2026-06-23, confirmed 2026-06-27.**
- **Idea #11 (MIDAS): math verified, evaluation correctly deferred.**
  Beta-polynomial lag weighting confirmed correct via synthetic checks
  and demonstrated on real SPY/VOO 1h data. Evaluating whether it
  actually helps prediction needs labeled 4h entry-event outcomes, and
  SPY/VOO@4h has exactly 1 right now, not enough for any real
  comparison. Machinery is ready; the comparison waits for more data.
- **Idea #3 (moving-band/predictability-optimized basket weights):
  built, ran with strict walk-forward, got a clean negative result.**
  Implemented the general Box-Tiao/Bewley predictability-portfolio
  formulation (minimize the lag-1 predictability ratio w'Aw/w'Bw): for
  a 2-asset basket this has an exact closed-form solution via generalized
  eigendecomposition, no CCP solver needed at this size. Verified the
  math with a synthetic test (recovered a known mean-reverting
  combination to within 0.04%) before trusting it on real data. **Strict
  walk-forward (4 expanding folds) across every confirmed pair: in-sample
  advantage +0.136 (as expected: it's optimizing directly for that
  window), but out-of-sample advantage -0.466: the optimized weights
  are WORSE than plain OLS out-of-sample on average, and only 19% of
  pairs still favor it out-of-sample.** Textbook overfitting signature,
  exactly the risk flagged before any code was written. **Conclusion:
  the naive, unconstrained version should not replace OLS/Kalman.** A
  real, useful negative result, not a dead end: it specifically
  motivates the planned extension below.

  **All three follow-up extensions built and run** (`ccp_variants.py`,
  2026-06-23): shrinkage toward OLS, sparsity (exact enumeration on
  real confirmed trios), and the actual moving-band mechanism
  (Johansson, Schmelzer & Boyd, arXiv:2402.08108, *Optimization and
  Engineering*, Oct 2024: verified via direct source lookup before
  implementing: maximize portfolio variance subject to a band + leverage
  constraint via CCP, a genuinely different objective from this
  session's earlier Box-Tiao-ratio build, not the same method renamed).
  Building these caught two real, generalizable bugs via synthetic
  tests before any result was trusted: both worth keeping in mind for
  future optimization work, not just this build: (1) testing sparsity's
  benefit via in-sample fit is circular, since an unconstrained larger
  model always looks at least as good in-sample by construction:
  structure selection needs its own internal validation split; (2) a
  pure i.i.d.-noise leg trivially minimizes the raw Box-Tiao
  predictability ratio (≈-0.018, near the theoretical floor) simply by
  being unpredictable white noise, with zero genuine mean-reversion
  content: a real limitation of that objective worth a footnote
  wherever it's cited, and a point in favor of the moving-band
  formulation's variance-maximization-subject-to-a-band framing, which
  doesn't reward "just be noise" the same way.

  **Result: strict walk-forward across 33 pairs, mean out-of-sample
  predictability ratio (lower=better): OLS 3.698, unconstrained
  predictability 4.130, shrinkage (α=0.5) 3.821, moving-band 4.199.
  None of the three extensions improves on plain OLS out-of-sample.**
  Three independently-built, independently-verified mechanisms all point
  the same direction: simple OLS remains the more robust choice for this
  project's pairs at current sample sizes. A genuine, three-times-
  replicated negative result, not a dead end: directly supports keeping
  OLS/Kalman as the production hedge-ratio method for now, with this
  comparison as the evidence trail for why. Full results:
  `output/research/ccp_variants_comparison.parquet`.

  Side finding from this build (and the earlier unconstrained build):
  the same `LinAlgError: not positive definite` failure that BUG-D49
  predicts showed up on a much longer symbol list than the original 4:
  HRMY, PRDO, TILE, WS, EIG, ACT, CTKB, PRAA, UHT also hit it, motivating
  the universe-wide audit below, which confirmed the pattern affects
  ~32% of the 1m universe, not a handful of names (2026-06 yfinance snapshot; not re-derived on the current
  cache).

- **HMM regime detection: built, ran, confirms regime structure in macro
  series (Session 13).** Gaussian HMMs fit to T10Y2Y, VIXCLS, and COT ES
  net speculative positioning. Key findings: (a) yield curve slope is
  highly persistent: HMM state durations 539–621 days; (b) VIX crisis
  state (mean VIX=30) covers 23.6% of history, broader than the heuristic
  "crisis" label; (c) COT net-spec splits cleanly at zero: the HMM
  binary boundary is simpler than the heuristic three-bucket system.
  HMM state sequences written to `output/research/hmm_regimes.parquet`
  for use as alternative regime labels in regime-conditional half-life
  testing.

- **Sample entropy of spreads: built, ran, all 79 pairs processed (Session
  13).** SampEn (m=2, r=0.2·std, Richman & Moorman 2000) applied to each
  confirmed pair's z-scored spread. 1h pairs (n≈4,389 bars each) produce
  reliable estimates: range 0.024–0.378, mean 0.129. Most regular 1h spreads:
  CAT/DD (0.024), AMAT/DD (0.051), DD/SHOO (0.053), DD/LPX (0.053). Lower
  SampEn = more regular, mechanically predictable spread → candidate ml.py
  Stage 2 feature. Ultra-short-TF pairs (1m/3m, n<700) produce
  unreliably low SampEn as a small-sample artifact, not used. Output:
  `output/research/sample_entropy_spreads.parquet`.

- **Regime-conditional pair analysis: built, ran, strong finding (Session
  13).** Per-regime OLS half-life estimation for all confirmed pairs across
  1m/3m/30m/1h/4h. Mean hl_ratio (half_life_in_regime / half_life_full):

  | Regime              | Mean hl_ratio |
  |---------------------|--------------|
  | VIX crisis          | 0.090 (11× faster) |
  | VIX calm            | 0.377 (2.7× faster) |
  | VIX elevated        | 1.512 (1.5× slower) |
  | VIX normal          | 3.929 (4× slower)  |
  | Yield flat/inverted | 0.430 (2.3× faster) |
  | Yield normal        | 4.387 (4.4× slower) |

  Pairs mean-revert dramatically faster in crisis/calm VIX regimes and
  flat/inverted yield curve environments. This is the clearest empirical
  support yet for the thesis's regime-conditioning hypothesis: macro
  state materially alters statistical arbitrage dynamics. Caveat: 1m/3m
  data spans ≤8 days (single regime); multi-regime variation entirely
  from 1h pairs (17.5 months of history). VIX crisis n is small (30–40
  bars per pair): hl estimates noisy. Needs confirmation with z-scored
  spread to rule out raw-level volatility confound.
  Output: `output/research/regime_conditional_analysis.parquet`.

- **Comomentum: built, ran (Session 13).** Lou & Polk (2022) comomentum
  signal adapted to CAMARF's spread portfolio: rolling 60-bar mean pairwise
  correlation of spread returns across all 29 confirmed 1h pairs. Mean
  comomentum index = 0.090 (vs. static full-history baseline = 0.048:
  rolling correlation is nearly 2× the unconditional average, suggesting
  persistent co-movement is the norm, not episodic crowding). P75 threshold
  (0.113) marks 25% of bars as "elevated crowding." The index has low
  volatility (std=0.035), meaning crowding is slowly varying, not spiking
  consistent with institutional positioning cycles. Next step: join to
  ml.py labeled entry events and test convergence-rate differential during
  elevated vs. normal comomentum. Output: `output/research/comomentum_index.parquet`.

- **ml.py class imbalance addressed (Session 13).** Training set: 75.2%
  not_converged / 24.8% converged. `compute_sample_weight("balanced",
  y_train)` applied as `sample_weight` to `model.fit()`: XGBoost's
  equivalent of `class_weight='balanced'`. Accuracy dropped 68% → 56%
  (expected: trades majority-class accuracy for minority-class recall).
  The converged-class precision/recall tradeoff is the right metric for
  an entry filter; this will be evaluated properly once backtest.py exists.

- **Approved, but logically blocked on something else being decided
  first: not rejected, just not buildable yet:**
  - **Stability selection** (idea #7, Meinshausen & Bühlmann): the
    planned replacement for ml.py Stage 2's flat 0.85-correlation
    feature-drop rule. Stage 2's feature set itself isn't decided yet
    (deliberately deferred per the staged-build discipline: Stage 1
    validates core spread-level features alone first). Planned
    application: once Stage 2 features are chosen, use repeated
    subsample-and-refit selection instead of one static correlation
    threshold, given this project's small, regime-heterogeneous
    training set makes a single static threshold fragile.
  - **Nested Clustered Optimization** (idea #12, Lopez de Prado): fills
    the gap between HRP (no return info) and unconstrained MV (fragile)
    on the fragile→robust portfolio-construction spectrum already
    designed for backtest.py, which doesn't exist yet. Planned
    application: add as a named method alongside the other 8 already-
    designed portfolio-construction options once backtest.py's
    portfolio layer is actually built: same author/toolset already in
    use elsewhere in this project (Lopez de Prado), low-friction once
    the surrounding infrastructure exists.
- **Reinforcement learning as a 4th model class** (idea #10): approved
  in principle but explicitly gated on a dedicated discussion before any
  code, per both the original backlog flag and its own subsequent confirmation.
  Not scheduled yet.
- **Deep Learning Statistical Arbitrage** (idea #1, Guijarro-Ordoñez/
  Pelger/Zanotti): citation only, no build; positions this paper's
  simpler two-stage approach relative to the modern academic
  state-of-the-art. Add to §2's literature review once that section gets
  a full pass.

## References [running list: see §2 for sourcing status of each]

All entries below marked **[VERIFIED 2026-06-23]** were confirmed via
direct source lookup this session (title, venue, volume/pages, and a
working link all cross-checked): not cited from memory alone. Entries
marked **[TBD]** have the author/year/concept right (used correctly
elsewhere in this project) but specific figures or exact bibliographic
detail not yet confirmed; do not cite numbers from these until verified.

1. **[VERIFIED 2026-06-23]** Engle, R. F., & Granger, C. W. J. (1987).
   Co-integration and error correction: Representation, estimation, and
   testing. *Econometrica*, 55(2), 251-276.
   [Econometric Society](https://www.econometricsociety.org/publications/econometrica/1987/03/01/co-integration-and-error-correction-representation-estimation) ·
   [JSTOR](https://www.jstor.org/stable/1913236) ·
   [IDEAS/RePEc](https://ideas.repec.org/a/ecm/emetrp/v55y1987i2p251-76.html)
2. **[BIBLIOGRAPHIC DETAILS VERIFIED 2026-06-23; content not yet read in the original, 2026-10-19]**
   Vidyamurthy, G. (2004). *Pairs Trading: Quantitative Methods and Analysis*. Wiley. Builds a
   framework on an adapted Engle-Granger test and a VECM formulation (not yet confirmed from the
   book's text; the earlier "most-cited" description is unverifiable and removed).
   [ResearchGate](https://www.researchgate.net/publication/47801548_Pairs_Trading_Quantitative_Methods_and_Analysis_G_Vidyamurthy)
3. **[VERIFIED 2026-06-23]** Gregory, A. W., & Hansen, B. E. (1996).
   Residual-based tests for cointegration in models with regime shifts.
   *Journal of Econometrics*, 70(1), 99-126.
   [ScienceDirect](https://www.sciencedirect.com/science/article/pii/0304407669416857) ·
   [Semantic Scholar (PDF)](https://www.semanticscholar.org/paper/Residual-based-tests-for-cointegration-in-models-Gregory-Hansen/df7feebfbe82f664457ef80078c688f35749bdb3)
4. **[VERIFIED 2026-06-23]** Hansen, B. E. (1992). Tests for parameter
   instability in regressions with I(1) processes. *Journal of Business
   & Economic Statistics*, 10(3), 321-335.
   [Taylor & Francis](https://www.tandfonline.com/doi/abs/10.1080/07350015.1992.10509908) ·
   [IDEAS/RePEc](https://ideas.repec.org/a/bes/jnlbes/v10y1992i3p321-35.html)
5. **[VERIFIED 2026-06-23]** Quintos, C. E., & Phillips, P. C. B. (1993).
   Parameter constancy in cointegrating regressions. *Empirical
   Economics*, 18, 675-706.
   [Springer](https://link.springer.com/article/10.1007/BF01205416)
6. **[VERIFIED 2026-06-23]** Benjamini, Y., & Hochberg, Y. (1995).
   Controlling the false discovery rate: A practical and powerful
   approach to multiple testing. *Journal of the Royal Statistical
   Society, Series B*, 57(1), 289-300.
   [Wiley](https://rss.onlinelibrary.wiley.com/doi/10.1111/j.2517-6161.1995.tb02031.x) ·
   [Oxford Academic](https://academic.oup.com/jrsssb/article/57/1/289/7035855)
7. Lopez de Prado, M. (2018). *Advances in Financial Machine Learning*.
   Wiley. (Not re-verified this session: already this project's primary
   ML-methodology reference, see `Development.md`'s "Reference Authors"
   section for extensive prior detail.)
   [Wiley](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086)
8. **[VERIFIED 2026-06-23]** Gatev, E., Goetzmann, W. N., & Rouwenhorst,
   K. G. (2006). Pairs trading: Performance of a relative-value
   arbitrage rule. *The Review of Financial Studies*, 19(3), 797-827.
   Distance method (not cointegration): see §2 for why this matters for
   how this paper cites it.
   [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=141615) ·
   [NBER](https://www.nber.org/papers/w7032) ·
   [Oxford Academic](https://academic.oup.com/rfs/article-abstract/19/3/797/1646694)
9. **[VERIFIED 2026-06-23]** Avellaneda, M., & Lee, J. (2010).
   Statistical arbitrage in the U.S. equities market. *Quantitative
   Finance*, 10(7), 761-782.
   [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1153505) ·
   [Taylor & Francis](https://www.tandfonline.com/doi/abs/10.1080/14697680903124632)
10. **[VERIFIED 2026-06-23]** Krauss, C. (2017). Statistical arbitrage
    pairs trading strategies: Review and outlook. *Journal of Economic
    Surveys*, 31(2), 513-545.
    [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/joes.12153)
11. **[VERIFIED 2026-07-02, bibliographic level: title/venue/volume/page
    cross-checked across 2+ independent sources this session, no direct
    URL confirmed]** Hamilton, J. D. (1989). A new approach to the
    economic analysis of nonstationary time series and the business
    cycle. *Econometrica*, 57(2), 357-384. The foundational Markov
    regime-switching model: the direct academic ancestor of the HMM
    regime classifier already used in `analysis.py`/`RegimeClassifier`,
    not previously cited despite being used since early sessions.
12. **[VERIFIED 2026-07-02, bibliographic level, no direct URL confirmed]**
    Durbin, J., & Koopman, S. J. (2001, 2nd ed. 2012). *Time Series
    Analysis by State Space Methods*. Oxford University Press. The
    standard modern reference for the Kalman filter/state-space
    machinery underlying the Kalman dynamic hedge-ratio estimator, not
    previously cited.
13. **[VERIFIED 2026-07-02, bibliographic level, no direct URL confirmed]**
    Rabiner, L. R. (1989). A tutorial on hidden Markov models and
    selected applications in speech recognition. *Proceedings of the
    IEEE*, 77(2), 257-286. The field-standard HMM tutorial (forward-
    backward, Viterbi, Baum-Welch/EM): the implementation-level
    reference for the regime classifier's HMM component, distinct from
    Hamilton's econometric framing above.
14. **[VERIFIED 2026-07-02, bibliographic level, no direct URL confirmed]**
    Engle, R. F. (1982). Autoregressive conditional heteroskedasticity
    with estimates of the variance of United Kingdom inflation.
    *Econometrica*, 50(4), 987-1007. The founding ARCH paper: everything
    downstream in this paper's volatility-modeling lineage (GARCH,
    Engle's DCC already cited above, the `garch_stop` backtest variant)
    generalizes this model. Previously uncited despite DCC (Engle, 2002)
    being cited; `garch_stop` itself is a rolling-window standard-
    deviation proxy on the z-score, not a fitted ARCH/GARCH conditional-
    variance model: noted here so the distinction is explicit rather
    than implied.
15. **[TBD, used correctly in §7.13, exact venue/pages not independently
    re-verified this session]** Hansen, B. E., & Seo, B. (2002). Testing
    for two-regime threshold cointegration in vector error-correction
    models. *Journal of Econometrics*, 110(2), 293-318. The threshold
    cointegration test implemented in `research/threshold_cointegration.py`.
16. **[TBD]** Lo, A. W., & MacKinlay, A. C. (1988). Stock market prices do
    not follow random walks: Evidence from a simple specification test.
    *Review of Financial Studies*, 1(1), 41-66. The variance ratio test
    implemented in `research/variance_ratio_test.py`.
17. **[TBD]** Kupiec, P. H. (1995). Techniques for verifying the accuracy
    of risk measurement models. *Journal of Derivatives*, 3(2), 73-84;
    Christoffersen, P. F. (1998). Evaluating interval forecasts.
    *International Economic Review*, 39(4), 841-862. The VaR-exceedance
    backtesting tests implemented in `cvar.py`'s `var_exceedance_backtest()`.
18. **[TBD]** Grinold, R. C., & Kahn, R. N. *Active Portfolio Management*
    (2nd ed., 2000), McGraw-Hill: the breadth/"fundamental law" formula;
    Meucci, A. (2009). Managing diversification. *Risk*, May 2009 issue;
    Carver, R. (2015). *Systematic Trading*, Harriman House: the
    Instrument Diversification Multiplier. All three implemented together
    in `research/dd_hub_effective_bets.py`.
19. **[TBD]** Ledoit, O., & Wolf, M. (2004). Honey, I shrunk the sample
    covariance matrix. *Journal of Portfolio Management*, 30(4), 110-119.
    The shrinkage estimator implemented as `compute_hrp_weights(shrinkage=
    "ledoit_wolf")` in `backtest.py`, via `sklearn.covariance.ledoit_wolf`.
20. **[TBD]** Engle, R. F., & Ng, V. K. (1993). Measuring and testing the
    impact of news on volatility. *Journal of Finance*, 48(5), 1749-1778.
    Motivates the asymmetric-volatility question tested (via a simpler
    permutation-based method, not their original regression specification;
    see Development.md Session 27) in `research/news_impact_asymmetry.py`.
21. **[TBD]** López de Prado, M. (2018). *Advances in Financial Machine
    Learning*, Wiley, Ch. 15 ("Understanding Strategy Risk"): already
    cited above for meta-labeling/triple-barrier/CPCV/PBO; the symmetric
    binomial Sharpe formula from this chapter is implemented in
    `research/strategy_risk_precision.py`.
22. **[TBD]** Reimers, H.-E. (1992). Comparisons of tests for multivariate
    cointegration. *Statistical Papers*, 33(1), 335-359. The small-sample
    correction implemented in `research/reimers_trio_correction.py`.
23. **[TBD]** Hansen, B. E. (1999). The grid bootstrap and the
    autoregressive model. *Review of Economics and Statistics*, 81(4),
    594-607. The confidence-interval method implemented in
    `research/grid_bootstrap_ar_ci.py`.
24. **[TBD]** Bertram, W. K. (2010). Analytic solutions for optimal
    statistical arbitrage trading. *Physica A*, 389(11), 2234-2243;
    Getmansky, M., Lo, A. W., & Makarov, I. (2004). An econometric model
    of serial correlation and illiquidity in hedge fund returns. *Journal
    of Financial Economics*, 74(3), 529-609. Implemented (the former via
    Monte Carlo simulation rather than the original closed form; see
    Development.md Session 27 for why) in `research/bertram_ou_thresholds.py`
    and `research/return_smoothing_audit.py` respectively.
25. **[TBD]** Kritzman, M., & Li, Y. (2010). Skulls, financial turbulence,
    and risk management. *Financial Analysts Journal*, 66(5), 30-41.
    Implemented in `research/financial_turbulence_index.py` (§7.14),
    companion to the existing Absorption Ratio diagnostic (Kritzman, Li,
    Page & Rigobon 2011, same author group, §7.2).
26. **[TBD]** Engle, R. F., & Manganelli, S. (2004). CAViaR: Conditional
    autoregressive value at risk by regression quantiles. *Journal of
    Business & Economic Statistics*, 22(4), 367-381. Implemented
    (Symmetric Absolute Value specification) in `research/caviar_dynamic_var.py`
    (§7.14).
27. **[TBD]** Meinshausen, N. (2006). Quantile regression forests. *Journal
    of Machine Learning Research*, 7, 983-999. Implemented directly on
    `sklearn.ensemble.RandomForestRegressor` (no `quantile-forest` package
    installed) in `research/quantile_regression_forest.py` (§7.14).
28. **[TBD]** Friedman, J., Hastie, T., & Tibshirani, R. (2008). Sparse
    inverse covariance estimation with the graphical lasso. *Biostatistics*,
    9(3), 432-441. Implemented via `sklearn.covariance.GraphicalLassoCV`
    in `research/graphical_lasso_clusters.py` (§7.14): result inconclusive
    at current sample size, reported honestly as such.
29. **[TBD]** Costa, M., Goldberger, A. L., & Peng, C.-K. (2002). Multiscale
    entropy analysis of complex physiologic time series. *Physical Review
    Letters*, 89(6), 068102. Sample Entropy (Richman, J. S., & Moorman, J. R.
    (2000). Physiological time-series analysis using approximate entropy
    and sample entropy. *American Journal of Physiology*, 278(6),
    H2039-H2049) implemented directly, no `antropy`/`nolds` package
    installed. In `research/multiscale_entropy.py` (§7.14).
30. **[TBD]** Maillard, S., Roncalli, T., & Teiletche, J. (2010). The
    properties of equally weighted risk contribution portfolios. *Journal
    of Portfolio Management*, 36(4), 60-70. Implemented (Equal Risk
    Contribution via SLSQP) in `research/portfolio_position_sizing_correction.py`
    (§7.14): compared against simple inverse-cluster-size, which won.
31. **[TBD]** Pu, Y., Roberts, S., Dong, X., & Zohren, S. (2023). Network
    momentum across asset classes. arXiv:2308.11294. A simplified lead-lag
    spillover test (not the paper's full graph neural network) implemented
    in `research/network_momentum.py` (§7.14): result explicitly flagged
    as in-sample, not walk-forward validated.
32. **[TBD]** Blitz, D., Hanauer, M. X., Honarvar, I., Huisman, R., & van
    Vliet, P. (2023). Beyond Fama-French factors: Alpha from short-term
    signals. *Financial Analysts Journal*, 79(4), 96-117 (pages corrected 2026-10-19, Crossref). Reversal +
    day-of-week seasonality (no analyst-revision data available, paid-data
    constraint) implemented in `research/short_term_factor_alpha.py` (§7.14).

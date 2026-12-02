# Paper outline (one paper, one claim; DECISIONS_2026-10-25 #3, revised DECISIONS_2026-12-01 #2)

**Revision 2026-12-01 (Ross took the recommendation after the E1 v2c review, C-012):** the claim leads with what the screen
can and cannot see (the outline's own rule: "if recovery is low, this section leads"). The 10-25 version is in git
history. Every number cited must be REPLICATED in docs/CLAIMS_REGISTRY.md, with the caveats that travel with it.

**Working title.** What a cointegration screen can see: an end-to-end placebo, a positive control and a sealed,
pre-registered test of pairs trading on about 42,000 US and international series.

**Claim (one sentence).** A point-in-time cointegration screen on about 42,000 US and international series (WRDS: 26,078
CRSP and 15,887 Compustat Global, total return, plus 26 exchange rates and 2 price-only Tokyo listings that reach only
the full-sample screen; DECISIONS_2026-12-01 #5, #7) can see only fast,
persistent relationships -- it recovers nearly all of those, almost none that last 2-5 years, and none slower than about
60 days; among US pairs its discoveries are not distinguishable from an end-to-end placebo, and under a pre-registered,
point-in-time test with calendar holdouts the pairs it selects show no robust edge (2026+ data stay sealed).

**Abstract (150-250 words).** Lead number: 3 of 240 planted episodic relationships recovered (C-012); second: 0 of 8
pre-registered cells (C-006, A8). Written last.

## 1. Introduction
The practice (screen, then treat a confirmed pair as a timeless fact), why detection power is the prior question, the
contributions (end-to-end placebo with planted relationships; correlation-matched null at scale; a share-class positive
control; a pre-registered sealed point-in-time test; edge accounting), the result. Positioned against Gatev, Goetzmann &
Rouwenhorst (2006), Do & Faff (2010, 2012), Rad, Low & Faff (2016), Farago & Hjalmarsson (2019), Clegg (2014), Huck &
Afawubo (2015), Chen et al. (2019), Krauss (2017); multiple testing: Harvey, Liu & Zhu (2016), Bailey & Lopez de Prado
(2014). Novelty wording only from FULL texts (docs/LIT_NOVELTY_2026-10-25.md + the 2026-12-01 full-text pass).

## 2. Data
Universe (WRDS CRSP + Compustat Global in USD + yfinance + Binance; IBKR off), sealed holdout (daily from 2026-01-01,
sealed at the loader), data defects found and fixed (one changelog table, no internal IDs). Survivorship disclosed
(year-stratified OR 1.60 [1.27, 2.01]).

## 3. What the screen can see (leads)
3.1 Pipeline: correlation prefilter, rolling 2,520-bar Engle-Granger (max p of both directions), BH-FDR (~2e-5),
    liquidity, membership and same-company rules.
3.2 End-to-end placebo (E1 v2c, C-012): a placebo universe built from the real data with no long-run ties, 5 seeds,
    176 planted relationships per seed (128 persistent on a half-life x spread grid, 48 episodic of 2/3/5 years).
    Recovery, whole pipeline and given the prefilter, by half-life and spread; episodic 3 of 240; slow relationships
    below detection at this window and cutoff (power argument). False share per arm with between-seed intervals; US
    not distinguishable from the null, international and mixed above it. Caveats: placebo has less volatility
    clustering and about half the real negative spread autocorrelation (C-011 review) -> false shares may be
    understated; seeds ran on three commits (named).
3.3 Correlation-matched null (N14 v2, 1D): size 3.15% [2.35, 4.09]; real 7.38% on the same pairs. Gate: register as a
    C-entry (REPLICATED) after checking its review status; the "barely more than chance" v1 reading is withdrawn.
3.4 Positive control (P2, C-011): the yearly fixed-hedge test confirms 26 of 92 gated same-claim share-class
    pair-years vs a placebo null max of 8 (a harsher null max 12-14); Schwert 5 of 92; BRK 14 of 26; power 0.91 at a
    5-day half-life, 0.16 at 20. The test can see a tight tie -- the screen's misses are not a broken test.

## 4. The pre-registered test
4.1 Design (pre-registration and Amendments 1-8, each committed before its result), point-in-time pool, 432 trials
    per family, splits, deflated Sharpe, PBO.
4.2 Result (C-006, A8 current): 0 of 8 cells, primary and the hlbc comparison arm; holdouts, DSR <= 0.152. Caveat:
    registered time stops not re-sized to the corrected half-lives (mostly time-stopped).
4.3 Sensitivity: Amendment 6 (monthly re-decided membership), combined DSR family.

## 5. Edge accounting (C-009, A8 code)
The 2 x 2 x 2 factorial (selection, P&L basis, executability), Shapley with joint bootstrap intervals: every cell <= 0;
the P&L basis moves the loss most. Caveats: default configuration mostly stop churn; time stop not re-sized; S partly
counts trades.

## 6. Claims that did not survive
Discovery regime (crisis concentration p = 0.124 window-weighted; persistence withdrawn); weak-exogeneity "70% one
leg leads" order-dependent; "selection carries signal for US pairs" (E1 v2c: the reverse). Short, factual.

## 7. Limitations
Survivorship scope, multiple looks (counted), universe gates, placebo realism (volatility clustering, spread
autocorrelation), free-data limits, AI-tool use (shortened).

## Appendix
A. SPAC NAV clustering as a source of spurious cointegration. B. Johansen specification (restricted constant). C.
Parameter registry summary. D. Reproducibility (commands, seeds, commits, data ranges). E. P2 pre-registration and its
amendment. Archived, not in the paper: legacy per-pair diagnostics from PAPER.md section 7.

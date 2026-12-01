# What a cointegration screen can see (DRAFT, 2026-12-01)

Status: working draft per docs/PAPER_OUTLINE_2026-10-25.md (revision 2026-12-01). Sections are added as their claims
pass review. Every number carries its claims-registry ID in brackets for checking; the IDs are removed in the final
text. Sections not yet drafted: abstract, 1, 2, 6, 7, appendices.

## 3. What the screen can see

### 3.1 The screen

The screen is the discovery step every later section depends on. Within each 2,520-trading-day window (about ten years,
rolled forward), it keeps candidate pairs whose return correlation clears a prefilter, tests each with Engle-Granger in
both directions (the larger p-value counts), and controls the false discovery rate across the window's family with
Benjamini-Hochberg; at this family size the effective cutoff is near p = 2e-5. Liquidity (rolling dollar volume),
index-membership and same-company rules apply before testing. A pair confirmed in a window enters the point-in-time pool
at the next month-end (Section 4).

### 3.2 An end-to-end placebo with planted relationships

To learn what this machinery finds, we run it end to end on a universe where we know the answer [C-012]. Each placebo
universe is rebuilt from the real data: every series keeps its own calendar, gaps, dollar volume and index-membership
history, and its returns are drawn in blocks on day paths shared across the whole market, so contemporaneous
co-movement and market-wide volatility states survive while any long-run tie between two series is destroyed. Into each
universe we plant 176 relationships with known properties: 128 persistent mean-reverting spreads on a grid of half-lives
(5, 20, 60, 120 days) and spread widths (0.05-0.20 in log terms), and 48 episodic ones that hold for 2, 3 or 5 years
and are random walks otherwise. Five independent seeds give 880 planted relationships, scored separately on the two pool
definitions.

The screen sees fast, persistent relationships and little else. Once a fast persistent pair passes the correlation
prefilter it is found essentially every time (half-life 5 days: 92 of 92; 20 days: 135 of 136 in the k1 pool); counting
the prefilter, 57% and 84% are found, with the losses at the prefilter and concentrated on the wider spreads. Slow
relationships are below detection: 13% at a 60-day half-life and 1% at 120 days. A rough analytic check suggests why: a
2,520-day Engle-Granger test at a cutoff near 2e-5 needs a statistic around -5.5, while the expected statistic for a
60-day half-life is nearer -3.8 (a direct power simulation at this window and cutoff has not been run). We read this as
a power limit of the window and the multiple-testing cutoff, not a coding defect. Episodic relationships -- the kind a rolling
screen is meant to catch -- are almost never found: 3 of 240, all of them 5-year episodes, none of the 2- or 3-year
ones.

The same placebo measures how much of what the screen reports on real data could be false. Comparing the placebo's
tail rate with the real screen's, the estimated false share of real windows passing the cutoff is 0.36 (95% interval
0.21-0.51 across seeds) for international pairs and 0.11 (0.05-0.18) for pairs with one leg in each market. For US pairs
under the liquidity and index gates it is 0.60 (0.23-0.97): the real US tail rate lies inside the range of the five
placebo seeds, so with five seeds the US discoveries cannot be distinguished from what the placebo produces with no
long-run ties at all. The estimate treats every real window as null, so it is an upper-bound-style figure; against that,
the placebo carries less volatility clustering than real data and about half the real spreads' short-run negative
autocorrelation, both of which raise rejection rates under the null, so the true false shares may be higher still.

### 3.3 A correlation-matched null for the test itself

The placebo calibrates the whole pipeline; a narrower question is whether the Engle-Granger test, applied to pairs that
already passed the correlation prefilter, rejects more often on real data than on correlated pairs with no long-run tie
[C-013]. On a uniform sample of 298 of the daily screen's candidates, a joint block bootstrap of each pair's returns --
which keeps their correlation and destroys any cointegration -- gives the test a size of 3.15% (2.35-4.09) at nominal
5%. On real data the screen rejects 5.71% of 66,718 candidate pairs, 1.4 to 2.4 times the null. The excess sits entirely
between p = 0.01 and 0.05; below 0.01 the real rate equals the null's. True fast relationships would put most of their
rejections below 0.01 (75-95% at half-lives of 10-40 days in the same experiment), so this mild excess looks more like
slow ties or a residual mis-calibration of the null than like a hidden set of tradable pairs. It says nothing about the
far tail where the screen's actual cutoff lies.

### 3.4 A positive control: share classes

A screen that finds almost nothing raises the obvious objection that the test is broken. The cleanest check uses pairs
whose tie is contractual: two share classes of one company with the same claim on dividends and liquidation, the
calibration group Farago & Hjalmarsson (2019) used for the same reason. We pre-registered a yearly version of the test
(slope fixed at one, Benjamini-Hochberg within each year, a placebo Monte Carlo null of the identical procedure) before
computing any real statistic [C-011]. On the 12 liquid same-claim pairs of 2000-2024 (92 testable pair-years), it
confirms 26 pair-years; 199 placebo rebuilds give a median of 3 and a maximum of 8 (Monte Carlo p = 0.005), and a harsher
parametric null matched to the real spreads' autocorrelation and fat-tailed volatility clustering gives a maximum of
12-14. The test can see a tight tie.

The control also shows the limits. Berkshire Hathaway's two classes supply 14 of the 26 (the other eleven pairs 12 of
69, against about one expected by chance). With a lag rule that holds its size better, the count falls to 5 (p = 0.04).
And 72% of these contractually tied pair-years are not confirmed within a year: the test's power is 0.91 for a 5-day
half-life and 0.16 for 20 days. A one-year non-rejection says little, and a long-window screen at a strict cutoff sees
only the fastest, most persistent ties -- which is what the placebo showed.

## 4. The pre-registered test

### 4.1 Design

The question this section answers is narrow: if a trader took the pairs the screen selects, point in time, and traded
them under rules fixed in advance, would any configuration show an edge that survives correction for the number of
configurations tried? The design was registered before any result existed (docs/PREREGISTRATION_STRATEGY_SEARCH_
2026-09-27.md) and every later change was committed as a numbered amendment before the run it governs.

The pool is point-in-time. A pair enters on the first month-end at which it is in the as-of Benjamini-Hochberg family of
the rolling screen, using only windows that end before that date; it can be traded only from then on. Two pools are
tested: pairs confirmed in at least one window (k1, 797 pairs) and in at least two (k2, 69 pairs). The grid has 216
configurations per pool -- entry and exit thresholds, stop, maximum holding period as a multiple of the pair's rolling
half-life, and the hedge-ratio method -- so N = 432 trials enter the multiple-testing correction. Each configuration is
scored on four calendar splits (development / holdout 50/50, 60/40, 70/30, 80/20, with a 1% embargo); within each split
the configuration with the best median development fold is carried to the holdout. P&L is in dollars at the entry hedge,
with $0.005 per share plus 5 bps per side, and a portfolio-level capital simulation is the reported Sharpe.

A configuration counts as a signal only if, in every split, its holdout Sharpe is positive, its deflated Sharpe ratio
(Bailey & Lopez de Prado 2014) over the development period is at least 0.95, and its probability of backtest
overfitting (CSCV, 16 blocks) is below 0.20. Anything less is reported as "no robust signal".

All evaluation ends on 2025-12-31. Data from 2026-01-01 onward are sealed at the data layer -- no live cache holds a
sealed row, and the search drops any trade that touches one -- and are kept for a later confirmatory test. The holdouts
in this section are therefore calendar splits of the development data, not the sealed period.

### 4.2 Result

No configuration meets the criterion in either pool, under the primary specification or the pre-registered comparison
arm [C-006, Amendment 8]. In the primary arm the selected configuration's holdout Sharpe is -0.22, -0.22, -0.21 and +0.02
for k1 across the four splits and -0.48, +0.14, -0.08 and +0.16 for k2. The largest deflated Sharpe ratio anywhere is
0.15. The k1 cells have low overfitting probabilities (PBO < 0.20) but deflated Sharpe ratios below 1e-5: the selected
configurations are stable, and they lose. The comparison arm, which replaces the rolling half-life with a
bias-corrected estimate, has positive k2 holdouts in all four splits (0.07 to 0.31), with deflated Sharpe ratios of at
most 0.15 and overfitting probabilities of 0.23 to 0.64; that is not evidence of skill.

Two features of the run qualify what it tests. First, the amendment that produced this result corrected the rolling
half-life estimator, which shortened the estimated half-lives roughly fourfold. The registered maximum-holding
multipliers were deliberately not re-sized, so most trades now end at the time stop (k1: 62% of exits, up from 27%).
The result therefore holds for the registered grid; a grid re-sized to the corrected half-lives would be a new,
separately registered family and has not been tested. Second, this was not a single look. The same grid has been run
at least seven times as defects were found and fixed, each time with earlier outcomes known; every pass reached the same
verdict, and the deflated Sharpe ratio counts the 432 trials of one pass, not all passes.

### 4.3 Sensitivity

Re-deciding pool membership monthly rather than holding a pair from its entry date (Amendment 6) does not change the
verdict: 0 of 8 cells pass, and every deflated Sharpe ratio is at most 0.07 with the combined family of 864 trials
[C-006].

## 5. Edge accounting

Earlier versions of this pipeline did report profitable pairs. Three errors were found in them: pairs selected with
full-history information (S), P&L measured in spread units under a drifting hedge rather than in dollars at the entry
hedge (P), and trades kept across multi-day price holes that could not have been executed (X). To see whether any of
these errors had been producing an edge, we run all 2 x 2 x 2 combinations of old and corrected choices on the same
pools and one production configuration, and attribute the change in Sharpe ratio to each factor with Shapley values and
a joint stationary block bootstrap (design registered before the first run: docs/EDGE_ACCOUNTING_DESIGN_2026-10-25.md).

There is no edge to account for. In the common era 2005-2025, every one of the eight combinations loses money, in both
pools [C-009]:

| pool | all old | P corrected only | S corrected only | all corrected |
|---|---|---|---|---|
| k1 | -3.37 | -0.98 | -2.66 | -0.22 |
| k2 | -0.88 | -0.44 | -0.97 | -0.12 |

(equal-notional daily Sharpe; correcting X changes no cell, because no trade in this era spans a hole once the other
choices are fixed.) Correcting the P&L basis moves the loss toward zero the most (Shapley value 2.42, 95% interval
[1.75, 3.11] in k1; 0.65 [0.17, 1.13] in k2); correcting selection adds 0.74 [0.34, 1.12] in k1 and an amount
indistinguishable from zero in k2. The errors made a losing strategy look worse in spread units, not better; they did not
hide or create an edge. A capital-constrained replay of the corrected point-in-time book gives Sharpe ratios of -0.27
(k1) and -0.07 (k2).

Three caveats go with these numbers. The production configuration is dominated by stop-outs: 78-81% of trades in every
cell exit at the stop, with a median hold of one bar, because entries are not capped and most start at or beyond the
stop level (72% of the corrected k1 book's entries). These trades set the sign of every cell, and the selection factor
partly measures how many of them each selection rule produces. The corrected half-life is about half as long as the old
one, and the configuration's time stop, set at twice the half-life, was not re-sized; much of the larger loss relative
to the previous run comes from winners cut short by that stop, not from the corrected estimate itself. And a failed
half-life estimate now blocks entry, removing about one trade in seven, mostly at extreme deviations.

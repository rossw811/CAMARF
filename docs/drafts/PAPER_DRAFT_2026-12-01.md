# What a cointegration screen can see (DRAFT, 2026-12-01)

Status: working draft per docs/PAPER_OUTLINE_2026-10-25.md (revision 2026-12-01). Sections are added as their claims
pass review. Every number carries its claims-registry ID in brackets for checking; the IDs are removed in the final
text. Sections not yet drafted: abstract, 1, 2, 3, 6, 7, appendices.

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

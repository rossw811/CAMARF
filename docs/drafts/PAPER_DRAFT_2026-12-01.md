# What a cointegration screen can see (DRAFT, 2026-12-01)

Status: working draft per docs/PAPER_OUTLINE_2026-10-25.md (revision 2026-12-01). Sections are added as their claims
pass review. Every number carries its claims-registry ID in brackets for checking; the IDs are removed in the final
text. Appendices C-F are drafted (A and B dropped, Ross 2026-12-03). Revised 2026-12-07: ten placebo seeds (Section
3.2) and the capped-entry arm (Section 5), both independently reviewed.

## Abstract (draft)

Pairs trading rests on a screen: test many pairs for cointegration, trade the ones that pass. The studies we
checked report what such screens find, not what they can find or how much of it would appear by chance. We measure
both. Running a
point-in-time rolling Engle-Granger screen with false-discovery control end to end on placebo universes built from the
real data of about 42,000 US and international series, with 1,760 planted relationships of known speed and duration, we
find that it recovers 59% of planted relationships with a 5-day half-life and 83% at 20 days, 15% at 60 days, and 4 of
480 that hold for only two to five years. Across ten placebo seeds, an estimated 55% of the windows it confirms among
US pairs (95% interval 36-74%) and 45% among international pairs could arise without any long-run tie -- an estimate
that treats every real window as null; for pairs with one leg in each market the figure is 18%. Trading the pairs the screen selects under a
pre-registered grid of 432 configurations with calendar holdouts, no configuration passes the registered criterion (0 of
8 cells); the grid's holding limits were not re-sized after a half-life correction, and it was re-run several times as
defects were fixed, so the result is specific to the registered rules. Of three errors found in earlier versions of the
pipeline, one -- trades booked across multi-year price holes -- had created an apparent edge. Data from 2026 on remain
sealed.

## 1. Introduction

A cointegration screen turns a statistical test into a list of tradable pairs, and the list then gets treated as a set
of facts. Two questions come before any trading result: what kinds of relationship can the screen detect at all, and how
much of what it reports would it also report if no relationship existed? The literature mostly answers neither. The
classic designs select pairs in a formation window and trade them in the next (Gatev, Goetzmann and Rouwenhorst 2006);
cointegration variants add an Engle-Granger test to a distance ranking (Rad, Low and Faff 2016, who report positive
returns after costs and fewer trading opportunities from 2009; Huck and Afawubo 2015 report high and stable returns for
a cointegration method on the S&P 500; Do and Faff 2010, 2012, on declining profits). Farago and Hjalmarsson (2019)
argue that true pairwise cointegration among ordinary stocks is rare and use share-class pairs as their contrast case;
Clegg (2014), on daily data for the stocks in the S&P 500 as of August 2013, over 2002-2012, reports that of the pairs
cointegrated in one calendar year only 4.5-7.2% are cointegrated in the next, depending on the test [secondary source:
CXO Advisory's summary of the SSRN working paper, checked 2026-12-13; the full text was not reachable, so the tests
used and the per-year cointegrated share are not cited]. None of these measures the detection power or the
false-discovery share of a screen as it is actually run.

We do that for a screen run at scale -- rolling ten-year windows, Benjamini-Hochberg control, liquidity and membership
gates, on about 42,000 US and international series -- and then ask whether the pairs it selects can be
traded. The contributions are: (i) an end-to-end placebo of the whole discovery pipeline with planted relationships,
which measures recovery by speed and duration and the false share of real discoveries (to our knowledge not found in the
sources we checked); (ii) a correlation-matched null for the test on the screen's own candidates; (iii) a pre-registered
positive control on share-class pairs, with a placebo Monte Carlo null and measured power, building on Farago and
Hjalmarsson's use of the same group; (iv) a pre-registered, point-in-time strategy test with the deflated Sharpe ratio
(Bailey and Lopez de Prado 2014) and the probability of backtest overfitting (Bailey, Borwein, Lopez de Prado and Zhu
2017) over every configuration tried, in the spirit of Harvey, Liu and Zhu's (2016) multiple-testing critique; and (v) an
accounting of how three errors in earlier versions of the pipeline moved its results.

The screen sees only fast, persistent relationships; it rejects more often on real data than on a placebo with no
long-run ties, but about half of what it confirms among US and among international pairs could arise without one; a
yearly version of its test detects pairs whose tie is contractual; and under the registered trading
rules the pairs it selects show no robust edge. Section 2 describes the data,
Section 3 the screen and its calibration, Section 4 the strategy test, Section 5 the edge accounting, Section 6 the
claims that did not survive, and Section 7 the limitations.

## 2. Data

The screen runs on 41,993 daily series from the WRDS cache with price data: 26,078 US listings from CRSP and 15,887
international listings from Compustat Global, both total return -- the latter built from the vendor's total-return
factor (checked against known dividends) and converted to US dollars -- plus 26 US-dollar exchange rates (1971 to
2025-02-07) and two Tokyo listings with prices only (from 2023). These 28 enter only the full-sample screen: the
exchange rates carry no volume (so never pass the liquidity gate) and the Tokyo series are shorter than one 2,520-bar
window, so none reaches the windowed scan or the trading pools. A further 4,173
cached US files hold no price and contribute nothing.
Other sources the project holds (yfinance, Binance, Interactive Brokers) do not enter discovery. US pairs are gated on point-in-time S&P 500 membership (2,084 membership
spells; 26,067 series resolved to CRSP PERMNOs) and every pair on rolling dollar volume of at least $25M. The US series run
from 1925-12-31 and the international ones from 1983-12-30 (median start 1994 and 1999); no series has data after 2025-12-31 (most delisted series end earlier). Data from 2026-01-01 (daily) and 2026-10-21 (intraday) are sealed: no live cache holds a sealed row, writers
route such rows to a vault, and the analysis drops anything past the seal.

Price data are cleaned under rules fixed in code and tested: gaps of more than five consecutive missing bars are masked,
not filled, in every correlation and cointegration calculation; Compustat Global prices are converted from quotation
units to per-share prices, and any one-day move above 5x that remains in a total-return series splits it into separate
segments; trades
spanning a multi-day price hole are excluded as unexecutable; securities are identified through content-verified PERMNO maps rather than ticker labels. The
defects found and fixed along the way, and their effect on earlier results, are listed in one changelog table
(Appendix F).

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
and are random walks otherwise. Ten independent seeds give 1,760 planted relationships, each scored separately on the
two pool definitions. The seeds ran in two batches of five on different code states (Appendix D). The batches show no
significant difference after adjustment (the largest, international false share 0.36 vs 0.53, has p = 0.05 before and
about 0.15 after adjusting for the three arms compared; five seeds a side give the comparison little power), and the
code differences that can change a selection act on the pool stage, which does not enter the false share; recovery is
similar in the two batches (half-life 5: 92 of 92 and 98 of 98 tested; 60 days: 21 and 27 of 160). All ten are pooled.

The screen sees fast, persistent relationships and little else. Once a fast persistent pair passes the correlation
prefilter it is found essentially every time (half-life 5 days: 190 of 190; 20 days: 264 of 265 in the k1 pool);
counting the prefilter, 59% and 83% are found, with the losses at the prefilter and concentrated on the wider spreads.
Slow relationships are below detection: 15% at a 60-day half-life and under 1% (2 of 320) at 120 days. A rough analytic check suggests why: a
2,520-day Engle-Granger test at a cutoff near 2e-5 needs a statistic around -5.5, while the expected statistic for a
60-day half-life is nearer -3.8 (a direct power simulation at this window and cutoff has not been run). We read this as
a power limit of the window and the multiple-testing cutoff, not a coding defect. Episodic relationships -- the kind a rolling
screen is meant to catch -- are almost never found: 4 of 480, three 5-year episodes and one 3-year episode, none of the
2-year ones.

The same placebo measures how much of what the screen reports on real data could be false. Comparing the placebo's
tail rate with the real screen's, the estimated false share of real windows passing the cutoff is 0.45 (95% interval
0.34-0.55 across ten seeds) for international pairs, 0.18 (0.07-0.29) for pairs with one leg in each market, and 0.55
(0.36-0.74) for US pairs under the liquidity and index gates. In all three arms the placebo rejects less often than the
real screen on average (each interval lies below one; one-sample p < 0.001 in every arm). The US estimate is the highest
but is not distinguishable from the international one (paired across seeds, p = 0.24). One of the ten US seeds reaches
the real US tail rate (4.96e-4 against a seed range of 0.68-5.24e-4); no international or mixed seed does, but with ten
seeds no arm can reach a Monte Carlo p below 1/11 = 0.09, so this rank difference does not separate the arms. The
estimate counts windows, not pairs, and its interval covers seed-to-seed variation only, not the sampling noise of the
real count (356 US windows at the cutoff). Two biases act in opposite directions and their net is unknown: the estimate treats every real
window as null, which overstates the false share; the placebo carries less volatility clustering than real data and
about half the real spreads' short-run negative autocorrelation, both of which raise rejection rates under the null, so
the placebo's tail rate -- and with it the false share -- may be understated. Doubling the seeds from five to ten
narrowed the US interval from 0.23-0.97 to 0.36-0.74 and moved the international estimate from 0.36 to 0.45: the
five-seed reading that the US discoveries could not be told from the placebo does not hold with ten, and nor does a
contrast between US and international pairs.

### 3.3 A correlation-matched null for the test itself

The placebo calibrates the whole pipeline; a narrower question is whether the Engle-Granger test, applied to pairs that
already passed the correlation prefilter, rejects more often on real data than on correlated pairs with no long-run tie
[C-013]. This check runs on the descriptive full-sample ten-year screen, not the rolling one of Section 3.1. On a
uniform sample of 298 of that screen's correlation-prefiltered candidates, a joint block bootstrap of each pair's returns --
which keeps their correlation and destroys any cointegration -- gives the test a size of 3.15% (2.35-4.09) at nominal
5%. On real data the screen rejects 5.71% of 66,718 candidate pairs, 1.4 to 2.4 times the null. The excess sits entirely
between p = 0.01 and 0.05; below 0.01 the real rate equals the null's. True fast relationships would put most of their
rejections below 0.01 (75-95% at half-lives of 10-40 days in the same experiment), so this mild excess looks more like
slow ties or a residual mis-calibration of the null than like a hidden set of tradable pairs. The excess is also
sensitive to the null: an independent reviewer's sign-flip null that keeps each pair's volatility path gives a size of
4.09% (3.09-5.17), an excess of only 1.1 to 1.85 times (reviewer's computation, not yet reproduced by us), and the
bootstrap keeps about three quarters of the real spreads' lag-1 autocorrelation. No null draw reaches below p = 0.001,
so this says nothing about the far tail where the screen's actual cutoff lies.

### 3.4 A positive control: share classes

A screen that finds almost nothing raises the objection that the test is broken. For the screen itself the answer is the
placebo: it finds 190 of 190 planted 5-day relationships that reach the test. The share-class control asks a narrower
question -- whether the underlying stationarity test, in a simpler yearly form, detects pairs whose cash-flow claims are
identical by contract. It
does not validate the screen as run: the screen excludes same-company pairs and tests ten-year windows at a far stricter
cutoff. The cleanest pairs for this purpose are two share classes of one company with the same claim on dividends and liquidation, the
calibration group Farago & Hjalmarsson (2019) used for the same reason. We pre-registered a yearly version of the test
(slope fixed at one, Benjamini-Hochberg within each year, a placebo Monte Carlo null of the identical procedure) before
computing any real statistic [C-011]. On the 12 liquid same-claim pairs of 2000-2024 (92 testable pair-years), it
confirms 26 pair-years; 199 placebo rebuilds give a median of 3 and a maximum of 8 (Monte Carlo p = 0.005), and a harsher
parametric null matched to the real spreads' autocorrelation and fat-tailed volatility clustering gives a maximum of
12-14. The yearly test can see a tight tie.

The control also shows the limits. Berkshire Hathaway's two classes supply 14 of the 26 (the other eleven pairs 12 of
69, against about one expected by chance). With a lag rule that holds its size better, the count falls to 5 (p = 0.04).
And 72% of these contractually tied pair-years are not confirmed within a year: the test's power is 0.91 for a 5-day
half-life and 0.16 for 20 days. A one-year non-rejection says little, and a long-window screen at a strict cutoff sees
only the fastest, most persistent ties -- which is what the placebo showed.

We then ran the same 12 pairs through the screen itself -- its own ten-year windows, two-direction test and real
cutoff, with only the same-company rule switched off -- after writing down the expected result [C-014]. The
expectation failed. Nine pairs have at least one ten-year window; the screen confirms two of them (Berkshire Hathaway in
5 of its 20 windows, Liberty Broadband in 1 of 2), and with its liquidity and index-membership gates applied, as it
actually runs, none of the four pairs that remain testable. The rerun reproduces exactly the seven windows of these pairs
that the real screen tested. The non-confirmations are not data errors: the classes' relative prices make year-long
excursions of 2 to 30% (voting premia move; Berkshire's conversion right bounds only one side), and the screen confirms
a relationship only when its spread stays tight for a decade. Whether that counts as missing a tie depends on the
definition of a tie; what it shows is that the screen's notion of a relationship is narrower than "two securities with
the same cash-flow claim".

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
overfitting (CSCV, 16 blocks; Bailey, Borwein, Lopez de Prado and Zhu 2017) is below 0.20. Anything less is reported as
"no robust signal". Two departures from the textbook deflated Sharpe ratio are disclosed: it uses the selected
configuration's development Sharpe from daily P&L without the capital limit (selection uses the capital-limited
score), and the variance of Sharpe ratios across trials is taken over one pool's 216
configurations while N = 432.

Two properties of the registered pool rule (a pair enters once it has k rejected windows at some month-end and is never
removed) also qualify the test. The pool forms in a burst: 474 of the 759 k1 pairs of the first point-in-time pool
became eligible in 2018, when new windows loosened the as-of cutoff, so the 50/50 and 60/40 splits are developed on
about 120-170 earlier pairs. And pairs stay after they stop being confirmed -- under the final family 338 of those 759
have no rejected window -- so with about 260 monthly looks the pool's false discovery rate is not 5%. Both dilute the
pool; the verdict reads "no signal under this pool rule".

All evaluation ends on 2025-12-31. Data from 2026-01-01 onward are sealed at the data layer -- no live cache holds a
sealed row, and the search drops any trade that touches one -- and are kept for a later confirmatory test, pre-registered before this paper was sent
(`docs/PREREGISTRATION_SEALED_TEST_2026-12-02.md`: one configuration per pool selected on all development data, a
descriptive look at T = 1 year and a single pass/fail test at T = 3 years). The holdouts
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
half-life estimator; measured per k1 trade taken, the half-life at entry fell from 117 to 30 days, about fourfold. The registered maximum-holding
multipliers were deliberately not re-sized, so most trades now end at the time stop (k1: 62% of exits, up from 27%).
The result therefore holds for the registered grid; a grid re-sized to the corrected half-lives would be a new,
separately registered family and has not been tested. Second, this was not a single look. The same grid has been run
at least seven times as defects were found and fixed, each time with earlier outcomes known; every pass reached the same
verdict, and the deflated Sharpe ratio counts the 432 trials of one pass, not all passes.

### 4.3 Sensitivity

Re-deciding pool membership monthly rather than holding a pair from its entry date (Amendment 6) does not change the
verdict. Re-run on the current code and pools (797 and 69 pairs, 2026-12-13), 0 of 8 cells pass; every deflated
Sharpe ratio is at most 0.08 at the 432 trials of one pass and at most 0.04 at a conservative 2,592 [C-006]. The rule
removes about a quarter (k1) to a third (k2) of trades but shows no consistent direction: 37.1% of its 1,728 trials end
positive in the holdout against 38.3% for the primary arm, with cell-level differences from -30 to +18 points of
opposite sign. Its dev-selected k1 configurations at splits 0.7 and 0.8 do better than the primary arm's (holdout
Sharpe +0.35 and +0.40 against -0.21 and +0.02; at 0.8 the probability of backtest overfitting is 0.005), but fail on
the deflated Sharpe ratio. An earlier run on older code and pools (759 and 64 pairs, before the last three defect
fixes) had suggested the monthly rule helped (67.5% positive against 58.3% for the primary arm then); that reading did
not survive the re-run and is withdrawn.

**By discovery arm and before costs (descriptive, chosen after the result was known) [C-015].** Splitting the same
holdout trades by arm, the US-US pairs -- the arm with the highest estimated false share (Section 3.2) -- lose before
costs in 7 of 8 pool-by-split cells (median Sharpe over the 216 configurations -0.48 to +0.02) and in every cell after
costs. Over all configurations, international pairs gain before costs (median +0.04 to +0.16) and lose after (-0.08 to
-0.24), and mixed US-international pairs gain after costs in every cell (median +0.07 to +0.35). On the configurations
the development rule selects, the picture changes: mixed pairs are positive in 5 of 8 cells, international in 5 and
US-US in 1, and international pairs beat mixed ones in 6 of 8 and stay positive after costs in 3 of 4 k1 cells. Only
the US-US loss holds on both bases. The mixed gain is a result about a handful of pairs: without its top five pairs the
k1 mixed arm loses $25 per trade, and k2 without its top three loses $97, and the same pairs lead both pools, so the
cells are not independent. An obvious mechanical explanation is that a mixed pair sets a US close against a
home-market close taken hours earlier, and stale-price gaps mean-revert in a way no trader could capture at those
prices. We tested it by re-pricing every trade with each leg at its next traded close. The delay cost the mixed pairs
about what it cost the synchronous US-US pairs (difference +$1.5 +- $7.3 per trade in k1, standard error clustered by
pair, over the whole pre-seal period), so the artifact is not the main source of the gain, although one worth up to
about a quarter of it is not ruled out [C-015]. On the holdouts, k1's mixed gain after costs falls to about zero at the
two later splits under the delay; k2's is essentially unchanged. The pairs that carry the gain have European legs,
which close about four and a half hours before New York. None of this is evidence of an edge in any arm: the split is
post hoc, and a few pairs' P&L can reflect each company's own history rather than a property of mixed pairs.

## 5. Edge accounting

Earlier versions of this project reported profitable pairs. The earliest, on a different data source (yfinance, mostly
hourly bars) and 23-26 pairs, reported an out-of-sample Sharpe ratio of about 5.2; that pipeline is not reconstructed
here, and this section does not explain that figure. In the
current daily pipeline three errors were found: pairs selected with full-history information (S), P&L measured in
spread units under a drifting hedge rather than in dollars at the entry hedge (P), and trades kept across multi-day
price holes that could not have been executed (X). One of them is known to have created an apparent edge: in an
intermediate pass of the strategy test (Amendment 4), the second pool's near-universal positive holdouts came mostly from
one international pair, one of whose trades was carried through an 810-day hole in its prices and booked a gain of more
than twice its notional; without the top five pairs the share of positive configurations fell from 84% to 1% (80/20
split).

To measure how S, P and X move results on the current pools, we run all 2 x 2 x 2 combinations of old and corrected
choices with one production configuration, and attribute the change in Sharpe ratio to each factor with Shapley values
and a joint stationary block bootstrap (design registered before the first run: docs/EDGE_ACCOUNTING_DESIGN_2026-10-25.md).
That configuration is the backtester's default, not one of the registered grid's: it does not cap entries at the stop
level, so it is not the rule tested in Section 4.

In the common era 2005-2025, every one of the eight combinations loses money under this configuration, in both pools
[C-009]:

| pool | all old | P corrected only | S corrected only | all corrected |
|---|---|---|---|---|
| k1 | -3.37 | -0.98 | -2.66 | -0.22 |
| k2 | -0.88 | -0.44 | -0.97 | -0.12 |

(equal-notional daily Sharpe.) Correcting X changes no cell: by the time of this run the series had already been split
at their holes, so almost no trade in this era spans one. The factorial therefore cannot estimate X's effect; the
Amendment 4 episode above is the evidence on it. Correcting the P&L basis moves the loss toward zero the most (Shapley
value 2.42, 95% interval [1.75, 3.11] in k1; 0.65 [0.17, 1.13] in k2); correcting selection adds 0.74 [0.34, 1.12] in
k1 and an amount indistinguishable from zero in k2. Under this configuration, S and P made a losing book look worse, not
better. A capital-constrained replay of the corrected point-in-time book gives Sharpe ratios of -0.27 (k1) and -0.07
(k2).

Three caveats go with these numbers. The production configuration is dominated by stop-outs: 78-81% of trades in every
cell exit at the stop, with a median hold of one bar, because entries are not capped and most start at or beyond the
stop level (72% of the corrected k1 book's entries). These trades set the sign of every cell, and the selection factor
partly measures how many of them each selection rule produces. A book dominated by immediate stop-outs is a poor
instrument for detecting an edge, so this section shows how the errors moved this configuration's results, not that
the pairs carry no edge. On this configuration's trades the corrected half-life is about half as long as the old
one (the fourfold figure in Section 4.2 is for the grid's trades), and the configuration's time stop, set at twice the half-life, was not re-sized; much of the larger loss relative
to the previous run comes from winners cut short by that stop, not from the corrected estimate itself. And a failed
half-life estimate now blocks entry, removing about one trade in seven, mostly at extreme deviations.

**Capped-entry arm.** Because the stop-outs set the sign of every cell, we re-ran the same factorial with entries capped
at the stop level, as in the registered grid (entry between 3.0 and the 3.5 stop; every capped entry is inside it)
[C-009]. The cap removes most of the artefact: stop exits fall from 80% to 38% of trades in k1 (76% to 33% in k2), and the
median hold rises from one bar to 34 (41). In the common era the all-corrected cell is +0.06 in k1 (95% block-bootstrap
interval -0.51 to 0.61) and -0.09 in k2 (-0.57 to 0.30), against -1.99 and -0.46 with all three errors in place, and
every other cell loses. One cell above zero means the "every cell loses" reading above does not carry over to the
capped rule, but that cell's sign is fragile: it depends on one pair and on 49 positions closed when their pair's data ended
(31 of them on 2025-12-31, the last day before the seal); without either it is +0.02 or less, and without the three best pairs it is -0.07. In k1
the P&L basis again moves results the most (Shapley value 1.46 [0.82, 2.07]; selection 0.59 [0.26, 0.90]; the interval
for the difference, 0.20 to 1.59, excludes zero), though about 40% less than without the cap (2.42), so part of its
uncapped effect came from the stop-out trades. In k2 neither factor's effect is distinguishable from zero under the
cap (P 0.32 [-0.19, 0.80]; S 0.04 [-0.27, 0.33]). The cap also changes which trades exist (2,300 point-in-time k1
trades against 7,100 uncapped), so the selection factor here compares the two selection rules under a different trading
rule, not the same quantity as above. A capital-constrained replay of the corrected point-in-time book gives -0.08 to
-0.04 in k1 (the two figures differ by one early trade offered, which changes 43 later entries) and -0.09 in k2 (192 of
228 trades taken). With the stop-out artefact removed, correcting the errors brings the book to about zero, not to a
profit.

## 6. Claims that did not survive

Earlier drafts of this work made claims that later checks did not support. We list them because a reader who saw the
earlier versions should know which statements are withdrawn and why.

- **Discoveries cluster in crises.** On the point-in-time chain (281,806 pairs), the share of pairs confirmed in crisis
  windows was significant when each pair counted once (p = 0.038) but not when weighted by the windows actually tested
  (p = 0.124). Against a calm-only comparison group the crisis difference is +0.01 percentage points (95% interval
  -0.15 to +0.34) over six years -- uninformative. A related "relationships reappear across regimes" metric counted only
  different-regime windows; its symmetric version is +1.1 points (-2.8 to +4.6). Withdrawn.
- **In 70% of pairs one leg leads.** A vector error-correction reading that one leg does the adjusting in 70% of pairs
  depended on which symbol was listed first; rebuilt on the point-in-time pool with the gap rule applied, it gives 284
  versus 229 of 759 pairs, not a stable majority. Withdrawn.
- **Selection carries signal for US pairs but not international ones.** The end-to-end placebo (Section 3.2) shows no
  such split: in every arm the real screen rejects more often than the placebo on average, and the US arm's estimated
  false share (0.55) is not distinguishable from the international one (0.45). (With five seeds we had read the reverse;
  ten seeds do not support that either.)
- **The screen finds barely more pairs than chance.** The first correlation-matched null (size 4.67%) supported this; the
  corrected null (Section 3.3, size 3.15%) shows a mild test-level excess instead, located away from the cutoff the screen
  uses. The count of 192 (later 40) "confirmed" full-sample pairs it was compared with included same-company pairs and
  is not a count of distinct relationships.

## 7. Limitations

**Survivorship.** The US universe is gated on point-in-time S&P 500 membership, but our data have no point-in-time
S&P 400/600 constituents, and pairs whose legs are still S&P 500 members confirm more often (year-stratified
Mantel-Haenszel odds ratio 1.60, 95% interval 1.27-2.01). The direction of the bias is toward more discoveries among
survivors.

**Multiple looks, and which errors get found.** The strategy grid was run at least seven times as defects were fixed,
each time with earlier outcomes known. Every pass gave the same verdict, but the deflated Sharpe ratio counts one pass's
432 trials. For a null result the larger risk runs the other way from overfitting: two of the defects (trades across price holes;
pool membership set with whole-history information) were found because results looked too good, so errors that inflate returns were hunted harder than errors that deflate
them, and the last fix left a holding limit that biases against an edge (Section 4.2). The sealed 2026+ data are the
only period no pass has seen, but about one year of daily data cannot tell a Sharpe ratio near zero from a modest
positive one; it can refute a large edge, not confirm a null.

**Costs.** Every headline Sharpe is after $0.005 per share plus 5 bps per side; the only gross-of-cost results are the
post hoc by-arm split (Section 4.3), so for the registered test "no edge" and "an edge smaller than these costs" are not
separated. Borrow costs and short-sale constraints are not modelled; the non-synchronous closes of international legs
are tested only post hoc, by the one-day-delayed re-pricing of Section 4.3, and not in the registered test.

**Placebo realism.** Both nulls preserve correlation and market-wide volatility states, but neither reproduces all of
the real spreads' short-run structure: the end-to-end placebo carries about half of their negative lag-1
autocorrelation and less volatility clustering, and the correlation-matched bootstrap about three quarters of the
autocorrelation. Both raise rejection rates on real data under the null, so the placebo's tail rates may be low (the
false-share estimate also treats every real window as null, which pushes the other way; Section 3.2) and the positive
control's margin smaller than the placebo suggests (it survives a harsher parametric null).

**What the strategy test covers.** One production configuration underlies the edge accounting; it is not one of the
registered grid's and is dominated by immediate stop-outs. A second run caps its entries at the stop (Section 5), which
removes most of the stop-outs but still tests only that one configuration. The registered grid's time stops were not re-sized after the
half-life estimator was corrected. Trading results by US, international and mixed pairs are reported only post hoc
(Section 4.3), and "US" there means a CRSP-listed security, which includes foreign companies' US listings. A different
trading rule on the same pairs is not ruled out by these results; what is ruled out is that the pairs selected this way
carry an edge that the registered rules can harvest.

**The registered selection rule in sparse folds.** A development fold is scored by the Sharpe ratio of its daily P&L.
When a configuration's P&L in a fold falls on a single exit day, that Sharpe is sign(x)·√(252/n) for a fold of n days,
whatever the trade's size, so a fold with one winning trade can outscore a fold with many. Such values recur often in
k2, where few pairs trade (for example 0.608760 = √(252/680) is the fold score in 208 of the Amendment 6 arm's fold
cells), and the selected k2 configuration at split 0.5 has two such folds from 10 development trades. The registered
tie-break (fewer trades) then favours the least-tested configuration. This does not change the verdict -- no cell
passes -- but the early k2 selections say little about the configurations chosen. The rule was registered before any result and is reported as run, not repaired.

**Data.** Licensed academic data only (WRDS CRSP and Compustat Global); the screen does not use the project's free
sources. All series are total return; the international ones depend on the vendor's total-return factor, checked on
real dividends for a sample of issuers, not for all 15,887. Results are computed on one machine's
cache, documented file by file.

**AI-assisted development.** The code and analysis were written with an AI coding assistant, which also ran the
analyses. Under a maker-is-not-checker rule, each headline result was given to a separate AI review agent instructed to
break it, and the assistant re-derived the reviewer's findings before a claim was registered; where a reviewer's
computation was not reproduced it is marked as such (Section 3.3). The author directed the research questions and
approved every methodological decision; the arithmetic was checked by AI agents, not by hand. Several reviews changed
the claims (Sections 3.2-3.4, 5, 6); the review record is in the repository.

## Appendix C. Parameter registry

Every numeric constant in the configuration and the research modules is listed in `docs/PARAMETER_REGISTRY.csv` with
its value, a category, the reason, the evidence, and whether it was set after seeing a result it affects. A test
(`debug/_verify_parameter_registry.py`) fails if a constant in the code is missing from the registry or has drifted
from it, and the number of constants with no recorded reason may only fall. On 2026-12-02 the registry held 396
constants: 33 definitions, 42 conventions, 6 forced by the data, 5 calibrated, 5 pre-registered, 24 engineering
(cannot change a result) and **281 with no recorded reason**. Three were set after seeing a result they affect and 11
are marked unknown.

The parameters that shape the screen are among those without a recorded reason, and we report that rather than
supply reasons after the fact:

| Parameter | Value | Registry status |
|---|---|---|
| Discovery window | 2,520 trading days | no recorded reason; one robustness arm shifts the window grid by a quarter, half and three quarters of a step |
| Window step | 252 trading days | no recorded reason |
| Correlation prefilter | 0.40 | no recorded reason; lowered from 0.60 after 0.60 removed every equity (outcome-informed); 0.40 not swept |
| Rolling dollar-volume gate | $25M | no recorded reason; a missing-volume arm treats unpriced volume as zero |
| Engle-Granger maximum lag | 10 (AIC) | no recorded reason |
| False discovery rate | 5% (Benjamini-Hochberg) | convention; a change to 1% on a wrong rationale was reverted (marked outcome-informed) |
| Costs | $0.005 per share + 5 bps per side | commission from the broker's fixed tier; slippage has no recorded reason |

The trading rules tested in Section 4 are not taken from this table: their grid, splits, criterion and costs were fixed
in the pre-registration and its amendments before each pass. The entry threshold in the production configuration
(z = 3.0) was chosen on outcome data and is used only in the edge accounting of Section 5, which reports it as such.

## Appendix D. Reproducibility

Every number in this paper comes from a script in the repository, run on one machine (CachyOS, Linux, Python 3.12.14;
exact package versions in `docs/repro/cachyos_venv_freeze_2026-12-02.txt`; numpy 2.4.6, pandas 3.0.3, statsmodels
0.14.6, scipy 1.17.1, pyarrow 24.0.0) from the WRDS cache described in Section 2. Each claim has an entry in
`docs/CLAIMS_REGISTRY.md` with its data, code commit, outputs, check script, review record and status; the table maps
the paper's sections to those entries. Scripts run from the repository root (`python research/<script>.py`); each has a
synthetic check in `debug/_verify_*.py` that runs the method on data with a known answer.

| Section | Claim | Command (CachyOS) | Code | Main output (`output/research/`) |
|---|---|---|---|---|
| 3.1 screen, pools | A7 chain | `wrds_deep_history_episodic_scan.py --d18 exclude`, then `episodic_pairs_adapter.py`, `build_comparison_arm_pairs.py`, `purity_pit_eligibility.py`, `clean_pool_identity_pairs.py` | fb8929e3 | `wrds_deep_history_episodic_scan_tier{1,2,3}_*.parquet`, `purity_pairs_pit_k{1,2}_clean.parquet` |
| 3.2 placebo | C-012 | `bash debug/_tmp_chain_e1_v2c_20261112.sh` (seeds 20261024-28); extension `bash debug/_tmp_chain_e1_v2c_ext_20261202.sh` (seeds 20261029-20261102) | 27dd8651c, 1fcb50e34, 8ac069709; extension abe04142 (20261029), 2367bf48 (20261030-31), a7ac51da (20261101-02) -- no discovery code differs between the three (`git diff --stat abe04142 a7ac51da -- '*.py' '*.sh'`: only the delay-check files and one lineage registration); pooled by `research/placebo_e1_pool_seeds.py --batch 20261024-20261028 20261029-20261102` (d92e6022) | `~/CAMARF_e1_runs/v2c_seed<seed>/_e1_score_*.parquet`; `placebo_e1_pooled_{seeds,summary,recovery,tests}.parquet` |
| 3.3 matched null | C-013 | `eg_null_correlation_matched_n14.py` | b91ac129 | `eg_null_correlation_matched_n14_1D_v2{,_summary}.parquet` |
| 3.4 share classes | C-011, C-014 | `p2_placebo_power.py --null-draws 199 --tests fixed_adf fixed_adf_schwert`; `p2_share_class_real.py`; `p2_screen.py` | 0abce740; 3db46911 | `p2_placebo_null_distribution.parquet`, `p2_real_{pairyears,summary}.parquet`, `p2_screen_{windows,pairs}.parquet` |
| 4 pre-registered test | C-006 (Amendment 8) | `strategy_search.py run`, then `eval` | b9e45ecc | `strategy_search/summary{,_hlbc}.parquet` |
| 4.3 monthly membership | C-006 (Amendment 6, re-run) | `bash debug/_tmp_chain_a6_rerun_20261213.sh` (`build_dynamic_pools.py`, `strategy_search.py run --fresh --arm dyn`, `eval --arm dyn --n-trials-combined 2592`) | 9e0bf473 | `strategy_search/{summary,all_trials}_dyn.parquet` |
| 4.3 by arm, gross | C-015 | `a8_by_arm_gross.py` (stops unless it reproduces the Amendment 8 summary) | 3b4d4e8a | `a8_by_arm_gross_{selected,all}.parquet` |
| 4.3 one-day delay | C-015 | `a8_delay_check.py` (stops unless it reproduces `a8_by_arm_gross_all`) | 79c8d37c | `a8_delay_check_{cells,trades}.parquet` |
| 4.3 delay: clustered SEs, top pairs | C-015 | `a8_delay_check_robustness.py` (reads `a8_delay_check_trades`) | 26eb2d1d | `a8_delay_check_robustness.parquet` |
| 5 edge accounting | C-009 | `edge_accounting.py pools`, `spreads`, `run`, `eval`; capped-entry arm `run --entry-cap`, `eval --entry-cap`, then `edge_accounting_cap_robustness.py` | fb8929e3 (53e2e459, df678e1b); cap arm code 296fe1ac, run 2026-12-07 at bbf0e4dc (`logs/edge_cap_eval_20261202.log`); robustness d92e6022 | `edge_accounting_{k,shapley_k,capsim_k}{1,2}{,_cap}.parquet`, `edge_accounting_cap_robustness.parquet` |
| 5 like for like | C-010 | `fullsample_gated_arm.py` | on the A7 outputs (fb8929e3) | `fullsample_gated_arm_{pairs,summary}.parquet` |
| 3.3 test size | C-008 | `eg_null_calibration_montecarlo.py --tf 1h 1M 15m --n-pairs 400`; `--tf 1D --n-pairs 400` | 2ec0c521 (1D: 7ae0f551) | `eg_null_calibration_montecarlo.parquet` |

**Seeds.** Placebo seeds 20261024-20261028 and the extension 20261029-20261102 were declared before they ran
(DECISIONS_2026-12-01 #8). The P2 null uses 199 declared draws. The strategy search's splits and embargo are in its
pre-registration (`docs/PREREGISTRATION_STRATEGY_SEARCH_2026-09-27.md` and amendments).

**Code changes between runs that are pooled.** The ten placebo seeds ran on several code states. Two changes were
shown not to alter a selection: the vectorized correlation prefilter recomputes any cell within 1e-9 of its threshold
on the CPU (C-012), and the 2026-12-02 Tier 2/3 scheduling change (shared membership cache, derived pool chunk size)
gives identical rows on synthetic data and on 5,000 real candidate pairs (`debug/_verify_rolling_eg_pool_speed.py`,
`debug/_realcheck_rolling_eg_speed_20261202.py`). Two changes between the batches do alter selection, at the pool stage
only: pool cleaning now fails closed (a pair whose identity check cannot run, or a leg with no company identifier, is
removed; 139d531b), and the placebo's US plants are given their own company identifiers so that rule does not remove
them (fa8a7abd). These act on the pools, and so on recovery and pool counts, not on the Tier-3 windows the false share
is computed from; recovery by batch is given in Section 3.2.

**Lineage.** Each pipeline stage records a seed -- a hash of its code, inputs, parameters and upstream seeds -- in
`output/lineage/` (`lineage.py`, `research/pipeline_stages.py`); a stage whose seed changed is stale and refuses to
reuse old outputs. A run stopped part-way resumes only from work stamped with the seed it would compute now.

**Data.** The WRDS-derived cache is licensed and not redistributed; the fetch scripts (`data_wrds.py`) and the cache's
file listing with fingerprints (`output/lineage/`) let a WRDS subscriber rebuild and verify it. The sealed 2026+ rows are
held apart (`seal.py`) and no result reads them.

## Appendix E. The share-class pre-registration and what followed it

**Before the result.** `docs/PREREGISTRATION_P2_SHARE_CLASS_2026-12-01.md` was committed (cb891c19) and pushed before
any real test statistic existed; until then real prices had entered only through coverage counts, the dollar-volume
gate that defines the family, and the placebo rebuild. It fixes:
- *Family.* At each year-end 1990-2024, two common-share classes of one company (same PERMCO), each listed for at least
  two years, declared same-claim from filings (fail-closed; tracking stocks and charter dividend differences excluded).
  The headline family also requires both legs to pass the $25M rolling dollar-volume gate: 12 pairs, 92 pair-years,
  2000-2024. An ungated family (89 pairs, 924 kept pair-years) is descriptive.
- *Test.* Year y's bars only (both legs on at least 80% of the year's calendar days, at least 30 bars), an ADF on the
  log total-return spread with the slope fixed at 1 and a constant, AIC lags, Benjamini-Hochberg at 5% across the year's
  testable pairs; a rejection in year y confirms the pair for year y + 1 only.
- *Null and criterion.* The identical procedure on 199 placebo rebuilds of the same legs (the Section 3.2 sampler,
  declared seeds). Success: Monte Carlo p < 0.05 for the gated family, i.e. at least 8 confirmed pair-years.
- *Disclosed in the text:* the lag rule (AIC over Schwert and t-statistic lags) was written after the placebo sizes of
  two arms were known -- placebo only, before any real statistic.

**The result** (C-011): 26 confirmed pair-years against a null median of 3 and maximum of 8, Monte Carlo p = 0.005
(the floor for 199 draws).

**After the result, labelled as such.** An amendment of 2026-12-01 did not change the test or the verdict; it fixed
what travels with every citation: (1) the placebo carries about half of the real spreads' negative lag-1
autocorrelation, and a harsher parametric null matched to it (MA(1), GARCH(1,1) with t4 errors, real yearly family
sizes) gives at most 12-14 confirmations, which 26 still clears; (2) the better-sized Schwert-lag arm confirms only 5
of 92 (p = 0.040); (3) one pair, Berkshire A/B, supplies 14 of the 26; (4) power is high only for fast relations (0.91 at
a 5-day half-life, 0.16 at 20 days), so 72% of same-claim pair-years are not confirmed within one year; (5) extreme
p-values are tail extrapolations and are not quoted.

**A second pre-registration** (`docs/PREREGISTRATION_P2_SCREEN_2026-12-02.md`, committed 389fedf9 before any p-value)
ran the same pairs through the discovery screen itself (Section 3.4, C-014).

## Appendix F. Defects that changed results

Every defect below was found, fixed with a test that fails on the old code and passes on the new, and followed by a
re-run where results depended on it; the full record (cause, test, effect) is in `docs/BUG_LOG.md` and
`docs/ERRATA.md`. Listed are those that touched the discovery chain or the strategy test reported here.

| Defect | What was wrong | Effect and fix |
|---|---|---|
| B2/B3 | Backtest P&L in spread units with a hedge ratio re-estimated every bar; costs in dollars | The hedge drift was all of the positive gross P&L on 2,062 real trades; dollar P&L is now the default everywhere |
| D13-D19 | Data identity: reused tickers assigned to the wrong holder (2,719 of 4,327 reused CRSP tickers), label collisions, local-currency international legs, price-only series | Fixed; discovery re-run |
| R1.2 | The liquidity gate multiplied international local-currency prices by volume against a dollar threshold (yen listings ~159x too liquid) | Fixed; prices converted to dollars |
| D112 | Candidate pairs were tested on windows before they first qualified as candidates (selection lookahead) | Causal candidacy date gates every window |
| D115 | Crashed Engle-Granger tests were dropped from the Benjamini-Hochberg count | Kept with p = 1, as in production |
| D116 | The second strategy pass reused the first pass's trade files built from the old pools | Output discarded; trade files keyed to the pool |
| D117 | Both label-to-PERMNO maps named the wrong security for some files (e.g. an ADR mapped to a reused ticker's old holder) | One content-verified map; 147 labels changed a gate decision, no confirmed pair touched; discovery re-run |
| D118 | International prices ignored quotation units: ~1000x one-day jumps in 698 of 15,094 series (136 of 680 Tier 3 confirmations) | Units applied at fetch; remaining > 5x moves split the series; discovery, pools and strategy test re-run (Amendment 4) |
| Seal | Nothing enforced the 2026 seal: the Amendment 4 evaluation used trades to 2026-08-11 | Seal enforced in writers and evaluation; re-run |
| D119 | A trade was booked across an 810-day hole in one leg's prices (+$21,958 per $10k), driving most of one pool's holdout gain | Such trades are excluded as unexecutable and counted (Amendment 5) |
| D120 | Pool membership used one significance cutoff over the whole history, so pool choice saw later data | Pools are the point-in-time-eligible set (Amendment 5) |
| D121 | Commission charged on split-adjusted share counts (about $6.9k per $10k leg for a 1931 trade) | Share counts at traded prices |
| D122 | The rolling dollar-volume series voided a year on one missing volume day; the gate then read volume a median 904 trading days old for international files | Gap-rule mean, dated lookup; discovery re-run (Amendment 7) |
| D123 | Every spread half-life was estimated on a spread whose hedge was re-fitted daily; a planted 5-day half-life read 107-815 days | Hedge held fixed per estimation window; strategy test re-run (Amendment 8); the registered time stops were not re-sized |
| D124 (open in part) | A pair whose leg has no company identifier passed the same-company rule | Fixed for the trading pools (fail-closed; pools unchanged); still open in one descriptive screen not used here |
| D125 (open) | The universe loader's log labelled its counts by price column, not by source | Reporting only; the counts in Section 2 are re-derived by source |

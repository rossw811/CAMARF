# Pre-registration — P2 share-class positive control (FINAL, 2026-12-01)

**Status: FINAL. Signed off by Ross 2026-12-01 ("I'll take your recommendations, continue working"), committed BEFORE any
real P2 test statistic was computed.** Supersedes docs/PREREGISTRATION_P2_SHARE_CLASS_DRAFT_2026-11-13.md (kept as
history). Up to this commit, real prices entered P2 only through coverage counts, the ADV gate (part of the family
definition) and the placebo rebuild (their reshuffled returns). Changes to anything below after the real run are
amendments, labelled as such, and never replace the result computed under this text.

## Question
Two share classes of one company with the same per-share claim on dividends and liquidation (stated in the charter or
filings) should have a stationary log-price difference. Does the yearly fixed-hedge test, with a family small enough
for one year of data to matter, confirm such pairs at a rate clearly above what the same procedure gives on pairs with
no long-run relation? This is a POSITIVE CONTROL of the testing pipeline, not a trading headline: if it cannot find
these, a null elsewhere says little; if it can, nulls elsewhere mean more.

## Family (fixed; research/p2_share_class_family.py, built by research/p2_placebo_power.families)
- At each Dec 31 T, 1990-2024: both securities common shares (CRSP SHRCD 10/11) on a name row covering T, same PERMCO,
  each first listed >= 2 years before T, each with a content-verified WRDS daily file (data_wrds.label_permno_map via
  permno_labels / leg_label; never full_us_market_label_map -- BUG of 2026-11-13).
- Kept only if declared same-claim from that year (research/p2_share_class_classification.csv, filings only,
  fail-closed; tracking stocks, charter dividend differences and unknowns excluded).
- Two families, never pooled, each with its own BH:
  - **Gated (headline):** both legs pass the discovery ADV gate on T (rolling_adv / adv_at >= Config.STATS.ADV_FILTER_USD,
    $25M nominal). After the 2026-11-30 install of the six by-PERMNO legs (Berkshire A etc.): **92 pair-years, 12 pairs,
    2000-2024** (2000s 17, 2010s 42, 2020s 33): CMCSA/CMCSK, DISCA/DISCK, FOXA/FOX, GOOG/GOOGL, HEI/HEI.A (PERMNO85945),
    LBRDA/LBRDK, LBTYA/LBTYK, LSXMA/LSXMK, BRK.A/BRK.B (PERMNO17778/83443), TFCFA/TFCF, UA/UAA, ZG/Z.
  - **Kept, ungated (descriptive power check):** no ADV gate. 924 kept pair-years (89 pairs) of 2,004 (228 pairs).
- Family facts re-derived by debug/_tmp_p2_family_rederive_20261130.py on CachyOS's cache (the old map reproduces the
  pre-install family exactly). Membership reads no price, return or test result.

## Test (fixed)
- Year y's bars only (common dates; both legs on >= 80% of the year's calendar days, >= 30 bars), log total-return
  prices, spread = log a - log b, ADF with a constant (slope fixed at 1; any constant price ratio is in the intercept).
- The year's calendar (for the 80% coverage rule) is the union of the dates of the gated and kept families' legs, in the
  real run and in every placebo draw alike (research/p2_placebo_power.null_distribution).
- Benjamini-Hochberg at 5% across the family's testable pairs in year y. A pair rejected in year y is CONFIRMED for
  year y + 1 only (decision date = last bar of y).
- **Lag rule: AIC (`fixed_adf`)**, chosen by the rule declared in the draft, on the new family's 5-seed placebo
  (research/p2_placebo_power.py, 2026-11-30; output/research/p2_placebo_power_{null,planted}.parquet on CachyOS):
  an arm qualifies if its gated pair-year rejection rate at p<0.05 is within 3 binomial SE of 0.05 (460 tests:
  SE 0.0102, band 0.0195-0.0805) -- AIC 0.063, Schwert 0.063, t-stat 0.070, all qualify; among qualifying arms the
  highest one_true power for whole-year 5-day plants -- AIC 0.911, t-stat 0.624, Schwert 0.293. **Disclosed:** the rule
  was written after the AIC and seed-1 Schwert placebo sizes were known (placebo only; no real P2 statistic existed).
- Not added: a heteroskedasticity-robust (wild-bootstrap) arm. The success test benchmarks against the same procedure
  on the placebo, so the over-rejection the placebo reproduces is in the null; what it does not reproduce is the
  volatility-clustering gap below (disclosed).

## Null benchmark and success criterion
- Statistic: C = number of confirmed pair-years in the gated family, 1990-2024 (and, descriptive, the same for the
  kept family).
- Null distribution: the IDENTICAL procedure (same family, years, coverage rule, AIC arm, BH per year) on S = 199
  placebo rebuilds of the family's legs (build()'s v2c sampler, seeds 20261024 + k, pinned file list), computed
  2026-11-30: output/research/p2_placebo_null_distribution.parquet (CachyOS). Gated AIC: median 3, 90th 5, 95th 6.1,
  99th 8, max 8 (92 testable). Each draw replicates the whole structure (pairs repeating across years, same-year
  clustering), so no independence assumption is needed.
- Monte Carlo p = (1 + #{draws with C_null >= C_real}) / (S + 1). **Success: p < 0.05 for the gated family, i.e.
  C_real >= 8** (p = 0.020 at 8; 0.055 at 7). Kept family, descriptive: p < 0.05 at C_real >= 19.
- Reported regardless: C_real, the null quantiles, per-seed counts, and the placebo power table for AIC (gated: 0.91 at
  a 5-day half-life, 0.16 at 20, ~0.03 at 60-120 -- only fast whole-year relations are reliably detectable in one
  year, so a "no" may mean "cannot see" rather than "not there").
- Caveat carried with the result: the placebo keeps market-level volatility clustering but less than real data
  (mean ACF of |r|, lags 1-20: v2b 0.165 vs real 0.190 on 150 US series; v2c not measured separately), and unit-root
  tests over-reject under volatility clustering, so the null distribution may be too narrow -- it favours a "yes".
  Stated next to any positive result.

## Reported regardless of outcome
Per pair-year: p-value, bars, confirmed y/n; per year: family size m and confirmations; per decade; per pair; the
Schwert and t-stat arms' results labelled as non-chosen comparison arms (Schwert has its own null: success-equivalent
C >= 5; t-stat has no null distribution -- reported descriptively only).

## Trading
**No trading leg** (Ross took the recommendation, 2026-12-01). P2 is a positive control of the test, not a strategy;
any trading leg is an amendment committed before any trading result exists.

## Known limits (disclosed)
- Size of the ADF on these nulls (2026-11-13, placebo + synthetic; debug/_tmp_p2_size_garch_check_20261113.py): the
  over-rejection comes mostly from volatility clustering with fat tails (GARCH t4, 252 bars: AIC 0.082, Schwert 0.055,
  t-stat 0.071) and less from the spreads' negative autocorrelation (MA -0.13: 0.061 / 0.047 / 0.060); both together
  0.085 / 0.065 / 0.072. AIC is oversized on the kept / ungated placebo families (0.081 / 0.078 at 5%); the benchmark
  is the same-arm placebo null, not the nominal level.
- Same-claim rows often rest on one year's charter, assumed for the pair's other years (noted per row).
- Unknowns cluster before 1996 (pre-EDGAR): the early family is thinner and larger-company-heavy. The gated family
  starts in 2000.
- The CRSP name snapshot ends 2024-12-31 (no 2025 family).
- Class-specific dividends make a total-return spread drift by the dividend difference; charter dividend differences are
  excluded, realised timing differences are not.
- Two legs of the original eight stay out for lack of data (PERMNO 12254: 16 valid bars; 33340: 0).
- Results are computed on CachyOS's cache only (the Surface cache differs, 2026-10-28).

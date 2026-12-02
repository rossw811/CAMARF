# Pre-registration: share-class pairs through the real screen (2026-12-02)

Committed before any p-value below exists. Ross approved the run on 2026-12-01 (decision list #3: "run the share
classes through the actual screen, same-company rule off"; the expected result committed first).

## Why
C-011 (P2) validates a yearly fixed-slope ADF, not the screen as run. The screen's only validation so far is planted
relationships in a placebo (C-012). This run asks whether the screen as run detects real, mechanically tied
relationships: same-claim share classes, which the production pools exclude by the same-company rule.

## Family
The 12 pairs of the P2 gated same-claim share-class family (docs/PREREGISTRATION_P2_SHARE_CLASS_2026-12-01.md; legs
via research/p2_share_class_real.family_legs): CMCSA/CMCSK, DISCA/DISCK, FOXA/FOX, GOOG/GOOGL, HEI/PERMNO85945,
LBRDA/LBRDK, LBTYA/LBTYK, LSXMA/LSXMK, PERMNO17778/PERMNO83443 (Berkshire A/B), TFCFA/TFCF, UA/UAA, ZG/Z.
Berkshire's legs were installed on 2026-11-30, after the A7 discovery, so the A7 screen never saw that pair.

## Procedure (the screen's own code; nothing re-implemented)
- Prices: `load_wrds_universe(d18_arm="exclude")` restricted to the 24 legs, `build_log_prices_and_returns`. Windows are
  cut from each pair's own both-finite dates, so restricting the frame to the legs does not change any window.
- Windows: `build_rolling_eg_tasks` (2,520 bars, step 252, both directions, `_eg_worker`, max lag
  Config.ANALYSIS.EG_MAX_LAG), p per window = production's two-direction rule (`_window_row` / `_combine_eg_directions`).
- Gates, primary arm = as run: rolling-ADV gate (`rolling_adv`, `adv_at`, Config.STATS.ADV_FILTER_USD) and the
  point-in-time S&P 500 membership gate (`load_membership_gate`). Secondary arm: gates off (test only).
- Same-company rule: off (that is the point). The correlation prefilter is reported per window (|corr| of returns over
  the window vs Config.UNIVERSE.MIN_PEARSON_CORR) but does not remove windows.
- Cutoff: the A7 Tier 3 BH cutoff, 2.0044e-5 (largest rejected p among 1,842,274 real windows; adding 12 pairs'
  windows to a family of 1.84 million changes it negligibly -- reported, not recomputed).
- A pair is **screen-confirmed** if at least one tested window has p <= the cutoff (k = 1), and k = 2 likewise.

## Expected result (written before running)
Power argument: at 2,520 bars the ADF t-statistic is about -13 at a 5-day half-life, -6.6 at 20 days, -3.8 at 60 days,
against about -5.5 needed at the cutoff. Share classes with a stable 1:1 tie and half-life under ~30 days should pass.
1. **Testable pairs:** pairs whose shared history is shorter than 2,520 bars get no window (expected: UA/UAA, FOXA/FOX,
   TFCFA/TFCF; possibly others). Reported, not counted against the screen.
2. **Primary prediction:** in the gates-off arm, at least two thirds of the testable pairs are screen-confirmed (k = 1),
   including Berkshire A/B in every tested window.
3. **Gates:** the membership gate will remove windows for pairs whose classes were not S&P 500 members at the window
   end (expected for HEI/PERMNO85945 and possibly others); the gated arm will confirm fewer pairs than the gates-off arm.

## Reading, fixed in advance
- Prediction 2 holds -> "the screen as run detects real tight ties when it can test them" (complements C-012's planted
  half-life-5 recovery).
- Fewer than half of the testable pairs confirmed with gates off -> the screen's cutoff misses real, mechanically tied
  relationships; stated in the paper as a limitation alongside C-012, whatever P2 showed.
- Between the two -> reported as is, with each pair's window p-values.
Descriptive; one run; no parameter changes after seeing results. Output: output/research/p2_screen_{windows,pairs}.parquet.

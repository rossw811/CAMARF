# Sealed confirmatory test -- pre-registration (FINAL, committed 2026-12-17; drafted 2026-12-02; both open choices decided by Ross 2026-12-03: (a), T = 3)

Finalized 2026-12-17 with no change to any rule: only this status line and the file name (was
`PREREGISTRATION_SEALED_TEST_DRAFT_2026-12-02.md`) changed since Ross's 2026-12-03 decisions (9dd2557c). The commit that
adds this line is the one the paper cites. Any later change is an amendment, logged here with its date and reason.

Decision list 2026-12-01 #7 (Ross: "go with the recommendation"): one page, committed before the paper is sent, so the
paper can cite the commit. Nothing in the sealed period has been read: daily rows from 2026-01-01 and intraday rows from
2026-10-21 sit in the vault, the live caches hold none (checked 2026-12-01: 0 sealed rows), and every evaluation drops
trades exiting on/after the seal (`strategy_search.seal_trades`).

## What is tested
The pre-registered strategy search as it stands after Amendment 8 (C-006), primary arm, both pools (k1, k2), unchanged:
same grid, costs ($0.005/share + 5 bps per side), dollar P&L, $100k fixed capital-sim, Amendment 8 code (b9e45ecc) or a
later commit that changes no rule (stated with the result).
- **Configuration (one per pool), DECIDED (Ross 2026-12-03): (a)** the configuration the registered development rule
  selects on ALL development data (fold scoring over entries to 2025-12-31) -- one selection, a new but mechanical use
  of the registered rule. Not chosen: (b) the four split-selected configurations of A8, reported separately (four looks).
- **Pairs:** the point-in-time pools as of the last development month-end (2025-12-31): pairs eligible by then; no pair
  added from sealed data; no re-discovery on sealed data.
- **Metric:** capital-sim Sharpe of the sealed-period trades (entries on/after 2026-01-01), annualized as in C-006.
- **Pass:** Sharpe > 0 and its one-sided 95% lower bound > 0 (SE = sqrt((1 + SR^2/2) / T), T in years), in either pool,
  with a Bonferroni split over the two pools (alpha 2.5% each).

## Power (stated before any data)
With T years, SE of the Sharpe at SR = 0 is about 1/sqrt(T). An observed Sharpe of 0 rejects a true Sharpe of at least
1.64 (T = 1), 1.16 (T = 2), 0.95 (T = 3), 0.74 (T = 5). Years needed for 80% power against 0: SR 2.0 -> 4.6, SR 1.0 ->
9.3, SR 0.5 -> 27.8. **The sealed test can refute a large edge; it cannot confirm the absence of a modest one.** A
non-rejection will be reported as "no evidence of an edge of at least X", never as "no edge".

## When it opens (number of looks fixed now)
- **Look 1, descriptive only (not a test):** once WRDS data covering 2026-12-31 are available, not before 2027-03-01.
  Reported with its power statement; no pass/fail.
- **Look 2, the confirmatory test:** once data cover 2028-12-31 (T = 3 years), not before 2029-03-01. The pass rule
  above applies once, at this look only. DECIDED (Ross 2026-12-03): T = 3 (rejects SR >= 0.95 at an observed 0).
- No other look at sealed returns. Data checks (row counts, date coverage) that read no returns are allowed.

## Disclosed in advance
- The registered time stops were not re-sized to the corrected half-lives (A8, C-006); the test runs the registered grid
  as is. A re-sized grid would be a new pre-registered family, not this test.
- The configuration and pools were fixed after seven-plus development passes with outcomes known; the sealed period is
  the first data none of them saw.
- Market-structure changes after 2025 (e.g. costs, short-sale rules) are part of what the test measures, not a defect.

# Decisions for Ross, 2026-11-13 -- real-data stage of the 2026-11-11 model tests

Context: nine model arms passed their synthetic tests and an independent review (Development.md 2026-11-11). None has
touched real data. Each needs a go on its comparison design before it runs (CLAUDE.md: new methodology -> buy-in; a
concept goes in as a comparison arm first). All designs are point-in-time; none feeds production code.
Recommended order: **A, then B**; C-E deferred until P2 and E1 are read.

## A. Stochastic-volatility nulls for the EG / ADF calibration (Heston; SABR as a second shape) -- RECOMMENDED FIRST
- Why now: today's P2 work showed volatility clustering with fat tails drives most of the unit-root tests' over-rejection
  (GARCH t4: AIC-ADF 8.2% at 5%), and E1's placebo keeps less clustering than real data (ACF |r| 0.165 vs 0.190). A
  null generator whose clustering is MATCHED to real data measures how anti-conservative the placebo is -- the open
  question behind E1 decision 3 (calibrated cutoff) and the P2 caveat.
- Design: pairs of independent Heston log-price paths (no relation by construction), vol-of-vol and mean reversion
  fitted per decile of real US series to match each decile's ACF of |r| (lags 1-20) and kurtosis -- moments only, no
  test statistic of real pairs is read. Run the discovery test (EG, 10-year windows) and P2's yearly fixed ADF on them;
  report the far-tail rate (p < 1e-4, 2e-5) and 5% size against nominal and against the v2c placebo's rates.
- Decision rule (declared): if matched-clustering tail rates exceed the placebo's by > 2x at the discovery cutoff, the
  placebo-calibrated cutoff (decision 3) must use the stochastic-vol null as its bound, not the placebo alone.
- Cost: CPU only, light per path; ~2-4 h CachyOS, can run beside E1 at low priority (no 46k-file loads).

## B. ARMA vs AR(1) half-lives on the A8 pool spreads
- Why: time stops and the half-life filter use the AR(1) half-life; spreads with an MA / measurement-noise component make
  AR(1) read persistence too SHORT (synthetic: latent hl 13.5 -> AR(1) 1.7, ARMA 12.1).
- Design: k2 (69) and k1 (797) pools, each pair's rolling formation windows exactly as production (hedge from before the
  window); per window AR(1) vs ARMA (BIC order) dominant-root half-life. Out-of-sample check: which predicts the NEXT
  window's realised decay (time for the spread's autocorrelation to fall below 0.5) with lower median absolute log error.
- Decision rule: descriptive unless ARMA's error is lower in >= 60% of pair-windows AND the median ratio is outside
  [0.8, 1.25]; then a time-stop arm on ARMA half-lives is proposed as a new pre-registered amendment (trials counted).
- Cost: light (spreads already on CachyOS).

## C. Nelson-Siegel curve factors (FRED Treasury, via macro.py) -- deferred
Level / slope / curvature from a FIXED maturity set available over the whole span (3m, 1y, 2y, 5y, 10y; 30y has a gap
2002-2006), fixed lambda 0.0609, row by row. Use: explanatory variable for regime labels and for co-movement breaks
(endogeneity rules: matched placebo pairs, stated conditioning). Wait until a study needs it.

## D. PCA vs AE vs VAE residual s-scores on the PIT universe -- deferred
A trading-signal comparison (Avellaneda-Lee style) = new trials; needs its own pre-registration, GPU-vs-CPU measured at
real size first (CLAUDE.md), and the synthetic gap (AE 0.655 vs PCA 0.692 s-score corr) says the nonlinear models must
earn their place. Not before P2.

## E. GAE: predict next year's pool pairs from this year's graph -- deferred
Synthetic stage showed no gain over common neighbours (0.947 vs 0.943). Only worth running if a richer graph (ownership,
board links) exists; otherwise expected to restate the baseline.

## Addendum to B (2026-11-13, before any B result exists)
The declared out-of-sample target "time for the spread's autocorrelation to fall below 0.5" is biased by the same
measurement noise that biases AR(1): noise scales every autocorrelation at lag >= 1 down by a constant c < 1, so the
crossing reads short and would favour AR(1). Replaced by the noise-robust realised decay: the smallest h >= 0 with
acf(1 + h) <= 0.5 * acf(1) (log-interpolated) on the next non-overlapping window's fixed-hedge spread (hedge as it stood
just before that window). For AR(1) + white noise this equals the latent half-life. Scope fixed now: k2 (all 69 pairs)
and a seeded random 80 of k1; windows are production's own (captured from SpreadModel.rolling_half_life_hedged during a
normal rebuild) that END in the trading era (at or after the pair's formation end); decision rule unchanged.

## Addendum 2026-11-16: E1 decision 3 decided (Ross: "ill take your recommendation")
A2 result (Development.md, commit 2ad21783): on a calibrated log-vol AR(1)-t null with no cointegration, EG oversize at
p < 2e-5 rises with |r| clustering (5-10x nominal in deciles 0-2, 300-390x in decile 9; pooled, deciles equally weighted,
75-85x), above the E1 placebo's measured US 11-18x. **Decision: the real-data placebo remains the calibration null for
E1; A2 is reported as (a) the mechanism -- volatility clustering, not cointegration, drives the strict-threshold
oversize -- and (b) a more pessimistic parametric bound, not a replacement.** Caveats carried with it: decile-equal
weighting, shared loading at its grid top (0.9), simulated corr(r) above the real pairs' (0.50 vs 0.44). An independent
adversarial review of the A2 result was approved and dispatched the same day; its outcome is appended below when done.

### Correction 2026-11-16 (same day, after the adversarial review) -- "pessimistic bound" WITHDRAWN
The review broke the stated basis. (1) A2 counted both EG directions as separate tests; the scan and the placebo keep
one p per pair-window = max(p_ab, p_ba) (wrds_deep_history_episodic_scan.py:1037). The per-direction rate is always >=
the max rate; on A2's own fitted nulls the ratio is ~2-3x and rises into the tail, so A2's 75-85x is ~25-28x on the
placebo's counting. (2) Real data's TOTAL rejection rate at 2e-5 (nulls plus any true relationships) is 20.2x nominal over
all 1,842,274 Tier-3 windows (744 windows; re-derived by me), 24.7x on the US-gated subset (reviewer). Weighted to the real
candidates' clustering mix (38% of candidate legs in A2's top decile vs 10% under equal weighting), A2 predicts MORE
rejections than the real data has in total -- its far tail is misspecified, so it gives no usable bound. (3) The placebo
range is 11-26x across three seeds (seed 3, 20261026: 377 / 720,025 = 26.2x), not 11-18x.
**Decision outcome unchanged, reason replaced:** the placebo stays E1's calibration null because it is built from the real
data; A2 is reported ONLY as a within-model mechanism demonstration (EG oversize at strict thresholds rises with vol
persistence / size; real rejected windows' legs also lean high-clustering: median acf_s 0.256 vs 0.189 for p > 0.2
windows, confounded). No A2 magnitude is cited as a bound. Shared-vs-independent: only decile 9 (775 vs 610, ~3 SE allowing
for direction correlation) survives; decile 4 is noise. Code: A2 now also reports max-of-directions (`pair_max`, verify
check 12 fails on the old code, 12/12 on the new); A2 has NOT been rerun.

## Addendum 2026-12-01: Ross took the open recommendations ("I'll take your recommendations, continue working")
1. **A2 is not rerun.** A meaningful rerun needs targets from the candidate population plus tail-dispersion
   calibration (a design change); A2 stays a within-model mechanism demonstration only.
2. **P2 pre-registration signed off and finalised** (docs/PREREGISTRATION_P2_SHARE_CLASS_2026-12-01.md), committed
   before any real P2 statistic: lag rule AIC (fixed_adf), chosen by the draft's declared rule on the new family's
   5-seed placebo (all three arms within 3 SE of 5% on the gated family; AIC most powerful at 5-day plants, 0.91);
   success = gated C_real >= 8 confirmed pair-years of 92 (Monte Carlo p < 0.05 against the 199-draw null).
3. **P2 has no trading leg** (positive control of the test, not a strategy; a trading leg would be an amendment
   committed before any trading result).
4. **No wild-bootstrap arm for P2** (the same-arm placebo null absorbs the over-rejection the placebo reproduces; the
   volatility-clustering gap stays a disclosed caveat).

### Amendment 2026-12-01 (after the real P2 run and its independent review: QUALIFY) -- presentation only
The pre-registered result stands (gated AIC C_real = 26 of 92, MC p = 0.005 against the v2c placebo null). The review
showed the placebo carries about half the real spreads' negative lag-1 autocorrelation (-0.106 vs -0.249, re-derived),
which the pre-registered caveat did not name. Every report of P2 therefore states: the p-value is against the v2c
placebo; a harsher parametric null matched to that autocorrelation and to t4-GARCH clustering gives max 12-14, which
26 still clears; Schwert lags give 5 of 92 (p = 0.040); BRK.A/B supplies 14 of the 26 (the other pairs 12 of 69 vs ~0.8
expected under the same-family null); 72% of same-claim pair-years are not confirmed within one year. Details:
Development.md "Session 2026-12-01".

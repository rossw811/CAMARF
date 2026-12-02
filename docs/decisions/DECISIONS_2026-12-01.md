# Decisions 2026-12-01 (Ross)

1. **Open recommendations taken** ("I'll take your recommendations, continue working"): A2 not rerun; P2 pre-registration
   finalised (AIC lag rule by the declared rule, no trading leg, no wild-bootstrap arm). Details:
   docs/decisions/DECISIONS_2026-11-13_model_real_data.md, Addendum 2026-12-01.
2. **Paper main claim -- power first** ("I'll take your recommendation", after the E1 v2c review, C-012). Replaces the
   10-25 one-sentence claim and the pending wording "selection carries signal for US pairs, not international" (E1 showed
   the reverse). The claim:
   > A point-in-time cointegration screen on a ~44,700-symbol universe can see only fast, persistent relationships: it
   > recovers nearly all of those, almost none that last 2-5 years, and none slower than about 60 days. Among US pairs, its
   > discoveries are not distinguishable from an end-to-end placebo, and under a sealed, pre-registered test the pairs it
   > selects show no robust edge.
   Structure: the calibration section (E1 end-to-end placebo, N14 correlation-matched null, P2 share-class positive
   control) leads, then the pre-registered test (C-006, A8: 0 of 8 cells) and edge accounting (C-009). Headline numbers:
   3 of 240 episodic relationships recovered (C-012), then 0 of 8 cells (C-006). Outline revised:
   docs/PAPER_OUTLINE_2026-10-25.md (revision 2026-12-01 at its top).
   **Wording correction (mine, same day, before any text used it):** "sealed, pre-registered test" overstated the test:
   the strategy search's holdouts are calendar splits of the development data (evaluation ends 2025-12-31,
   strategy_search.seal_trades); the 2026+ data are sealed and unused, kept for a later confirmatory test. Paper wording:
   "under a pre-registered, point-in-time test with calendar holdouts" (sealed period stated separately).
3. **CachyOS reboot deferred by Ross** (a few hours); the eigendecomposition GPU benchmark waits for it.
4. **Factual correction to the claim (mine, same day):** the screen's universe is 46,218 WRDS daily series (42,016 CRSP,
   total return; 4,202 Compustat Global, USD, split-adjusted price only) -- A7 discovery log
   output/research/_stdout_a7_discovery.log 2026-11-03 17:06:51 -- not the "~44,700-symbol" WRDS + yfinance + Binance
   universe; yfinance / Binance / IBKR do not enter discovery. Claim text in the outline and draft updated.
   **#4's breakdown is itself wrong -- corrected the same day (#5).**
5. **Second correction (mine, 2026-12-01 night, re-derived on CachyOS through the production loader,
   debug/_derive_universe_date_range_20261201.py -> output/research/universe_date_range_20261201.parquet):** the A7 log
   line's labels are wrong (BUG-D125). Its "42,016 total-return (CRSP)" counts every file with a close_total_return,
   including Compustat Global's trfd total-return series; its "4,202 split-only (Compustat Global)" are files without
   one: 4,173 US-ticker files with no price at all, 28 US and 1 Compustat Global with data. A7-era universe with price
   data: **41,993 series = 26,106 CRSP (from 1925-12-31) + 15,887 Compustat Global (total return via trfd, USD; from
   1983-12-30)**, all to 2025-12-31, 0 rows on/after 2026-01-01 (46,166 after dedupe minus 4,173 empty; the 6 files
   added since are the P2 legs of 2026-11-30). Compustat Global IS total return (trfd verified on real dividends,
   Development.md 28642) -- "split-adjusted price only" in #4, the draft s2/s7 and the outline was wrong. Paper text: "about
   42,000 series". The empty files cannot enter correlation (no bars); whether their NaN-only dates widen the shared
   calendar is not checked (BUG-D125, open).
6. **Claim focus (Ross, 2026-12-01 late):** of five drafted claim sentences, "i like 3 and 4 and i think those should
   be our focuses. but if we can tie #5 like you recommended even better." Focus = (3) the screen's measured blind spot
   (planted-relationship recovery, C-012 a-c) and (4) the false share of confirmations by market (C-012 d), tied to (5)
   the pre-registered trading null (C-006 A8). Consequences I flagged: (i) the US false share 0.60 [0.23, 0.97] becomes a
   headline number, so the additional E1 seeds move from "if the send date allows" to required before sending; (ii)
   trades by arm (decision list #2) becomes central -- international and mixed pairs show rejections above every placebo
   seed, so whether THEY trade better than US pairs is the test that ties (4) to (5); (iii) C-012's false share is a
   share of real WINDOWS at the cutoff, not of pairs -- wording must say so unless a pair-level share is derived.
   Final wording: Ross's.
7. **Third correction (mine, 2026-12-01 late) to #5's breakdown:** the "26,106 CRSP" counted every non-GVKEY label. By
   label type the A7-era 41,993 = 26,078 CRSP (20,441 ticker + 5,637 PERMNO labels) + 15,887 Compustat Global + 26 FX
   rates (FX_*, close only, 1971 .. 2025-02-07, no volume column) + 2 price-only Tokyo listings (7267.T, 8058.T, from
   2023-01-02, 783 bars). The "28 US and 1 Compustat Global with data" without total return were these 28 plus
   GVKEY335486_01W. #5's "all to 2025-12-31" is wrong: 2025-12-31 is the latest date (no sealed row); 28,627 series end
   earlier. The 28 reach only the full-sample Tier 1 screen (2,554 pairs with an FX leg, 7 confirmed, including reciprocal
   pairs such as FX_NZDUSD/FX_USDNZD; 903 Tokyo-leg pairs); 0 Tier 2 / Tier 3 windows and 0 pool pairs (checked on the A7
   files). Draft s2, outline and HANDOFF corrected.
8. **Send date and seed extension (Ross, 2026-12-02: "keep going, send date is next friday" = Friday 2026-12-11).**
   Five more E1 v2c seeds, declared here before any runs: 20261029, 20261030, 20261031, 20261101, 20261102; same
   pipeline (debug/_tmp_chain_e1_v2c_ext_20261202.sh), pooled with seeds 20261024-28 by the same estimator (mean of
   per-seed false shares; between-seed t interval, now 9 df; recovery pooled over plants). All ten are reported, whatever
   they show. Code differences from seeds 4-5 (8ac069709): the fail-closed pool rule (139d531b) and US plants given their
   own PERMCO in the placebo master copy (needed so that rule does not drop them); the chain stops if the rule removes any
   planted pair. The false share reads Tier 3 windows, so the pool rule cannot change it. Scope freeze until the send:
   only work the paper cites (decision list 2026-12-01 #1-#7).

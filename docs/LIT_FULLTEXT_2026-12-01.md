# Literature, full-text pass 2026-12-01 (one Sonnet web agent; extends docs/LIT_NOVELTY_2026-10-25.md)

Rule (Ross): no novelty sentence from abstracts. Below, READ = full text or full working paper actually read; the rest
is marked. Page numbers are not reliable for the working-paper versions; section / table labels are.

| Work | Read | What it does (facts used) | Bearing on our claims |
|---|---|---|---|
| Farago & Hjalmarsson (2019), "Stock Price Co-Movement and the Foundations of Pairs Trading", JFQA 54(2) 629-665, doi 10.1017/S0022109018000789 (SSRN 3114058) | working paper, full (Nasdaq-hosted PDF); JFQA version paywalled -- check for changes | Theory (Secs II-III): under pairwise cointegration with weakly correlated returns, pairs-trading Sharpe ratios would be implausibly large. Data (IV.A): Nasdaq Stockholm large caps 1995-2014, 8 A-B share-class pairs + 488 ordinary pairs; before-cost Sharpe 1-1.9 ordinary, A-B > 3x higher; 120 bp round trip wipes out almost all. IV.B: no formal cointegration tests ("fraught with difficulties"); VMA-restriction distance dC: ordinary pairs <= 0.31, A-B 0.5-0.8 (1 = cointegrated); conclude no ordinary pair is cointegrated. A-B pairs used as a **calibration group** | **Nearest prior.** Share-class pairs as a positive control is THEIR design -- P2 must cite it and cannot claim the idea. Our difference: a formal test with a pre-registered placebo Monte Carlo null and BH per year on a US family; detection power measured. Supports "ordinary pairs rarely cointegrated" |
| Clegg (2014), "On the Persistence of Cointegration in Pairs Trading", SSRN 2491201 | **NOT read** (SSRN 403); secondary only (CXO Advisory summary) | Per CXO: S&P 500 (2013 constituents), 2002-2012 daily; ~5.0% (ADF) / 5.3% (PP) / 6.0% of pairs cointegrated per year; ~4.9% / 4.5% / 7.2% persist to the next year; more in 2008-09 | Supports a near-null base rate -- cite only after reading the paper itself (library) |
| Rad, Low & Faff (2016), Quant. Finance 16(10) 1541-1558, doi 10.1080/14697688.2016.1164337 | full (author-hosted PDF) | CRSP 1962-2014, SHRCD 10/11, bottom size decile and < $1 dropped; 12-month formation / 6-month trading, monthly overlapping; selection = rank by SSD, keep the 20 lowest-SSD pairs that pass a two-step EG test (a distance-then-cointegration hybrid); costs as Do & Faff (2012); Table 3 monthly excess return before/after costs: distance 91/38 bp, cointegration 85/33, copula 43/5; fewer opportunities from 2009 | Main counter-evidence (positive after costs, pre-2009). Differences to state: SSD prefilter + loose EG (no FDR, no placebo), 20 pairs per period, no sealed holdout. Sub-period text (Fig. 8) not read in detail |
| Huck & Afawubo (2015), Applied Economics 47(6) 599-613, doi 10.1080/00036846.2014.975417 | **abstract only** (paywall; HAL copy blocked) | Abstract: S&P 500; distance method insignificant after risk and costs; cointegration "high, stable and robust" returns | Counter-evidence; universe, windows and multiple testing unchecked -- cite as "reports", not engaged in detail, until read |
| Chen, Chen, Chen & Li (2019), Management Science 65(1) 370-389, doi 10.1287/mnsc.2017.2825 | full (Tsinghua-hosted PDF) | NOT cointegration: each stock's 50 most-correlated peers over 60 months; signal = peer-portfolio return minus own return; VW D10-D1 1.40%/month (t 8.81), 3-factor alpha 1.23%; 1931-2007, lower but significant 2008-2015; largely short-term reversal + industry momentum | Different notion of "pair"; shows co-movement signals are not cointegration signals. Not a counterweight to our null |
| Kremers, Ericsson & Dolado (1992), OBES 54(3) "The Power of Cointegration Tests" | full | Monte Carlo T = 20, root 0.95: residual DF test power ~10% | Qualitative only (T tiny) |
| Krauss & Herrmann (2017), JRFM 10(1) 7 (power/size of cointegration tests, high-frequency) | ~80% (tables are images) | n = 510 1-min bars, 5%: AR(1) phi 0.95 (half-life ~13.5 bars) power PP 0.84 / ADF 0.64; mean-shift jumps (closest to a breaking relationship) cut power sharply (PP 0.65 -> 0.32) | Qualitative support that breaks / episodes kill power; numbers do not transfer (T, level) |
| Graziano (2026), arXiv 2609.35359 (PEP/KO case study) | HTML via a fetch summary (not verbatim) | frozen OOS parameters, deflated Sharpe over 901 candidates; EG p 0.033 in-sample -> 0.12 later; notes EG's limited power | One pair; no pre-registration, no pipeline placebo |
| Pandini (2026), "Stationary, But Not Profitable? A Critical Look at Pairs Trading" | full | train 2007-2017, frozen 2018-2025, EG vs Johansen; fragility in GLD/SLV etc. | No placebo, no FDR at scale, fixed (not sealed) holdout |

**Gaps (nothing read fills them):** no published EG/ADF power at T ~ 2,520 daily bars for half-lives 60-120 days at a
~2e-5 level, and none for rolling-window detection of 2-5-year episodic relationships. Pesavento (2004), Gregory &
Hansen (1996), Hjalmarsson & Osterholm (Fed IFDP 907) not read. Our own numbers (E1, C-012) are the evidence; a direct
power simulation at the screen's window and cutoff would back the "below detection" sentence (proposed, not built).

**Wording rules for the paper (supersede LIT_NOVELTY where they differ):**
1. End-to-end placebo of a discovery pipeline (E1) and a pre-registered sealed point-in-time test: "to our knowledge,
   not found in the sources checked" (two search rounds + this pass) -- not "new" outright.
2. Share-class positive control (P2): credited to Farago & Hjalmarsson (2019); our addition is a formal yearly test
   against a pre-registered placebo Monte Carlo null with measured power.
3. Clegg (2014) and Huck & Afawubo (2015): cite only for what the abstract / a named secondary source says, marked, until
   the full texts are read (Ross's library access).
4. Rad, Low & Faff (2016) is engaged as the main counter-evidence, with the design differences stated.

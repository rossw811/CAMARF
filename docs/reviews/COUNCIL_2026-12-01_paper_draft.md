# Council review, 2026-12-01: first full paper draft (docs/drafts/PAPER_DRAFT_2026-12-01.md)

Five lenses run together, blind to each other (Ross: "I approve, continue work"). Every lens found the draft's numbers
match the claims registry; the problems are in what the numbers are used to claim. "Re-derived" = checked by the
coordinating session against the source before acting; "reviewer only" = not yet checked.

## Converging findings (two or more lenses)

| # | Finding | Lenses | Status | Action |
|---|---|---|---|---|
| 1 | Abstract/§5 "none of the errors had hidden or created an edge" is wrong: X (trades across price holes) created the Amendment 4 k2 edge (one Compustat Global pair, +$21,958 per $10k through an 810-day hole; CLAIMS_REGISTRY.md:148-157); the factorial cannot see X (one trade per arm in its era, C-009 disclosure 2). README's 5.2 Sharpe came from an earlier yfinance intraday pipeline the factorial does not cover. | quant-PM, academic, MFE | re-derived | wording fixed (this commit) |
| 2 | §5 runs Config.BACKTEST defaults: ENTRY_ZSCORE_MAX None (config.py:778), entries past the 3.5 stop, 78-81% stop-outs, median hold 1 bar; the registered grid caps entry at the stop (research/strategy_search.py:76). §5 does not test the §4 rule and cannot carry "there is no edge to account for". | quant-PM, academic, MFE | re-derived | wording narrowed (this commit); re-run on a capped configuration = decision for Ross |
| 3 | "The test itself is not broken" (abstract) / §3.4: P2 validates a yearly fixed-slope ADF, not the 2,520-bar two-direction EG at ~2e-5, which excludes same-company pairs. The screen's own validation is the planted half-life-5 recovery (92/92). | quant-PM, academic | re-derived (draft l.73, l.120-127) | wording fixed; running share classes through the real screen = decision |
| 4 | US "indistinguishable from placebo" rests on 5 seeds; real US rate near the top of the seed range; real-run code version not confirmed (C-012 open item). | quant-PM, academic, MFE | re-derived (C-012) | "with five seeds" carried into abstract/intro; more seeds = decision |
| 5 | A8 time stops not re-sized; 7+ looks with outcomes known -- qualifiers only in the body. | quant-PM, academic, MFE | re-derived | carried into abstract |
| 6 | AI-disclosure paragraph overclaims: N14's harsher null (4.09% [3.09, 5.17], excess ~1.1-1.85x) is reviewer-only, not re-run (Development.md:31836; C-013 status); "the author's process" reads as Ross. | process, academic | re-derived | rewritten; §3.3 now carries the reviewer-only sensitivity |
| 7 | Dropped disclosures: DSR uses the unconstrained dev Sharpe and Var[SR] over 216 of N = 432; pool forms in a 2018 burst (474 of 759, splits 0.5/0.6 developed on ~120-170 pairs); pairs never removed, FDR not 5% (CLAIMS_REGISTRY.md:176-181). | quant-PM, academic | re-derived | added to §4.1 |

## Single-lens findings

- **Citations (academic):** PBO is Bailey, Borwein, Lopez de Prado & Zhu (2017), not B&LdP 2014 / HLZ; Rad-Low-Faff "shrink after 2009" goes beyond what was read ("fewer opportunities from 2009"); Huck & Afawubo omitted; no references list; no EG 1987 / BH 1995. Fixed except the references list (appendix work).
- **Internal consistency (academic):** half-life "fourfold" vs "about half": different trade sets (A8 grid trades at entry 116.6 -> 30.0 days, Development.md:30940; edge-accounting default book ~2.2x) -- re-derived, now named. §4.3 is on Amendment 5/6 code and pools -- labelled. §3.3 is the full-sample screen (C-013 l.441) -- labelled. §3.2 "upper bound" vs "may be higher" -- two opposite biases, net direction unknown -- reworded, §7 aligned. §2 l.60 "Compustat Global total-return series" contradicts l.52 -- I first "fixed" l.60; re-derivation then showed l.60 was
right and l.52 wrong (Compustat Global is trfd total return; the 4,202 "split-only" were mostly empty US files:
DECISIONS_2026-12-01 #5, BUG-D125). Both now say total return.
- **Bias asymmetry (quant-PM):** defects were found when results looked good (A3/A4 k2 holdouts -> BUG-D119/D120); BUG-D123's fix left a mis-sizing that biases against an edge. A null paper must disclose that hunting was outcome-triggered. Added to §7. An audit aimed at deflating errors = decision.
- **Sealed data cannot confirm a null (quant-PM, process):** ~1 year of daily data. Wording changed; a power calculation and an opening date/pre-registration for the sealed test = decision.
- **Costs (quant-PM):** no gross-of-cost cell reported; no borrow/short/non-synchronous-close model. Disclosed in §7; gross Sharpes = small run, decision.
- **By-arm trading (quant-PM):** §3 predicts §4's null for US pairs; trade results by arm never reported. Decision (post hoc, descriptive).
- **Code (code-quality):** R1 claim scripts record no input fingerprints (C-009, C-012 not re-runnable on the same inputs); R2 fail-open defaults (BUG-D124 asserted correct by debug/_verify_same_company_pairs.py:41; clean_pool keeps a pair whose leg fails to load; E1 scores a missing pool file as found = 0); R3 the old label map file still on disk and referenced by ~10 scripts; R4 tracked output/research/strategy_search/summary.parquet is a superseded early pass that looks better than the current result; R5 module-global path swaps. Not yet re-derived; decisions.
- **Process (process-meta):** Ross's approvals have become "I'll take your recommendation" on the headline claim itself; suggestion: Ross writes the one-sentence claim from the registry before reading the AI's. CLAUDE.md's "~44,700" universe statement contradicts the paper. PAPER.md/README.md contradict the draft (three different lead papers; old 5.2 Sharpe; regime/ML thesis). HANDOFF 7,293 lines. Scope freeze until the paper is sent. Sealed test has no opening date.
- **Presentation (MFE):** abstract overloaded and lacks a why-it-matters line; no figures (recovery vs half-life plot); README front door shows banners and a different finding.

## Verdicts
quant-PM: approve as a paper about detection, not as evidence the pairs have no edge. Academic: major revision (items 1-3
change the abstract). Process: not ready; gate is discipline. MFE: close; README is the blocker. Code: reproducibility
of C-009/C-012 depends on input manifests.

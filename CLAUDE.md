# CAMARF — Project Context for Claude Code

Read this first, every session. Full history, bug post-mortems, and design rationale live in
`DEVELOPMENT.md` (canonical project memory) — this file is orientation + non-negotiable rules
only. Current open items: `docs/HANDOFF.md`. Reproducibility numbers/data ranges: `PAPER.md`.

## What This Project Is

CAMARF (Cross-Asset Co-Movement Arbitrage Research Framework): institutional-grade statistical
arbitrage research. **Standing direction (confirmed 2026-09-01): use the full ~44,700-symbol
WRDS-merged universe (`universe_loader.load_full_universe()`) everywhere a script can, not the
smaller ~1,500-1,700-symbol S&P Composite 1500 / yfinance-only cache** (~44,700 is `load_full_universe`'s count; the
paper's pair discovery, `wrds_deep_history_episodic_scan.load_wrds_universe`, reads the WRDS cache only, by design
(rule 2): 41,993 daily series with prices at A7 = 26,078 CRSP + 15,887 Compustat Global + 26 FX + 2 Tokyo listings,
DECISIONS_2026-12-01 #7) — the S&P Composite 1500 is
this project's historical starting baseline (still `config.py`'s `UniverseConfig` default for
daily-fetch scoping), but the ~44,700-symbol pool (WRDS full US market + international GVKEY-
labeled listings + yfinance + IBKR intraday + Binance crypto) is the actual target scope for
research/discovery scripts — this is precisely what the 2026-08-24 universe-undercount bug fix
(5 `research/*.py` scripts silently reinventing their own universe loader instead of calling the
shared one) was about, and the standing rule going forward. Also spans crypto/forex/commodities/
futures/ETFs. Built by Ross, sole developer, partly to support MFE applications (Baruch, Berkeley,
Columbia) — the codebase is both the research project and the thesis.

**Thesis:** cross-asset co-movement exhibits regime-dependent, volatility-normalized arbitrage
structure, predictable at statistically significant rates via multiclass ML.

## Architecture Rules (non-negotiable)

1. **`data.py` fetches, `analysis.py` analyzes — never reversed.** `analysis.py` always calls
   `builder.build(connect=False)`, never touches IBKR/yfinance directly.
2. **WRDS has priority over yfinance and IBKR** (Ross, 2026-09-27). For daily-and-coarser data,
   WRDS/CRSP (Compustat Global for international) wins every symbol collision:
   `universe_loader.load_full_universe` merges WRDS last, and the episodic adapter builds spreads
   from CRSP `close_total_return`, the series discovery tests. yfinance fills only symbols WRDS
   doesn't cover (and is the daily *fetch* tool in `data.py`). Caveat, still open: the loader's
   `columns=["close"]` path reads WRDS *price-only* `close`, not total return (code review U4),
   and Compustat Global prices are converted to USD (`close_usd`, R1.1, fixed 2026-09-27; loaders prefer it).
   **IBKR deep history is off by default** (`include_ibkr=False`): it exists only for previously
   confirmed pairs' symbols, so using it in discovery makes data depth depend on earlier results.
   It may only be used as a separately labelled side arm on a symbol set declared in advance.
   `data_ibkr.py` stays a separate, manual fetch — never merge it into `data.py`'s path
   (DEVELOPMENT.md Sessions 5-7). IBKR has zero forex/commodity data.
3. **GapFlag governs all gap handling.** DATA_GAP (>5 consecutive missing bars) is masked to
   NaN via `_gap_aware_returns()`/`_clean_close()` — never forward-filled into a correlation or
   cointegration calc. `_clean_close()` returns `np.ndarray`, not `pd.Series` — wrap with
   `pd.Series(...)` before any pandas op (BUG-D51).
4. **No bandaid fixes, no menus of options.** Root-cause fix, single recommendation, verified
   against a reproducing test before it's presented as done — not three alternatives to choose
   from, not a fix that's merely documented as done.
5. **Production-ready, single-file output.** No fragmented artifacts needing manual assembly.
6. **Never silently correct away a known bias.** Kelly lookahead, in-sample stop comparison,
   survivorship (current-constituent-only universe), small-n filtering — always disclosed.
7. **Honest over impressive.** Never inflate a Sharpe/confidence/reliability number. Report
   contested findings honestly, both sides. Every headline claim needs its exact data range,
   universe snapshot, and params documented so an independent party could reproduce it.
8. **Document what was tried and reverted, not just what was kept**, in `DEVELOPMENT.md` — the
   full attempt, how it was verified, the real (not guessed) failure mode, why it was reverted.

## Known-Resolved Issues — do not re-suggest these fixes

- **Run scripts via `C:\Users\RossW\anaconda3\envs\trading\python.exe`, never bare `python`.**
  Base anaconda lacks yfinance and has a mismatched pyarrow (24.0.0 vs 19.0.0) — cross-version
  pyarrow reads misreport valid parquet as corrupted.
- **yfinance 0.2.66+ manages its own session** — never pass a custom `requests.Session()`.
- **yfinance period limits are fixed, don't reinvent:** 1m/3m→5d (3m is resampled from 1m, not
  fetched — Yahoo's 1m hard limit is 8 days), 2m→55d, 5m/15m/30m→60d, 1h/4h→730d, 1D/1M→max.
  Always key the day-count by the actual Yahoo interval requested, not the CAMARF timeframe
  label — a prior bug kept the wrong key and 7x-overshot the limit.
- **8h timeframe doesn't exist** — removed, no native yfinance interval, no analytical value.
- **4h is resampled from 1h with session-aligned bins**: `resample("4h", origin="start_day",
  offset="9h30min")`. Clock-aligned bins break on the 9:30–16:00 session. Filter gaps >8h
  (overnight/weekend) before computing the frequency-validation median.
- **S&P 400/600 Wikipedia scrapers are correct; failures are network flakiness**, not a parsing
  bug (verified via isolated standalone test). Don't re-investigate the parser — increase
  retry/delay if still flaky.
- **Never cache an empty constituent-fetch result** — only write on non-empty `fresh_tickers`.
- **Universe-size guard (`len(raw_assets) < 1000`) must stay** — caught a real silent-shrink
  incident once already.
- **Verify file edits actually landed** — grep for a unique string or diff after any edit;
  don't trust a tool call succeeded without a positive-content check.
- **CFTC COT dataset ID is `6dca-aqww`**, not `jun7-7nt5`. Contracts are matched by EXACT, chronological
  name lists in `macro.COTFeed.CONTRACTS` (CFTC renamed the E-mini contracts; a prefix match truncated
  Nasdaq history to 2022 — M13). Use `requests.get(url, params=dict)`, never hand-encode the URL.
- **`ibkr_supplement_reader.py`, not `data_ibkr.py`, for reads** — `analysis.py`/other consumers
  import the read-only reader (no `ib_insync` dependency), never `data_ibkr.py` directly.

## Environment

Surface, Snapdragon X Elite (ARM64), 12 cores, 16GB RAM, Windows 11. The `trading` conda env's
Python is x86-64 running under ARM emulation (Prism), not native ARM64 — a real, unquantified
performance cost on top of MKL not being tuned for this chip. 16GB RAM is adequate, not
generous — expect existing OOM guards to trip on `DataAligner`'s dense intraday reindex or the
full-universe correlation matrix on a lower-RAM machine.

Second machine: CachyOS, SSH key-auth as `rw`. **Prefer Tailscale first**: `rw@100.64.64.126`
(hostname `cachyos-x8664`) — installed 2026-08 as the durable fix after CachyOS's WiFi turned out to
have client isolation enabled, which silently breaks LAN-IP SSH independent of whether the LAN IP
itself is current. Check `& "C:\Program Files\Tailscale\tailscale.exe" status` for reachability/
last-seen before assuming a hang. LAN fallback: `rw@10.0.1.9` (IP as of 2026-08-23 — check
`docs/HANDOFF.md` if stale; a `10.0.1.0/24` port-22 scan finds it if the IP has moved again). CachyOS
had recurring hard hangs; **cause found by Ross (2026-11-12): an unstable overclock, now reverted** — if
hangs return, suspect first the `gpu_unlock` kernel module (DKMS, installed 2026-11-12, "experimental" on RTX 40;
see GPU below). **The hardware watchdog is NOT armed** (verified 2026-10-26 and 2026-10-27: `intel_oc_wdt` inactive, systemd
`RuntimeWatchdogUSec=0`, `iTCO_wdt` blacklisted), so a hang does not self-recover; the fix is
`RuntimeWatchdogSec=60` in `/etc/systemd/system.conf.d/` (needs sudo, Ross) -- until then a hang needs a physical power-cycle; a prolonged Tailscale "offline" reading may mean a hang the watchdog didn't
catch, not just a network issue. **CachyOS has no `pip` binary — `.venv/bin/pip` does not exist
there.** Its Fish shell is also incompatible with inline bash syntax (write the script to a file,
`scp` it over, `ssh host bash script.sh`). Use `uv pip install --python .venv/bin/python <package>`
for any new dependency (confirmed 2026-09-21 installing `tensorflow` for the LSTM/attention work).

**GPU (CachyOS RTX 4080, 16 GB; standing rule, Ross 2026-11-12): build new modules GPU-first.** Any new module (or a
module being rewritten) whose heavy part is dense array math -- matrix products, correlation/covariance matrices,
eigendecompositions, neural nets, large vectorized simulations -- uses the GPU by default with automatic CPU fallback:
take the array module from `gpu_backend.get_array_module(...)` / decide with `gpu_backend.should_use_gpu(n)` (checks
size crossover, device, and free VRAM right now; never raises; the Surface has no CUDA and must run unchanged), and
TensorFlow uses the GPU on its own. Three conditions, all required: (1) **measured faster** -- benchmark GPU vs CPU at
the real problem size before making GPU the default; Python-loop / statsmodels-bound work (EG, ADF, Johansen per pair)
was measured SLOWER on the GPU (2026-08 batched EG 0.6x) and stays on the CPU; (2) **identical decisions** -- anything
that thresholds, ranks or selects on a GPU-computed number either recomputes the near-threshold cases on the CPU (as
`UniverseFilter._recheck_threshold_band_cpu`) or proves the selection identical in its `debug/_verify_*` test; GPU
float64 differs in the last digits, TF32/FP16 by far more (never use reduced precision for a statistic that feeds a
decision); (3) **a verify test that runs the CPU path everywhere and the GPU path on CachyOS** (report SKIPPED, not
PASS-by-fallback, when no GPU). VRAM is shared: TF runs with `TF_FORCE_GPU_ALLOW_GROWTH=true` (set in the CachyOS venv's
`sitecustomize.py`, which also preloads `libcusolver.so.11` -- without it TF silently ran CPU-only until 2026-11-12).
The `gpu_unlock` module gives FP16/TF32 tensor math with FP32 accumulation at full rate (measured 181.6 TFLOPS, vs ~97
capped); it does not speed up FP64 or memory-bound work.

## Working Style

- **Open to scrutiny, and we close every hole found (Ross, 2026-10-02).** The goal is a process outsiders
  are invited to attack: every claim traceable (claims registry, lineage seeds, exact data/params), every
  known limitation published, every reported hole verified, fixed or disclosed, and logged with its outcome.
- **Endogeneity rules for explanatory studies (Ross, 2026-10-13).** Every study that explains co-movement or breaks
  (ownership, board/lender links, fundamentals, events) states its conditioning explicitly ("among confirmed pairs"),
  compares against matched placebo pairs from the same prefilter stage, uses exogenous shocks where it claims
  causation (S&P 500 inclusion difference-in-differences with pre-trend tests), and corrects for errors-in-variables
  when an estimated quantity (half-life, hedge ratio) is a regressor. Endogeneity fixes enter as comparison arms
  (DOLS/FM-OLS + Johansen vs EG; Forbes-Rigobon volatility adjustment for regime claims) and replace the main
  pathway only if the comparison supports it.
- **Point-in-time for every decision metric (Ross, 2026-10-15).** Any metric that selects, sizes, filters, predicts or
  trades (pair selection, hedge ratios, thresholds, regime labels used as signals, ML features, anything behind a
  backtest or out-of-sample claim) uses only data available at its decision date. Metrics that are deliberately
  full-sample (e.g. the full-sample screen the papers compare against) are labelled "descriptive" wherever reported
  and never feed a decision. Enforced by a test: each decision metric records the last data date it used, and the
  test fails if that date is after the decision date.
- **Free data only (Ross, 2026-10-02).** No paid data subscriptions; use what WRDS already provides plus free
  sources (yfinance, FRED, CFTC, Binance, forward-recorded live data).

- **Verification loop (maker ≠ checker) — Ross, 2026-09-27.** Nothing is "done", "fixed" or "confirmed"
  until it passes all of: (1) **reproduce first** — a test that fails on the old code and passes on the
  new, both runs shown; (2) **real-data check** — re-derive the claimed effect from real outputs, not only
  a synthetic test; (3) **independent check** for anything headline-level or paper-bound — a *separate*
  agent (e.g. `adversarial-reviewer`) tries to break the claim; it checks, it does not do the work;
  (4) **evidence travels with the claim** — file:line, commit, output path; no evidence, not done.
  Treat every summary as unverified until checked — sub-agent reports, earlier sessions' write-ups and
  "FIXED" labels alike, whichever model produced them (2026-09-26/27: review agents cited out-of-range
  line numbers, checked the wrong machine, and inherited a wrong model count). Use sub-agents for
  independent review, broad searches and read-only audits (one at a time, per the rule below), not as
  the default way to do the work.
- **New methodology, metric, or architecture pattern → explain it, get Ross's buy-in, before
  building.** This is his thesis; he directs every methodological choice. Applies even under
  autonomous/auto-mode operation — pause on concept-level decisions specifically.
- **A concept from research never goes straight into production.** Build it as a comparison
  arm/variant alongside the existing method first, discuss the comparison, then decide.
- **When stuck ~3 attempts on the same root cause, stop and ask for raw, unsummarized
  evidence** instead of guessing a 4th time. Distrust third-party tool summaries of technical
  output the same way — ask for the literal raw text when something doesn't add up.
- **Push back plainly, including on Ross's own proposals**, when something has a real problem —
  a methodological flaw, a result that won't hold up. Silence/agreement when something's wrong
  is a failure mode here, not politeness.
- **One agent/subagent dispatch at a time for audits and sweeps** — never parallel, even for
  independent read-only work. Run sequentially, wait for each result, then dispatch the next.
- **Before running a new pipeline stage or research script, self-check it against known bug
  classes first** (lookahead, in-sample circularity, gap-masking, survivorship) — don't wait
  for a dedicated audit to catch it after the fact.
- **Never cite a number in a paper from memory or an old snapshot — re-derive it from the real
  data via the actual production function first.** Established 2026-09-10 after this exact
  discipline caught a real, systemic bug (`half_life_rolling` 100% NaN across 17/40 spread-series
  files, silently zeroing every trade for those pairs, found only because a paper-claim
  replication pass compared a traded pair against a non-traded one by hand). Run
  `research/degenerate_column_audit.py` (scans real outputs for all-NaN/all-zero/zero-variance
  columns) and `research/pipeline_contracts.py` (validates intermediate artifact schemas at the
  boundary between scripts) as part of that re-derivation, not just the specific function's own
  `debug/_verify_*.py`, which tests the function in isolation on synthetic input and would not
  have caught this.
- **Avoid hardcoding — derive values, don't fix them.** Worker/thread counts from
  `os.cpu_count()`, window/threshold constants from an actual empirical test of what produces a
  valid result, not a number that "seemed right" once. When you fix one hardcoded value, check
  whether the SAME value is hardcoded elsewhere too — `n_workers=12` was fixed once (2026-08-20,
  `Config.RUNTIME.N_WORKERS`) and still recurred twice more (`analysis.py`'s own `--workers`
  CLI default, `pit_wfa.py`, both found 2026-08-23) because the first fix didn't grep for the
  same literal value elsewhere.
- **When a backtest result is weak, question the pair-*selection* criteria before concluding
  the trading idea doesn't work** — loose FDR threshold, single-window confirmation, candidate-
  pool lookahead have each been the real cause before (BUG-D112).
- **Portfolio-level, capital-constrained (`--capital-sim`) PIT backtest results are the
  headline** over per-pair backtests — per-pair is fine as a diagnostic, never the reported
  result.
- **Read `logs/latest/latest_run_data.log` / `logs/latest/latest_run_analysis.log` first** when diagnosing a `data.py`/
  `analysis.py` run — structured, LLM-readable, written automatically after every run.
- **Run the 5 `council-*` agents together at real milestones, never one alone** — independent
  blind convergence is the point. `/code-review` after any nontrivial change to
  `data.py`/`analysis.py`/`backtest.py`/`ml.py`. Don't install `ponytail` (its "avoid
  over-engineering" stance conflicts with this project's verify-everything discipline).

## File Map

- `data.py` (yfinance-primary fetch), `data_ibkr.py` (IBKR supplemental, confirmed pairs only),
  `ibkr_supplement_reader.py` (read-only reader), `data_wrds.py` (WRDS/CRSP fetch)
- `analysis.py` (correlation/EG/eigenportfolio/Hurst/regimes/trios), `ml.py` (meta-labeler),
  `backtest.py` (event-driven engine), `macro.py` (FRED regime context), `config.py`
- `research/` — standalone comparison/diagnostic scripts, not part of the production pipeline.
  Each tests one claim, has a synthetic check in `debug/`, writes to `output/research/*.parquet`.
  Run from project root (`python research/foo.py`), not from inside `research/`.
- `debug/_verify_*.py` — synthetic proofs backing `research/` scripts' claims, not scratch.
- `DEVELOPMENT.md` (canonical memory, full bug registry), `docs/BUG_LOG.md` (one-line index into
  it), `docs/HANDOFF.md` (current open items), `PAPER.md` (living thesis draft),
  `docs/FINDINGS.md` (full-depth writeups PAPER.md summarizes)

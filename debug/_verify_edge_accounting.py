"""
Edge accounting (docs/EDGE_ACCOUNTING_DESIGN_2026-10-25.md, Ross 2026-10-25). Checks:
  1. pnl_dollar.add_dollar_pnl(check_holes=False) prices a trade across an 810-day leg hole (status ok, finite P&L,
     the BUG-D119 behaviour the "error present" cells need); the default still gives unrealizable_gap
  2. cell_returns: one trade universe for all cells (dollar-priceable apart from holes); X corrected drops the hole
     trade; P old uses pnl_net / n_shares_a / (1 + |beta|), P corrected pnl_dollar_net / notional_dollar_entry;
     excluded trades are counted
  3. shapley: exact per-factor effects on an additive function; efficiency (sum = v(all corrected) - v(all old)) and
     symmetry on an interacting one
  4. joint bootstrap: the same day indices for every cell (identical columns -> identical draws)
  5. backtest.SPREAD_ROOT moves the spread path (default unchanged); the whole-history arm never writes output/results
  6. clean_pool_identity_pairs.clean_pool exists (the PIT pools' cleaning, reusable for the whole-history pool)
Run: python debug/_verify_edge_accounting.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
passed = failed = 0


def check(name, cond, detail=""):
    global passed, failed
    passed += bool(cond)
    failed += not cond
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")


import pnl_dollar  # noqa: E402


def series(drop=()):
    idx = pd.bdate_range("2019-01-01", "2026-06-30")
    px = pd.Series(np.linspace(10, 20, len(idx)), index=idx)
    for a, b in drop:
        px = px[(px.index < pd.Timestamp(a)) | (px.index > pd.Timestamp(b))]
    f = pd.DataFrame({"close": px, "tr": px})
    f.attrs["usd"] = True
    return f


A, B = series(), series(drop=[("2023-09-29", "2025-12-16")])
t = pd.DataFrame([{"symbol_a": "A", "symbol_b": "B", "tf": "1D", "hedge_ratio": 1.0, "side": "long",
                   "entry_time": pd.Timestamp("2023-03-01"), "exit_time": pd.Timestamp("2025-12-17"), "n_shares_a": 100}])
pnl_dollar._cache.clear()
d0 = pnl_dollar.add_dollar_pnl(t, price_loader={"A": A, "B": B}.get).iloc[0]
try:
    d1 = pnl_dollar.add_dollar_pnl(t, price_loader={"A": A, "B": B}.get, check_holes=False).iloc[0]
    ok1 = d1["pnl_dollar_status"] == "ok" and np.isfinite(d1["pnl_dollar_net"])
    det = f"default {d0['pnl_dollar_status']}, check_holes=False {d1['pnl_dollar_status']} {d1['pnl_dollar_net']:.1f}"
except TypeError as e:
    ok1, det = False, f"{e}"
check("1 check_holes=False prices across the hole; default unchanged", ok1 and d0["pnl_dollar_status"] == "unrealizable_gap", det)

try:
    import edge_accounting as ea
except ImportError as e:
    check("edge_accounting importable", False, str(e))
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1)

T = pd.DataFrame({
    "exit_time": pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06", "2020-01-07"]),
    "pnl_net": [2.0, -1.0, 4.0, 3.0], "n_shares_a": [10, 10, 10, 10], "hedge_ratio": [1.0, 1.0, -3.0, 1.0],
    "status_holes": ["ok", "ok", "unrealizable_gap", "missing_price"],
    "status_noholes": ["ok", "ok", "ok", "missing_price"],
    "pnl_dollar_net": [50.0, -20.0, 300.0, np.nan], "notional_dollar_entry": [1000.0, 1000.0, 2000.0, np.nan]})
c00 = ea.cell_returns(T, p_corrected=False, x_corrected=False)
c11 = ea.cell_returns(T, p_corrected=True, x_corrected=True)
c01 = ea.cell_returns(T, p_corrected=False, x_corrected=True)
check("2 cell rules: universe, X drop, P formulas, excluded count",
      np.allclose(c00["ret"], [0.1, -0.05, 0.1]) and np.allclose(c11["ret"], [0.05, -0.02]) and len(c01) == 2
      and ea.n_excluded(T) == 1, f"{c00['ret'].tolist()} {c11['ret'].tolist()} {len(c01)} {ea.n_excluded(T)}")

add = {(s, p, x): 1.0 * s + 2.0 * p + 3.0 * x for s in (0, 1) for p in (0, 1) for x in (0, 1)}
sh = ea.shapley(add)
g = np.random.default_rng(1)
rnd = {k: float(g.normal()) for k in add}
shr = ea.shapley(rnd)
sym = {k: (1.0 if k[0] or k[1] else 0.0) for k in add}          # S and P interchangeable
shs = ea.shapley(sym)
check("3 shapley: additive exact, efficiency, symmetry",
      np.allclose([sh["S"], sh["P"], sh["X"]], [1, 2, 3])
      and np.isclose(sum(shr.values()), rnd[(1, 1, 1)] - rnd[(0, 0, 0)]) and np.isclose(shs["S"], shs["P"]),
      f"{sh} {sum(shr.values()):.4f} vs {rnd[(1, 1, 1)] - rnd[(0, 0, 0)]:.4f} {shs}")

x = g.normal(size=500)
M = np.column_stack([x, x, g.normal(size=500)])
D = ea.joint_bootstrap_sharpes(M, block=10, reps=50, seed=3)
check("4 joint bootstrap: same indices across cells", D.shape == (50, 3) and np.allclose(D[:, 0], D[:, 1])
      and not np.allclose(D[:, 0], D[:, 2]), str(D.shape))

import backtest as bt  # noqa: E402
p_default = bt._spread_path("daily", "X", "Y")
old = bt.SPREAD_ROOT
bt.SPREAD_ROOT = "output/results_wholehistory"
p_moved = bt._spread_path("daily", "X", "Y")
bt.SPREAD_ROOT = old
check("5 SPREAD_ROOT moves the spread path; whole-history root is not output/results",
      p_default == "output/results/daily/spread_series_X_Y.parquet"
      and p_moved == "output/results_wholehistory/daily/spread_series_X_Y.parquet"
      and os.path.normpath(ea.WH_RESULTS) != os.path.normpath(os.path.join(ROOT, "output", "results")),
      f"{p_default} {p_moved} {ea.WH_RESULTS}")

import clean_pool_identity_pairs as cpi  # noqa: E402
check("6 clean_pool reusable", callable(getattr(cpi, "clean_pool", None)))

# --- Spans (Ross 2026-10-26 decision 3, after the review: one 1931-2025 grid zero-padded the PIT book) ---
def book(start, end, n, seed, mu=0.002):
    r = np.random.default_rng(seed)
    ex = pd.to_datetime(r.choice(pd.bdate_range(start, end), size=n, replace=False))
    return pd.DataFrame({"exit_time": ex, "pnl_net": r.normal(mu, 0.01, n) * 10, "n_shares_a": 10, "hedge_ratio": 0.0,
                         "status_holes": "ok", "status_noholes": "ok", "pnl_dollar_net": r.normal(mu, 0.01, n) * 1000,
                         "notional_dollar_entry": 1000.0})


WH = book("1931-01-02", "2025-12-31", 3000, 11)
PIT = pd.concat([book("2006-01-03", "2025-12-31", 1500, 12),
                 book("2026-01-05", "2026-03-31", 40, 13)], ignore_index=True)   # past the seal: never counted
try:
    sp = ea.eval_spans({"wh": WH, "pit": PIT}, "2026-01-01")
    ok7 = (sp["own"]["pit"][0] >= pd.Timestamp("2006-01-03") and sp["own"]["pit"][1] <= pd.Timestamp("2025-12-31")
           and sp["own"]["wh"][0] < pd.Timestamp("1932-01-01")
           and sp["same_era"] == (max(sp["own"]["wh"][0], sp["own"]["pit"][0]), min(sp["own"]["wh"][1], sp["own"]["pit"][1]))
           and sp["union"] == (min(sp["own"]["wh"][0], sp["own"]["pit"][0]), max(sp["own"]["wh"][1], sp["own"]["pit"][1])))
    det7 = str(sp)
except AttributeError as e:
    ok7, det7, sp = False, str(e), None
check("7 spans: own per arm (pre-seal exits), same_era = overlap, union = old single grid", ok7, det7)

try:
    tab, mats = ea.span_table({"wh": WH, "pit": PIT}, "2026-01-01")
    own_pit = tab[(tab["span"] == "own") & (tab["S"] == 1) & (tab["P"] == 1) & (tab["X"] == 1)].iloc[0]
    uni_pit = tab[(tab["span"] == "union") & (tab["S"] == 1) & (tab["P"] == 1) & (tab["X"] == 1)].iloc[0]
    C = ea.cell_returns(PIT, True, True)
    d_own = ea.daily_series(C, pd.bdate_range(*sp["own"]["pit"]))
    se = tab[tab["span"] == "same_era"]
    n_wh_in = int(((WH["exit_time"] >= sp["same_era"][0]) & (WH["exit_time"] <= sp["same_era"][1])).sum())
    ok8 = (np.isclose(own_pit["sharpe"], ea.sharpe(d_own)) and own_pit["n_days"] == len(d_own)
           and abs(uni_pit["sharpe"]) < abs(own_pit["sharpe"])                       # zero-padding shrinks it
           and se["n_days"].nunique() == 1 and int(se[(se.S == 0) & (se.P == 1) & (se.X == 1)]["n_trades"].iloc[0]) == n_wh_in
           and own_pit["n_trades"] == 1500 and set(mats) == {"same_era", "union"}
           and mats["same_era"].shape == (int(se["n_days"].iloc[0]), 8))
    det8 = (f"own pit {own_pit['sharpe']:.3f} ({own_pit['n_days']} d, {own_pit['n_trades']} tr) vs union "
            f"{uni_pit['sharpe']:.3f}; same-era wh n {se[(se.S == 0)]['n_trades'].tolist()} expect {n_wh_in}")
except AttributeError as e:
    ok8, det8 = False, str(e)
check("8 span_table: own = arm's own days; union shrinks the PIT book; same-era one calendar, trades in span only", ok8, det8)

# --- Capital-sim corners (review 2026-11-04: the same-era run replayed the whole 1931- capital path and only clipped the
# scoring grid, so pre-era losses set the era's cash; wh k1 entered 2005 with ~$2.7k and took 74 trades) ---
import types
seen = []
fake = types.ModuleType("strategy_search")
fake._capsim_sharpe = lambda U, lo, hi: (seen.append((U.copy(), lo, hi)), (0.0, len(U)))[1]
real_ss = sys.modules.get("strategy_search")
sys.modules["strategy_search"] = fake
try:
    Tc = {a: b.assign(entry_time=b["exit_time"] - pd.Timedelta(days=20)) for a, b in (("wh", WH), ("pit", PIT))}
    spc = ea.eval_spans(Tc, "2026-01-01")
    cap = ea._capsim_corners(Tc, 1, spc)
    ok9_saved = (list(cap[["arm", "span"]].itertuples(index=False, name=None)) ==
                 [("wh", "own span"), ("wh", "same era"), ("pit", "own span"), ("pit", "same era")]
                 and (cap["error"] == "").all() and (cap["n_taken"] == cap["n_offered"]).all())
    lo_se, hi_se = spc["same_era"]
    calls = {(round(len(U)), lo, hi) for U, lo, hi in seen}
    era = [U for U, lo, hi in seen if (lo, hi) == (lo_se, hi_se)]
    own_wh = [U for U, lo, hi in seen if (lo, hi) == spc["own"]["wh"]]
    ok9 = (len(era) == 2 and all((pd.to_datetime(U["entry_time"]) >= lo_se).all() and
                                 (pd.to_datetime(U["exit_time"]) <= hi_se).all() for U in era)
           and len(own_wh) == 1 and len(own_wh[0]) == int((WH["status_holes"] == "ok").sum()) and ok9_saved)
    det9 = f"same-era trade counts {[len(U) for U in era]}, min entry {[str(pd.to_datetime(U['entry_time']).min().date()) for U in era]} vs era start {lo_se.date()}"
finally:
    if real_ss is not None:
        sys.modules["strategy_search"] = real_ss
    else:
        sys.modules.pop("strategy_search", None)
check("9 capital-sim same era: fresh book, only trades entering and exiting inside the era; own span keeps the full path",
      ok9, det9)

# 10 (2026-12-02, decision list #1, council finding 2): the capped-entry comparison arm. The engine config caps entries
# at the stop (ENTRY_ZSCORE_MAX = STOP_ZSCORE, as the registered grid does, strategy_search.py:76) without touching the
# global Config; its files carry a suffix so the default arm's files (C-009) are never overwritten.
from config import Config  # noqa: E402
try:
    c_def, c_cap = ea.run_cfg(cap=False), ea.run_cfg(cap=True)
    ok10 = (c_def is Config.BACKTEST and c_cap.ENTRY_ZSCORE_MAX == c_cap.STOP_ZSCORE == Config.BACKTEST.STOP_ZSCORE
            and Config.BACKTEST.ENTRY_ZSCORE_MAX is None
            and ea.trades_path("wh", 1) != ea.trades_path("wh", 1, ea.CAP_SUFFIX)
            and ea.trades_path("wh", 1, ea.CAP_SUFFIX).endswith("_cap.parquet")
            and ea.eval_out("shapley", 2, ea.CAP_SUFFIX).endswith("edge_accounting_shapley_k2_cap.parquet")
            and ea.eval_out("", 1, "").endswith("edge_accounting_k1.parquet"))
    det10 = f"cap {c_cap.ENTRY_ZSCORE_MAX} / stop {c_cap.STOP_ZSCORE}; global {Config.BACKTEST.ENTRY_ZSCORE_MAX}"
except AttributeError as e:
    ok10, det10 = False, f"missing: {e}"
check("10 capped-entry arm: cap = stop on a copy, global Config untouched, suffixed files", ok10, det10)

# 11-12 (2026-12-02, Ross: "make it so the scripts can save at anytime"): the run phase writes each (arm, k) trade file
# atomically, and --resume skips the cells whose file is already on disk. A kill mid-write must leave no file at the
# target path (a half-written file would otherwise be trusted as finished by --resume).
import tempfile  # noqa: E402
import parquet_io  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    tgt = os.path.join(td, "t.parquet")
    try:
        bad = pd.DataFrame({"x": [{1, 2}, "a"]})                 # a set in an object column: pyarrow refuses mid-write
        raised = False
        try:
            parquet_io.write_parquet_atomic(bad, tgt)
        except Exception:  # noqa: BLE001
            raised = True
        parquet_io.write_parquet_atomic(pd.DataFrame({"x": [1, 2]}), tgt + "2")
        ok11 = (raised and not os.path.exists(tgt) and os.listdir(td) == ["t.parquet2"]
                and parquet_io.read_parquet(tgt + "2")["x"].tolist() == [1, 2])
        det11 = f"raised {raised}; dir {sorted(os.listdir(td))}"
    except AttributeError as e:
        ok11, det11 = False, f"missing: {e}"
check("11 atomic write: a failed write leaves no target and no temp file; a good one is readable", ok11, det11)

with tempfile.TemporaryDirectory() as td:
    real_tp = ea.trades_path
    ea.trades_path = lambda arm, k, suffix="": os.path.join(td, f"tr_{arm}_k{k}{suffix}.parquet")
    try:
        pd.DataFrame({"x": [1]}).to_parquet(ea.trades_path("wh", 1, ea.CAP_SUFFIX))
        all4 = [("wh", 1), ("wh", 2), ("pit", 1), ("pit", 2)]
        ok12 = (ea.pending_cells(cap=True, resume=False) == all4
                and ea.pending_cells(cap=True, resume=True) == all4[1:]
                and ea.pending_cells(cap=False, resume=True) == all4)          # the default arm's files are separate
        det12 = f"resume -> {ea.pending_cells(cap=True, resume=True)}"
    except AttributeError as e:
        ok12, det12 = False, f"missing: {e}"
    finally:
        ea.trades_path = real_tp
check("12 --resume skips only the (arm, k) cells already written, per arm suffix", ok12, det12)

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)

"""
research/strategy_search.py -- the pre-registered strategy parameter search (Design 1).
Pre-registration: docs/PREREGISTRATION_STRATEGY_SEARCH_2026-09-27.md (committed and pushed BEFORE any result).

Phase "run": every grid configuration x pool is backtested ONCE over the full history, in-process through
backtest._run_all_pairs (the production per-pair loop, no copy), OLS hedge only, forked workers sharing the
parent's memory; each configuration's trades are written to output/research/strategy_search/<pool>/<cfg>.parquet
(resumable -- existing files are skipped). No holdout flag: splitting is done afterwards by calendar date.

Phase "eval": dollar P&L (pnl_dollar.py, USD-only legs), then for each split s in {0.5,0.6,0.7,0.8}:
development = entries before c(s) whose exit is also before c(s) (straddlers purged); holdout = entries on/after
c(s) + 1% embargo; development split into 4 equal calendar folds (fold straddlers purged); score = median fold
capital-sim Sharpe ($100k, fixed, portfolio_sim pnl_mode="dollar", business days zero-filled over the fold);
selected = best score. Deflated Sharpe over all trials of the split; PBO via CSCV (16 blocks) on the
development-period unconstrained daily dollar P&L matrix.

Usage (CachyOS): python research/strategy_search.py run [--workers N]
                 python research/strategy_search.py eval
Verified first: debug/_verify_strategy_search.py.
"""
import argparse
import itertools
import json
import os
import sys
import time
from types import SimpleNamespace

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_OUT = os.path.join("output", "research", "strategy_search")
# Pre-registration Amendment 1: identity-pair-free pools
import parquet_io
from config import Config  # noqa: E402
POOLS = {f"pit_{k}": v for k, v in sorted(Config.DATA.PIT_POOL_PATHS.items())}   # one definition (config.py)


def pools_for_arm(arm: str) -> dict:
    """Amendment 5 pools ("a5", the registered search) or the Amendment 6 sensitivity arm ("dyn": the same clean pools
    with active_month_ends, research/build_dynamic_pools.py)."""
    if arm == "a5":
        return dict(POOLS)
    if arm == "dyn":
        return {f"{k}_dyn": v.replace("_clean.parquet", "_clean_dyn.parquet") for k, v in POOLS.items()}
    if arm == "hlbc":   # Amendment 8 comparison arm: same pools and spreads, Kendall-corrected half-life column
        return {f"{k}{HLBC_SUFFIX}": v for k, v in POOLS.items()}
    raise ValueError(f"unknown arm {arm!r}")


HLBC_SUFFIX = "_hlbc"
HLBC_COLUMN = "half_life_rolling_bc"


def half_life_column(pool_name: str) -> str:
    """Spread-series column behind the time stop and the half-life floor for this pool's runs (Amendment 8)."""
    return HLBC_COLUMN if pool_name.endswith(HLBC_SUFFIX) else Config.BACKTEST.HALF_LIFE_COLUMN
SPLITS = (0.5, 0.6, 0.7, 0.8)
N_FOLDS = 4
EMBARGO_PCT = 0.01
CAPITAL = 100_000.0


# ---------------------------------------------------------------------------
# Grid (pre-registered)
# ---------------------------------------------------------------------------

def build_grid():
    stop_rules = [("legacy35", 3.5, False), ("dir35", 3.5, True), ("legacy45", 4.5, False)]
    grid = []
    for entry, (sname, stop, directional), rearm, exit_z, mh, gate in itertools.product(
            (2.0, 2.5, 3.0), stop_rules, (False, True), (0.0, 0.5), (1, 2, 3), ("none", "momentum")):
        cid = f"e{entry}_{sname}_rearm{int(rearm)}_x{exit_z}_mh{mh}_{gate}"
        grid.append({"id": cid, "ENTRY_ZSCORE": entry, "ENTRY_ZSCORE_MAX": stop, "STOP_ZSCORE": stop,
                     "directional_stop": directional, "reentry_rearm": rearm, "EXIT_ZSCORE": exit_z,
                     "MAX_HOLD_MULTIPLIER": mh, "momentum_gate": gate == "momentum"})
    return grid


# ---------------------------------------------------------------------------
# Run phase
# ---------------------------------------------------------------------------

_FP_FILE = "_pool_fingerprint.txt"


def pool_fingerprint(path: str) -> str:
    """sha256 of the pool file's bytes AND of every spread-series file the backtest reads for its pairs (path + bytes,
    or MISSING): which exact inputs a directory of trade files was built from. 2026-11-11 (Amendment 8): the pool alone
    was not enough -- the BUG-D123 re-run regenerates the spread series (half-life columns) without changing the pool,
    so trade files built from the old spreads would have been reused as current."""
    import hashlib
    import backtest as bt
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    pool = parquet_io.read_parquet(path, columns=["symbol_a", "symbol_b", "tf_label"])
    for tf_dir, tf_label in bt._TF_DIRS:
        for a, b in sorted(zip(*(pool.loc[pool["tf_label"] == tf_label, c] for c in ("symbol_a", "symbol_b")))):
            sp = bt._spread_path(tf_dir, a, b)
            h.update(sp.encode())
            if os.path.exists(sp):
                with open(sp, "rb") as f:
                    for chunk in iter(lambda: f.read(1 << 20), b""):
                        h.update(chunk)
            else:
                h.update(b"MISSING")
    return h.hexdigest()


def _read_fp(d: str):
    f = os.path.join(d, _FP_FILE)
    return open(f, encoding="utf-8").read().strip() if os.path.exists(f) else None


def check_pool_dir(d: str, fp: str, fresh: bool = False):
    """Trade files are reusable only if built from this exact pool (2026-10-11: the second pre-registered pass reused
    all 432 first-pass trade files -- the run phase skipped any existing <pool>/<cfg>.parquet -- and scored old-pool
    trades against the new pool). A dir with trade files and no or another fingerprint is refused; --fresh moves it
    to <dir>_stale_<timestamp> (kept, never deleted) and starts clean. An empty or missing dir is initialised."""
    have = _read_fp(d)
    trades = [x for x in os.listdir(d) if x.endswith(".parquet")] if os.path.isdir(d) else []
    if have == fp:
        return
    if trades or have is not None:
        if not fresh:
            raise SystemExit(f"{d}: {len(trades)} trade files built from "
                             f"{'an unrecorded pool' if have is None else 'pool ' + have[:12]}, not the current pool "
                             f"{fp[:12]} -- re-run with --fresh to move them to a backup")
        dst = f"{d}_stale_{time.strftime('%Y%m%d_%H%M%S')}"
        os.replace(d, dst)
        print(f"moved stale trade dir {d} -> {dst}", flush=True)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, _FP_FILE), "w", encoding="utf-8") as f:
        f.write(fp + "\n")


_POOL_DF = {}


_DROPPED_COLS = ["symbol_a", "symbol_b", "tf", "entry_time", "exit_time", "exit_reason", "pnl_dollar_status"]


def dropped_log_path(pool_name, cid):
    return os.path.join(_OUT, pool_name, "_dropped", f"{cid}.parquet")


def _run_one(task):
    import backtest as bt
    from config import Config
    pool_name, c = task
    out = os.path.join(_OUT, pool_name, f"{c['id']}.parquet")
    if os.path.exists(out):
        return c["id"], "cached"
    from config import section_copy
    cfg = section_copy(Config.BACKTEST)   # 2026-11-11: copy.copy of a class returned the global (code-review B6 class)
    cfg.HALF_LIFE_COLUMN = half_life_column(pool_name)
    for k in ("ENTRY_ZSCORE", "ENTRY_ZSCORE_MAX", "STOP_ZSCORE", "EXIT_ZSCORE", "MAX_HOLD_MULTIPLIER"):
        setattr(cfg, k, c[k])
    flags = {"directional_stop": c["directional_stop"], "reentry_rearm": c["reentry_rearm"],
             "momentum_gate": c["momentum_gate"]}
    eng = bt.BacktestEngine(cfg=cfg, regime_cond=bt.RegimeConditioner(enabled=False),
                            ml_cond=bt.MLConditioner(enabled=False), layer2_enabled=False, storm_flags=flags)
    args = SimpleNamespace(tf=None)
    trades, _ = bt._run_all_pairs(eng, ["ols"], args, _POOL_DF[pool_name], pd.DataFrame(), holdout_only=False,
                                  log_pairs=False)
    df = pd.DataFrame([vars(t) for t in trades])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    # Amendment 5: trades the P&L basis dropped (unrealizable_gap, missing_price, ...) are counted in eval, so keep
    # them -- in a subdirectory, outside the run guard's count of 216 trade files per pool. Written before the trade
    # file, so a cached trade file always has its log.
    dpath = dropped_log_path(pool_name, c["id"])
    os.makedirs(os.path.dirname(dpath), exist_ok=True)
    pd.DataFrame(eng.pnl_dropped_log, columns=_DROPPED_COLS).to_parquet(dpath + ".tmp")
    os.replace(dpath + ".tmp", dpath)
    df.to_parquet(out + ".tmp")
    os.replace(out + ".tmp", out)
    return c["id"], len(df)


def run_phase(workers, fresh=False, pools=None):
    import multiprocessing as mp
    pools = POOLS if pools is None else pools
    for name, path in pools.items():
        check_pool_dir(os.path.join(_OUT, name), pool_fingerprint(path), fresh=fresh)
        _POOL_DF[name] = parquet_io.read_parquet(path)
    tasks = [(p, c) for p in pools for c in build_grid()]
    print(f"{len(tasks)} runs, {workers} workers", flush=True)
    t0 = time.time()
    import mp_pool   # fork on Linux, spawn on Windows; workers get the parent's _POOL_DF either way
    with mp_pool.worker_pool(workers, _run_one, {"_POOL_DF": _POOL_DF}) as pool:
        for i, (cid, n) in enumerate(pool.imap_unordered(_run_one, tasks), 1):
            if i % 10 == 0 or i == len(tasks):
                print(f"{i}/{len(tasks)} done ({time.time() - t0:.0f}s); last {cid}: {n}", flush=True)


# ---------------------------------------------------------------------------
# Evaluation helpers (pure; tested in debug/_verify_strategy_search.py)
# ---------------------------------------------------------------------------

def split_trades(trades, t0, T, s, embargo_pct=EMBARGO_PCT):
    """(development, holdout, cutoff). Development purges trades that exit on/after the cutoff."""
    c = t0 + (T - t0) * s
    emb = (T - t0) * embargo_pct
    e, x = pd.to_datetime(trades["entry_time"]), pd.to_datetime(trades["exit_time"])
    dev = trades[(e >= t0) & (e < c) & (x < c)]
    hold = trades[e >= c + emb]
    return dev, hold, c


def _naive(ts):
    ts = pd.to_datetime(ts)
    return ts.dt.tz_localize(None) if getattr(ts.dt, "tz", None) is not None else ts


def seal_trades(trades, sealed_from=Config.DATA.SEALED_FROM):
    """Drop every trade that touches the sealed holdout (exit on/after `sealed_from`, local wall time; entry < exit,
    so entries are covered too). Pool eligibility is point-in-time, so what remains used pre-seal data only."""
    return trades[_naive(trades["exit_time"]) < pd.Timestamp(sealed_from)]


def status_counts(D, pool, cid, sealed_from=Config.DATA.SEALED_FROM, dropped=None):
    """Amendment 5: trades excluded from P&L are COUNTED, per status (unrealizable_gap = BUG-D119), over the trades
    the evaluation could see (exits before the seal). The engine drops unpriceable trades BEFORE the trade file is
    saved (backtest.apply_pnl_basis), so those come from the run phase's dropped log; a missing log is reported as
    status "dropped_log_missing", never as zero (review of 2c0c0f6a, F1)."""
    parts = [D[["exit_time", "pnl_dollar_status"]]] if len(D) else []
    if dropped is not None and len(dropped):
        parts.append(dropped[["exit_time", "pnl_dollar_status"]])
    rows = []
    if dropped is None:
        rows.append({"pool": pool, "config": cid, "status": "dropped_log_missing", "n": 1})
    if not parts:
        return rows
    A = pd.concat(parts, ignore_index=True)
    v = A[_naive(A["exit_time"]) < pd.Timestamp(sealed_from)]
    rows += [{"pool": pool, "config": cid, "status": k, "n": int(n)} for k, n in v["pnl_dollar_status"].value_counts().items()]
    return rows


def fold_edges(t0, c, n=N_FOLDS):
    return [t0 + (c - t0) * i / n for i in range(n + 1)]


def fold_trades(dev, edges, i):
    e, x = pd.to_datetime(dev["entry_time"]), pd.to_datetime(dev["exit_time"])
    return dev[(e >= edges[i]) & (e < edges[i + 1]) & (x < edges[i + 1])]


def sharpe_daily(daily):
    daily = np.asarray(daily, float)
    if len(daily) < 5 or daily.std(ddof=1) == 0:
        return float("nan")
    return float(daily.mean() / daily.std(ddof=1) * np.sqrt(252))


def cscv_pbo(M: np.ndarray, n_blocks: int = 16):
    """Probability of Backtest Overfitting (Bailey, Borwein, Lopez de Prado & Zhu 2017).
    M: T x N matrix of per-period returns (rows = time, columns = configurations). Rows are split into
    n_blocks contiguous blocks; for every choice of half the blocks as in-sample, the best in-sample
    configuration's out-of-sample relative rank w is recorded; PBO = share of combinations with
    logit(w) <= 0 (the in-sample winner falls at or below the out-of-sample median)."""
    T, N = M.shape
    blocks = np.array_split(np.arange(T), n_blocks)
    logits = []
    for is_idx in itertools.combinations(range(n_blocks), n_blocks // 2):
        oos_idx = [b for b in range(n_blocks) if b not in is_idx]
        IS = M[np.concatenate([blocks[b] for b in is_idx])]
        OS = M[np.concatenate([blocks[b] for b in oos_idx])]
        sr = lambda X: X.mean(0) / np.where(X.std(0, ddof=1) > 0, X.std(0, ddof=1), np.nan)
        s_is, s_os = sr(IS), sr(OS)
        if np.all(np.isnan(s_is)):
            continue
        n_star = int(np.nanargmax(s_is))
        if np.all(np.isnan(s_os)):
            # 2026-12-18 (A6 re-run review, Ross approved): no configuration has a defined out-of-sample Sharpe, so the
            # combination carries no evidence; previously rank = 1/1 -> logit +inf -> scored "not overfit" (biases PBO
            # down). Skipped, like an all-NaN in-sample half. Not triggered in any run checked (0 infinite logits).
            continue
        rank = (np.sum(s_os[~np.isnan(s_os)] < s_os[n_star]) + 1) / (np.sum(~np.isnan(s_os)) + 1)
        logits.append(np.log(rank / (1 - rank)))
    logits = np.array(logits)
    return float(np.mean(logits <= 0)) if len(logits) else float("nan"), logits


# ---------------------------------------------------------------------------
# Eval phase
# ---------------------------------------------------------------------------

def _capsim_sharpe(trades, start, end):
    import portfolio_math as pm
    import portfolio_sim
    if len(trades) == 0:
        return float("nan"), 0
    r = portfolio_sim.replay_portfolio(trades, CAPITAL, "fixed", pnl_mode="dollar")
    if r["n_taken"] == 0:
        return float("nan"), 0
    d = pm.daily_pnl_from_exits(r["taken"]["exit_time"], r["taken"]["actual_pnl"], start=start, end=end)
    return sharpe_daily(d.to_numpy()), r["n_taken"]


def eval_phase(pools=None, suffix="", n_trials_combined=None):
    """suffix/n_trials_combined: the Amendment 6 arm writes *_dyn outputs and also reports the DSR with the combined
    family (N = 864: Amendment 5 plus this arm)."""
    pools = POOLS if pools is None else pools
    import pnl_dollar
    import portfolio_math as pm
    from deflated_sharpe import deflated_sharpe_ratio
    from scipy import stats as st
    grid = {c["id"]: c for c in build_grid()}
    rows, summary, status_rows = [], [], []
    for pname, ppath in pools.items():
        d = os.path.join(_OUT, pname)
        if _read_fp(d) != pool_fingerprint(ppath):
            raise SystemExit(f"{d}: trade files were not built from the current {ppath} (fingerprint mismatch) -- "
                             f"run the 'run' phase (with --fresh) first")
        pool = parquet_io.read_parquet(ppath)
        t0 = pd.to_datetime(pool["eligible_from"]).min().normalize()
        cache = {}
        for cid in grid:
            f = os.path.join(_OUT, pname, f"{cid}.parquet")
            if not os.path.exists(f):
                continue
            T = parquet_io.read_parquet(f)
            dp = dropped_log_path(pname, cid)
            dropped = parquet_io.read_parquet(dp) if os.path.exists(dp) else None
            if len(T) == 0:
                status_rows.extend(status_counts(T, pname, cid, dropped=dropped))
                cache[cid] = T
                continue
            D = pnl_dollar.add_dollar_pnl(T)
            status_rows.extend(status_counts(D, pname, cid, dropped=dropped))      # Amendment 5: excluded AND counted
            cache[cid] = seal_trades(D[D["pnl_dollar_status"] == "ok"])   # sealed holdout (E13; missing until 2026-10-20)
        T_end = max(pd.to_datetime(d["exit_time"]).max() for d in cache.values() if len(d))
        for s in SPLITS:
            per = {}
            for cid, D in cache.items():
                dev, hold, c = split_trades(D, t0, T_end, s) if len(D) else (D, D, None)
                if c is None:
                    continue
                edges = fold_edges(t0, c)
                fs = [_capsim_sharpe(fold_trades(dev, edges, i), edges[i], edges[i + 1])[0] for i in range(N_FOLDS)]
                h_sh, h_n = _capsim_sharpe(hold, c + (T_end - t0) * EMBARGO_PCT, T_end)
                dev_daily = pm.daily_pnl_from_trades(dev, "pnl_dollar_net", start=t0, end=c)
                per[cid] = {"folds": fs, "score": float(np.nanmedian(fs)) if np.any(np.isfinite(fs)) else np.nan,
                            "holdout": h_sh, "n_hold": h_n, "n_dev": len(dev), "dev_daily": dev_daily}
                rows.append({"pool": pname, "split": s, "config": cid, "score": per[cid]["score"],
                             **{f"fold{i+1}": v for i, v in enumerate(fs)}, "holdout_capsim_sharpe": h_sh,
                             "n_dev_trades": len(dev), "n_holdout_taken": h_n})
            scored = {k: v for k, v in per.items() if np.isfinite(v["score"])}
            if not scored:
                continue
            best = max(scored, key=lambda k: (scored[k]["score"], -scored[k]["n_dev"]))
            sr_per = {k: v["dev_daily"].mean() / v["dev_daily"].std(ddof=1)
                      for k, v in per.items() if len(v["dev_daily"]) > 5 and v["dev_daily"].std(ddof=1) > 0}
            x = per[best]["dev_daily"].to_numpy()
            dsr = deflated_sharpe_ratio(sr_per.get(best, np.nan), len(x), float(st.skew(x)), float(st.kurtosis(x, fisher=False)),
                                        n_trials=2 * len(grid), var_sr_across_trials=float(np.var(list(sr_per.values()))))
            ids = sorted(per)
            M = pd.concat([per[k]["dev_daily"].rename(k) for k in ids], axis=1).fillna(0.0).to_numpy()
            pbo, _ = cscv_pbo(M)
            dsr_comb = (deflated_sharpe_ratio(sr_per.get(best, np.nan), len(x), float(st.skew(x)),
                                              float(st.kurtosis(x, fisher=False)), n_trials=n_trials_combined,
                                              var_sr_across_trials=float(np.var(list(sr_per.values()))))
                        if n_trials_combined else np.nan)
            hold_rank = pd.Series({k: v["holdout"] for k, v in per.items()}).rank(ascending=False)[best]
            summary.append({"pool": pname, "split": s, "cutoff": str(c.date()), "selected": best,
                            "dev_score": scored[best]["score"], "holdout_capsim_sharpe": per[best]["holdout"],
                            "holdout_rank": float(hold_rank), "n_configs": len(per), "dsr": dsr,
                            "dsr_combined_family": dsr_comb, "pbo": pbo,
                            "passes": bool(per[best]["holdout"] > 0 and dsr >= 0.95 and pbo < 0.20)})
            print(summary[-1], flush=True)
    pd.DataFrame(rows).to_parquet(os.path.join(_OUT, f"all_trials{suffix}.parquet"))
    SC = pd.DataFrame(status_rows, columns=["pool", "config", "status", "n"])
    SC.to_parquet(os.path.join(_OUT, f"trade_status_counts{suffix}.parquet"))
    for pname, g in SC.groupby("pool"):
        tot = g.groupby("status")["n"].sum()
        print(f"{pname}: trade rows by pnl status over {g['config'].nunique()} configs (pre-seal exits): "
              f"{tot.to_dict()}; configs with >= 1 unrealizable_gap trade: "
              f"{int((g[g['status'] == 'unrealizable_gap']['n'] > 0).sum())}")
    S = pd.DataFrame(summary)
    S.to_parquet(os.path.join(_OUT, f"summary{suffix}.parquet"))
    for pname in pools:
        sub = S[S["pool"] == pname]
        verdict = "REAL SIGNAL (passes every split)" if len(sub) == len(SPLITS) and sub["passes"].all() \
            else "no robust signal found"
        print(f"{pname}: {verdict}")
    with open(os.path.join(_OUT, f"trials{suffix}.json"), "w") as fh:
        json.dump({"n_trials": len(rows), "prereg": "docs/PREREGISTRATION_STRATEGY_SEARCH_2026-09-27.md"}, fh)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["run", "eval"])
    from config import Config
    ap.add_argument("--workers", type=int, default=Config.RUNTIME.N_WORKERS)   # was cpu_count // 2 (hardware check 2026-10-10)
    ap.add_argument("--fresh", action="store_true",
                    help="move trade dirs built from a different pool to a backup and rebuild (run phase)")
    ap.add_argument("--arm", default="a5", choices=["a5", "dyn", "hlbc"],
                    help="a5: the registered search; dyn: the Amendment 6 sensitivity arm; hlbc: the Amendment 8 "
                         "Kendall-corrected half-life comparison arm")
    ap.add_argument("--n-trials-combined", type=int, default=None,
                    help="also report the DSR with this many trials (the honest count across amendments)")
    a = ap.parse_args()
    pools = pools_for_arm(a.arm)
    if a.phase == "run":
        run_phase(a.workers, fresh=a.fresh, pools=pools)
    elif a.arm == "a5":
        eval_phase(pools, n_trials_combined=a.n_trials_combined)
    elif a.arm == "dyn":
        eval_phase(pools, suffix="_dyn", n_trials_combined=a.n_trials_combined or 4 * len(build_grid()))
    else:
        eval_phase(pools, suffix=HLBC_SUFFIX, n_trials_combined=a.n_trials_combined)


if __name__ == "__main__":
    main()
    if "eval" in sys.argv[1:]:  # lineage: the stage is complete once the pre-registered evaluation has run
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from pipeline_stages import stage
        stage("strategy_search").record()

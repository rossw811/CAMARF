"""Real-data check for b704fd3b (cscv_pbo skips combinations with no defined out-of-sample Sharpe).
Rebuilds each cell's development daily P&L matrix exactly as strategy_search.eval_phase does and asserts that the fixed
cscv_pbo reproduces the stored PBO in every cited cell. Run on CachyOS from the repo root, one arm per call:
  .venv/bin/python debug/_tmp_pbo_nan_fix_check_20261218.py a5|hlbc|dyn
Exit 1 if any cell differs.
"""
import os
import sys
import warnings

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "research")]
warnings.simplefilter("ignore")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import parquet_io  # noqa: E402
import pnl_dollar  # noqa: E402
import portfolio_math as pm  # noqa: E402
import strategy_search as ss  # noqa: E402

arm = sys.argv[1]
suf = {"a5": "", "dyn": "_dyn", "hlbc": ss.HLBC_SUFFIX}[arm]
S = pd.read_parquet(os.path.join(ss._OUT, f"summary{suf}.parquet"))
bad = 0
for pname, ppath in ss.pools_for_arm(arm).items():
    pool = parquet_io.read_parquet(ppath)
    t0 = pd.to_datetime(pool["eligible_from"]).min().normalize()
    cache = {}
    for cid in [c["id"] for c in ss.build_grid()]:
        T = parquet_io.read_parquet(os.path.join(ss._OUT, pname, f"{cid}.parquet"))
        if len(T) == 0:
            cache[cid] = T
            continue
        D = pnl_dollar.add_dollar_pnl(T)
        cache[cid] = ss.seal_trades(D[D["pnl_dollar_status"] == "ok"])
    T_end = max(pd.to_datetime(d["exit_time"]).max() for d in cache.values() if len(d))
    for s in ss.SPLITS:
        dd = {}
        for cid, D in cache.items():
            dev, _, c = ss.split_trades(D, t0, T_end, s)
            dd[cid] = pm.daily_pnl_from_trades(dev, "pnl_dollar_net", start=t0, end=c)
        ids = sorted(dd)
        M = pd.concat([dd[k].rename(k) for k in ids], axis=1).fillna(0.0).to_numpy()
        p, L = ss.cscv_pbo(M)
        ref = float(S[(S["pool"] == pname) & (S["split"] == s)]["pbo"].iloc[0])
        same = abs(p - ref) < 1e-12
        bad += not same
        print(f"{arm} {pname} {s}: PBO fixed {p:.6f} stored {ref:.6f} equal {same}; logits {len(L)} "
              f"inf {int(np.isinf(L).sum())}", flush=True)
print(f"{arm}: {'ALL EQUAL' if not bad else f'{bad} cells differ'}")
sys.exit(1 if bad else 0)

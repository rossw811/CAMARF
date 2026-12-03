"""
Real-data check for the Tier 2/3 speed fixes (shared membership cache, derived chunksize): run_rolling_eg_pool from the
OLD module file (path given) and the current one on the same seeded sample of real A7 Tier 3 candidate pairs, with the
real gates (rolling ADV, point-in-time S&P 500 membership). Prints wall times and whether every (pair, window) row is
identical (p-value and window end date). Read-only; loads only the sample's symbols (as debug/_profile_tier3_20261202.py).
Run (CachyOS, nice): python debug/_realcheck_rolling_eg_speed_20261202.py <old_module.py> <new_module.py> [n_pairs] [workers]
"""
import importlib.util
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
os.chdir(ROOT)
OLD, NEW = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
WK = int(sys.argv[4]) if len(sys.argv) > 4 else 4
sys.argv = sys.argv[:1] + ["--d18", "exclude"]

from config import Config  # noqa: E402
import rolling_adv_comparison as rac  # noqa: E402
from p2_screen import restricted_glob  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


old, new = load("scan_old", OLD), load("scan_new", NEW)

t = pq.read_table(os.path.join("output", "research", "wrds_deep_history_episodic_scan_tier3_pairs.parquet"),
                  columns=["symbol_a", "symbol_b", "first_qualified_window_end_date"])
idx = np.sort(np.random.default_rng(20261203).choice(t.num_rows, size=N, replace=False))
pairs = t.take(idx).to_pandas().to_dict("records")
del t
syms = {p["symbol_a"] for p in pairs} | {p["symbol_b"] for p in pairs}
new.glob = restricted_glob(syms)
rac.glob = restricted_glob(syms)
close, _ = new.load_wrds_universe(d18_arm="exclude")
ohlcv = rac.load_wrds_universe_ohlcv()
adv = {s: rac.rolling_adv(df, missing_volume="skip") for s, df in ohlcv.items()}
del ohlcv
membership_df, permno_by_symbol = new.load_membership_gate()
lp, _r = new.build_log_prices_and_returns_bounded(close, lookback_years=50)
del close, _r
pairs = [p for p in pairs if p["symbol_a"] in lp.columns and p["symbol_b"] in lp.columns]
kw = dict(adv_by_symbol=adv, membership_df=membership_df, permno_by_symbol=permno_by_symbol, workers=WK, checkpoint_id=None)
out = {}
for name, mod in (("old", old), ("new", new)):
    t0 = time.time()
    flat = mod.run_rolling_eg_pool(pairs, lp, Config.ANALYSIS.EG_MAX_LAG, **kw)
    out[name] = (time.time() - t0, flat)
    print(f"{name}: {len(flat)} (pair, window) rows in {out[name][0]:.1f} s", flush=True)


def frame(f):
    d = pd.DataFrame(f)
    return d.sort_values(["symbol_a", "symbol_b", "window_start"]).reset_index(drop=True)


a, b = frame(out["old"][1]), frame(out["new"][1])
same = (len(a) == len(b) and a[["symbol_a", "symbol_b", "window_start"]].equals(b[["symbol_a", "symbol_b", "window_start"]])
        and (a["pvalue"].to_numpy() == b["pvalue"].to_numpy()).all()
        and (pd.to_datetime(a["window_end_date"]) == pd.to_datetime(b["window_end_date"])).all())
print(f"{len(pairs)} real pairs, {WK} workers: old {out['old'][0]:.1f} s, new {out['new'][0]:.1f} s "
      f"({out['old'][0] / max(out['new'][0], 1e-9):.1f}x); identical rows: {same}")

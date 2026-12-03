"""
Tier 2/3 speed fixes in research/wrds_deep_history_episodic_scan.run_rolling_eg_pool must not change a single result
(2026-12-02; measured first with debug/_profile_tier3_20261202.py on real A7 Tier 3 pairs: the EG test is ~4-10 ms per
task; the time went to (a) pool.map(chunksize=200) on ~200-task batches, so a batch ran on ONE worker, and (b)
sp500_members_asof recomputed in every 500-pair batch, 74% of the parent's task building).
Synthetic universe (random walks + planted cointegrated pairs, a membership table with spells, rolling ADV). Checks:
  1. results equal a reference built from the old semantics (each batch's own membership cache, serial _eg_worker):
     same (pair, window, direction) rows, identical p-values, window dates;
  2. the membership lookup runs once per distinct window end date across ALL batches (shared cache), not per batch;
  3. pool.map gets a chunksize that spreads each batch over the workers (<= ceil(n_tasks / workers));
  4. build_rolling_eg_tasks called with no shared cache behaves as before (other callers unchanged).
Run: python debug/_verify_rolling_eg_pool_speed.py
"""
import math
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.argv = sys.argv[:1] + ["--d18", "exclude"]

import research.wrds_deep_history_episodic_scan as sc  # noqa: E402
import data_wrds  # noqa: E402
from analysis import _eg_worker  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")


rng = np.random.default_rng(7)
W, STEP = 300, 60                                  # small windows so the synthetic run is quick
idx = pd.bdate_range("1990-01-01", periods=1500)
cols = {}
for i in range(24):
    cols[f"S{i}"] = np.cumsum(rng.normal(0, 0.01, len(idx)))
for i in range(0, 8, 2):                            # planted cointegrated pairs
    cols[f"S{i + 1}"] = cols[f"S{i}"] + rng.normal(0, 0.005, len(idx))
lp = pd.DataFrame(cols, index=idx)
lp.iloc[200:230, 3] = np.nan                        # a gap
lp.iloc[:400, 5] = np.nan                           # a late starter
syms = list(lp.columns)
pairs = [{"symbol_a": a, "symbol_b": b} for k, a in enumerate(syms) for b in syms[k + 1:]]
permno = {s: 10000 + i for i, s in enumerate(syms) if i % 7 != 6}      # some unresolved symbols (not gated)
mem = pd.DataFrame({"permno": [10000 + i for i in range(24)],
                    "mbrstartdt": [idx[0] if i % 3 else idx[500] for i in range(24)],
                    "mbrenddt": [idx[-1] if i % 4 else idx[900] for i in range(24)],
                    "is_current": [i % 4 != 0 for i in range(24)]})
adv = {s: pd.Series(np.where(np.arange(len(idx)) > 100 * (i % 5), 5e7, 1e5), index=idx) for i, s in enumerate(syms)}
kw = dict(adv_by_symbol=adv, adv_threshold=1e6, membership_df=mem, permno_by_symbol=permno)

# reference: old semantics -- a fresh membership cache per 50-pair batch, serial EG
ref = {}
for i in range(0, len(pairs), 50):
    tasks, meta = sc.build_rolling_eg_tasks(pairs[i:i + 50], lp, 2, W, STEP, **kw)
    for m, t in zip(meta, tasks):
        row = sc._window_row(m, _eg_worker(t))           # the pool's own per-direction rule
        if row is not None:
            ref[(m[0], m[1], m[2], m[3])] = (row["pvalue"], m[4], m[5])

# new run, counting membership lookups and recording the pool's chunksize
calls, chunks = [], []
real_asof = sc.sp500_members_asof
sc.sp500_members_asof = lambda df, d: (calls.append(d), real_asof(df, d))[1]


class SerialPool:
    def __init__(self, max_workers=None, initializer=None):
        self.max_workers = max_workers

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def map(self, fn, it, chunksize=1):
        it = list(it)
        chunks.append((len(it), chunksize, self.max_workers))
        return [fn(x) for x in it]


real_pool = sc.ProcessPoolExecutor
sc.ProcessPoolExecutor = SerialPool
try:
    flat = sc.run_rolling_eg_pool(pairs, lp, 2, window=W, step=STEP, workers=4, pair_batch_size=50, checkpoint_id=None,
                                  **kw)
finally:
    sc.ProcessPoolExecutor = real_pool
    sc.sp500_members_asof = real_asof

# run_rolling_eg_pool returns max-over-directions rows per (pair, window); rebuild that from the reference
ref_rows = {}
for (a, b, s, d), (p, ws, we) in ref.items():
    if (a, b, s, "ab") in ref and (a, b, s, "ba") in ref:   # the pool keeps a window only with both directions
        k = (a, b, s)
        ref_rows[k] = (max(p, ref_rows[k][0]) if k in ref_rows else p, ws, we)
new_rows = {(r["symbol_a"], r["symbol_b"], r["window_start"]): (r["pvalue"], r.get("window_end_date")) for r in flat}
same = (set(new_rows) == set(ref_rows) and all(new_rows[k][0] == ref_rows[k][0] for k in ref_rows)
        and all(pd.Timestamp(new_rows[k][1]) == pd.Timestamp(ref_rows[k][2]) for k in ref_rows))
check("1 identical results to the old per-batch semantics", same and len(ref_rows) > 50,
      f"{len(new_rows)} vs {len(ref_rows)} (pair, window) rows")
n_dates = len({m for m in calls})
check("2 membership lookup once per distinct window end date across all batches", len(calls) == n_dates,
      f"{len(calls)} calls, {n_dates} distinct dates")
ok3 = bool(chunks) and all(cs <= max(1, math.ceil(n / w)) for n, cs, w in chunks)
check("3 chunksize spreads each batch over the workers", ok3, f"(n_tasks, chunksize, workers) first: {chunks[:3]}")

t_old, m_old = sc.build_rolling_eg_tasks(pairs[:50], lp, 2, W, STEP, **kw)
check("4 build_rolling_eg_tasks without a shared cache unchanged",
      [(m[0], m[1], m[2], m[3]) for m in m_old] == list(ref)[:len(m_old)] and len(t_old) == len(m_old) > 0,
      f"{len(m_old)} tasks")

print(); print(f"{len(PASS)}/{len(PASS) + len(FAIL)} checks passed")
if FAIL:
    print("FAILED:", FAIL); sys.exit(1)

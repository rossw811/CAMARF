"""
Where does Tier 3's time go? (2026-12-02, Ross: "rewrite in C/C++/C#/Rust/Cython if faster, or [stay in] anaconda".)
Measure before rewriting anything. A finished seed's discovery spent 354 of 575 min in Tier 3's rolling EG (9.06M
candidate pairs -> 1.88M (pair, window) tests, both directions). This times, on a seeded random sample of REAL A7 Tier 3
candidate pairs, the three parts of research/wrds_deep_history_episodic_scan.run_rolling_eg_pool, serially:
  1. parent: build_rolling_eg_tasks (gates + segment slicing), with a cProfile breakdown;
  2. parent -> worker transfer: pickling the task tuples;
  3. worker: analysis._eg_worker per task (statsmodels coint).
Loads only the sample's symbols (the scan's own loaders, file listing restricted as in research/p2_screen.py), so it is
light enough to run beside a seed. Read-only; writes nothing but stdout. Serial, so the share is per CPU-second; the
real pool runs part 3 on N workers while part 1 runs on the parent only.
Run (CachyOS, nice): python debug/_profile_tier3_20261202.py [n_pairs]
"""
import cProfile
import io
import os
import pickle
import pstats
import sys
import time

import numpy as np
import pyarrow.parquet as pq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
os.chdir(ROOT)
sys.argv = sys.argv[:1] + [a for a in sys.argv[1:] if a.isdigit()] + ["--d18", "exclude"]

from config import Config  # noqa: E402
import wrds_deep_history_episodic_scan as sc  # noqa: E402
import rolling_adv_comparison as rac  # noqa: E402
from p2_screen import restricted_glob  # noqa: E402
from analysis import _eg_worker  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2000
T3 = os.path.join("output", "research", "wrds_deep_history_episodic_scan_tier3_pairs.parquet")
t = pq.read_table(T3, columns=["symbol_a", "symbol_b", "first_qualified_window_end_date"])
n_all = t.num_rows
idx = np.sort(np.random.default_rng(20261202).choice(n_all, size=N, replace=False))
pairs = t.take(idx).to_pandas().to_dict("records")
del t
syms = {p["symbol_a"] for p in pairs} | {p["symbol_b"] for p in pairs}
print(f"sample {N} of {n_all:,} real A7 Tier 3 candidate pairs; {len(syms)} symbols", flush=True)

sc.glob = restricted_glob(syms)
rac.glob = restricted_glob(syms)
t0 = time.time()
close, _ = sc.load_wrds_universe(d18_arm="exclude")
ohlcv = rac.load_wrds_universe_ohlcv()
adv = {s: rac.rolling_adv(df, missing_volume="skip") for s, df in ohlcv.items()}
del ohlcv
membership_df, permno_by_symbol = sc.load_membership_gate()
log_price_df, _r = sc.build_log_prices_and_returns_bounded(close, lookback_years=50)
del close, _r
pairs = [p for p in pairs if p["symbol_a"] in log_price_df.columns and p["symbol_b"] in log_price_df.columns]
cache = sc._build_symbol_array_cache(log_price_df, syms & set(log_price_df.columns))
print(f"loaded in {time.time() - t0:.0f}s; {len(pairs)} pairs with both legs loaded (dedupe/overlap drops the rest)",
      flush=True)

# 1. parent task building, in the scan's own 500-pair batches: timed plain (the number used), then once under cProfile
#    for the breakdown only (the profiler inflates Python-heavy code)
def build():
    tasks, meta = [], []
    for i in range(0, len(pairs), 500):
        tk, mt = sc.build_rolling_eg_tasks(pairs[i:i + 500], log_price_df, Config.ANALYSIS.EG_MAX_LAG,
                                           adv_by_symbol=adv, array_cache=cache, membership_df=membership_df,
                                           permno_by_symbol=permno_by_symbol)
        tasks += tk; meta += mt
    return tasks, meta


t1 = time.perf_counter()
tasks, meta = build()
build_s = time.perf_counter() - t1
pr = cProfile.Profile()
pr.enable()
build()
pr.disable()

# 2. pickling (what pool.map sends to workers)
t2 = time.perf_counter()
nbytes = sum(len(pickle.dumps(x, protocol=pickle.HIGHEST_PROTOCOL)) for x in tasks)
pickle_s = time.perf_counter() - t2

# 3. worker EG, serial; cap at 600 tasks and scale (each task is the same shape)
sc._limit_worker_blas_threads()
k = min(len(tasks), 600)
sub = [tasks[j] for j in np.random.default_rng(1).choice(len(tasks), size=k, replace=False)] if k else []
t3 = time.perf_counter()
for x in sub:
    _eg_worker(x)
eg_s_per_task = (time.perf_counter() - t3) / k if k else float("nan")

n_tasks = len(tasks)
print(f"\n{len(pairs)} pairs -> {n_tasks} EG tasks ({n_tasks / max(len(pairs), 1):.3f} per pair; real run "
      f"3,752,776 / 9,062,110 = {3752776 / 9062110:.3f})")
print(f"1 parent build : {build_s:8.2f} s  = {1e3 * build_s / len(pairs):.3f} ms/pair")
print(f"2 pickling     : {pickle_s:8.2f} s  ({nbytes / max(n_tasks, 1) / 1e3:.1f} kB/task)")
print(f"3 EG worker    : {eg_s_per_task * 1e3:8.2f} ms/task (serial, {k} tasks timed)")
W = Config.RUNTIME.N_WORKERS
est_build = 9062110 * build_s / len(pairs) / 60
est_pickle = 9062110 * pickle_s / len(pairs) / 60
est_eg = 3752776 * eg_s_per_task / 60
print(f"\nscaled to the real Tier 3 (9,062,110 pairs, 3,752,776 tasks; {W} workers):")
print(f"  parent build {est_build:6.0f} min (serial, workers idle meanwhile)")
print(f"  pickling     {est_pickle:6.0f} min (parent)")
print(f"  EG           {est_eg:6.0f} CPU-min -> {est_eg / W:6.0f} min on {W} workers")
print(f"  sum (no overlap, as the code runs) ~{est_build + est_pickle + est_eg / W:.0f} min vs 354 min measured")
# 4. the pool's chunking: run_rolling_eg_pool maps each 500-pair batch (~0.41 tasks/pair -> ~200 tasks) with
#    chunksize=200, so a batch may go to ONE worker. Same tasks, 4 workers: chunksize 200 vs ceil(n / 4); results must
#    be identical (pool.map keeps task order either way).
if "--pool" in sys.argv or os.environ.get("PROFILE_POOL"):
    import math
    from concurrent.futures import ProcessPoolExecutor
    batch = tasks[:200]
    out = {}
    with ProcessPoolExecutor(max_workers=4, initializer=sc._limit_worker_blas_threads) as pool:
        list(pool.map(_eg_worker, batch[:8], chunksize=2))           # warm the workers up
        for cs in (200, math.ceil(len(batch) / 4)):
            t4 = time.perf_counter()
            out[cs] = list(pool.map(_eg_worker, batch, chunksize=cs))
            print(f"4 pool, {len(batch)} tasks, chunksize {cs:3d}: {time.perf_counter() - t4:6.2f} s", flush=True)
    a, b = out.values()
    same = all(x["pvalue"] == y["pvalue"] and (x["hedge_ratio"] == y["hedge_ratio"] or
                                                 (np.isnan(x["hedge_ratio"]) and np.isnan(y["hedge_ratio"])))
               for x, y in zip(a, b))
    print(f"  identical p-values and hedge ratios: {same}", flush=True)
s = io.StringIO()
pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(18)
print("\nparent build, cProfile by cumulative time:\n" + "\n".join(s.getvalue().splitlines()[:45]))

"""
Benchmark: EigenportfolioDecomposer._eigendecompose CPU (numpy eigh) vs GPU (cupy eigh) at real problem sizes
(CLAUDE.md GPU rule, condition 1 "measured faster" and condition 2 "identical decisions"). Queued 2026-11-12
("eigendecomposition GPU benchmark at real sizes pending"). Run on CachyOS only; nothing else running.

Matrices: correlation of a K-factor model with T observations (eigh cost depends on N, not the content), so the MP
factor count K is a real, non-trivial decision. Sizes: 500 (absorption-ratio scale), 1,660 (S&P 1500 production run),
5,000, 10,000, 17,324 (the N the chunked correlation proof used), 20,000. 44,700 (full universe) does not fit: the
float64 matrix alone is 16 GB = all of the GPU's VRAM.
Reports per N: CPU / GPU wall time (median of reps; GPU timed incl. host->device and device->host copies, as the
production function does), speedup, K CPU vs GPU, max |eigenvalue diff|, closest eigenvalue's distance to lambda_plus.
Output: output/research/bench_eigh_gpu_vs_cpu_20261201.parquet
"""
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from analysis import EigenportfolioDecomposer as E  # noqa: E402
import gpu_backend  # noqa: E402

SIZES = (500, 1660, 5000, 10000, 17324, 20000)


def corr_matrix(n, t, k, rng):
    F = rng.standard_normal((k, t))
    B = rng.standard_normal((n, k)) * rng.uniform(0.2, 1.0, (n, 1))
    X = B @ F + rng.standard_normal((n, t))
    return np.corrcoef(X).astype(np.float64)


def timed(fn, reps):
    ts, out = [], None
    for _ in range(reps):
        t0 = time.perf_counter()
        out = fn()
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts)), out


def main():
    if not gpu_backend.should_use_gpu(10_000):
        print("SKIPPED: no usable GPU here")
        return
    rng = np.random.default_rng(20261201)
    rows = []
    for n in SIZES:
        t = max(2 * n, 2520)
        C = corr_matrix(n, t, 10, rng)
        reps = 3 if n <= 5000 else 1
        E._eigendecompose(C[:64, :64], t, use_gpu=True)                      # warm up cupy / cusolver
        tc, (wc, vc, lp, kc) = timed(lambda: E._eigendecompose(C, t, use_gpu=False), reps)
        tg, (wg, vg, _, kg) = timed(lambda: E._eigendecompose(C, t, use_gpu=True), reps)
        r = {"n": n, "t": t, "cpu_s": tc, "gpu_s": tg, "speedup": tc / tg, "K_cpu": kc, "K_gpu": kg,
             "max_abs_eig_diff": float(np.max(np.abs(wc - wg))), "min_gap_to_lambda_plus": float(np.min(np.abs(wc - lp))),
             "lambda_plus": lp}
        rows.append(r)
        print({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
        del C, vc, vg
    D = pd.DataFrame(rows)
    D.to_parquet(os.path.join(ROOT, "output", "research", "bench_eigh_gpu_vs_cpu_20261201.parquet"))
    print(D.round(4).to_string(index=False))


if __name__ == "__main__":
    main()

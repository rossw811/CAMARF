"""Synthetic proof for research/a8_delay_check_robustness.py.

1. clustered_mean_se equals the CR1 pair-clustered SE written out by hand (sum over pairs of the squared summed
   residuals / n^2, times G/(G-1)), and equals the plain iid SE when every pair has one trade (up to G/(G-1) vs
   n/(n-1), which coincide when G = n).
2. clustered_mean_se is larger than the iid SE when trades within a pair share a common shock (the reason to cluster).
3. arm_difference: mean difference and sqrt(se1^2 + se2^2) of two independent arms.
4. without_top_pairs drops exactly the k pairs with the largest summed same-day gross P&L and averages the rest.
5. matched-only: rows with late_ok == False are excluded from every statistic.
6. A single-pair arm reports NaN SE (no between-pair variation), not 0.
Run: python debug/_verify_a8_delay_check_robustness.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "research")]
import a8_delay_check_robustness as R  # noqa: E402

RES = []


def check(name, ok, detail=""):
    RES.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


rng = np.random.default_rng(11)

# 1. CR1 by hand
n, G = 300, 12
pairs = rng.integers(0, G, n)
d = rng.normal(0, 5, n) + np.array([rng.normal(0, 8) for _ in range(G)])[pairs]
m = d.mean()
S = pd.Series(d - m).groupby(pairs).sum()
hand = np.sqrt((S ** 2).sum() / n ** 2 * G / (G - 1))
got_m, got_se, got_G, got_n = R.clustered_mean_se(d, pairs)
check("1 CR1 equals the hand formula", np.isclose(got_se, hand, rtol=0, atol=1e-12) and np.isclose(got_m, m),
      f"{got_se:.6f} vs {hand:.6f}")
x = rng.normal(0, 3, 50)
_, se1, _, _ = R.clustered_mean_se(x, np.arange(50))
check("1b one trade per pair -> iid SE", np.isclose(se1, x.std(ddof=1) / np.sqrt(50), rtol=0, atol=1e-12),
      f"{se1:.6f} vs {x.std(ddof=1) / np.sqrt(50):.6f}")

# 2. common within-pair shock inflates the SE
_, se_cl, _, _ = R.clustered_mean_se(d, pairs)
check("2 clustered > iid under a pair shock", se_cl > d.std(ddof=1) / np.sqrt(n) * 1.5,
      f"{se_cl:.3f} vs iid {d.std(ddof=1) / np.sqrt(n):.3f}")

# 3. difference of independent arms
a = R.arm_difference((-4.0, 6.0), (-5.5, 3.0))
check("3 arm difference", np.isclose(a[0], 1.5) and np.isclose(a[1], np.sqrt(45.0)), str(a))

# 4/5. top-pair exclusion on matched trades
T = pd.DataFrame({
    "pool": "pit_k1", "arm": "mixed",
    "symbol_a": ["P1"] * 3 + ["P2"] * 3 + ["P3"] * 3 + ["P4"] * 3,
    "symbol_b": "Z",
    "pnl_dollar_gross": [100.0, 100, 100, 50, 50, 50, -10, -10, -10, 5, 5, 5],
    "late_gross": [90.0, 90, 90, 40, 40, 40, -20, -20, -20, 0, 0, 0],
    "late_ok": True})
T.loc[11, "late_ok"] = False          # unmatched: must not count anywhere
T.loc[11, "pnl_dollar_gross"] = 1e6   # would make P4 the top pair if it counted
r = R.without_top_pairs(T, k=2)
check("4 drops the 2 largest pairs (P1, P2)", r["dropped"] == ["P1/Z", "P2/Z"], str(r["dropped"]))
check("4b rest mean same-day / delayed / n", np.isclose(r["mean_same"], (-30 + 10) / 5)
      and np.isclose(r["mean_late"], -60 / 5) and r["n"] == 5, str(r))
st = R.arm_stats(T)
row = st[(st["pool"] == "pit_k1") & (st["arm"] == "mixed")].iloc[0]
check("5 matched only in arm_stats", row["n"] == 11 and np.isclose(row["mean_diff"], (9 * -10 + 2 * -5) / 11), str(row.to_dict()))

# 6. one pair -> NaN SE
_, se_one, _, _ = R.clustered_mean_se(np.array([1.0, 2.0, 3.0]), np.array([0, 0, 0]))
check("6 single pair -> NaN SE", np.isnan(se_one), str(se_one))

print(f"\n{sum(RES)}/{len(RES)} passed")
sys.exit(0 if all(RES) else 1)

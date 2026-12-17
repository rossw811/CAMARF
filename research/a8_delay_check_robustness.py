"""Pair-clustered standard errors and top-pair concentration for the one-day-delayed check (C-015). Descriptive,
post hoc; reads research/a8_delay_check.py's unique-trades file only and changes nothing upstream.

Until 2026-12-17 these C-015 numbers (registry, draft s4.3) were computed by hand on 2026-12-06; this script is the
committed code that produces them (rule: every paper number comes from committed code).

On matched trades (late_ok: priced on both the same-day and the next-close basis), whole sealed-clean period:
  1. per (pool, arm): mean per-trade gross change d = late_gross - pnl_dollar_gross, with the CR1 pair-clustered SE
     (pairs = symbol_a/symbol_b; trades of one pair share shocks, so the iid SE understates the uncertainty);
  2. mixed minus US-US (us_us_gated) difference, SE = sqrt(se_mixed^2 + se_usus^2) (disjoint pairs, independent);
  3. concentration: mean same-day and delayed gross $/trade of the mixed arm without its top k pairs, top = largest
     summed same-day gross P&L (k = 1, 3, 5).
Usage: python research/a8_delay_check_robustness.py
Writes output/research/a8_delay_check_robustness.parquet
Check: debug/_verify_a8_delay_check_robustness.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "research")]

IN_TRADES = os.path.join(ROOT, "output", "research", "a8_delay_check_trades.parquet")
OUT = os.path.join(ROOT, "output", "research", "a8_delay_check_robustness.parquet")
TRADE_KEY = ["symbol_a", "symbol_b", "entry_time", "exit_time", "side"]   # = a8_delay_check.TRADE_KEY
TOPS = (1, 3, 5)


def clustered_mean_se(x, clusters):
    """Mean of x and its CR1 cluster-robust SE: sqrt(sum_g (sum_{i in g} (x_i - mean))^2 / n^2 * G / (G - 1)).
    NaN SE when there is only one cluster. Returns (mean, se, G, n)."""
    x = np.asarray(x, float)
    n = len(x)
    m = float(x.mean()) if n else np.nan
    S = pd.Series(x - m).groupby(np.asarray(clusters)).sum()
    G = len(S)
    se = float(np.sqrt((S.to_numpy() ** 2).sum() / n ** 2 * G / (G - 1))) if G > 1 else np.nan
    return m, se, G, n


def arm_difference(a, b):
    """(mean_a - mean_b, sqrt(se_a^2 + se_b^2)) for two arms on disjoint pairs."""
    return a[0] - b[0], float(np.sqrt(a[1] ** 2 + b[1] ** 2))


def _matched(T: pd.DataFrame) -> pd.DataFrame:
    M = T[T["late_ok"].astype(bool)].copy()
    M["pair"] = M["symbol_a"].astype(str) + "/" + M["symbol_b"].astype(str)
    M["d"] = M["late_gross"] - M["pnl_dollar_gross"]
    return M


def arm_stats(T: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (pool, arm), x in _matched(T).groupby(["pool", "arm"]):
        m, se, G, n = clustered_mean_se(x["d"].to_numpy(), x["pair"].to_numpy())
        rows.append({"pool": pool, "arm": arm, "n": n, "n_pairs": G, "mean_same": float(x["pnl_dollar_gross"].mean()),
                     "mean_late": float(x["late_gross"].mean()), "mean_diff": m, "se_diff_cluster": se,
                     "se_diff_iid": float(x["d"].std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan})
    return pd.DataFrame(rows)


def without_top_pairs(T: pd.DataFrame, k: int, arm: str = "mixed") -> dict:
    M = _matched(T)
    M = M[M["arm"] == arm]
    tot = M.groupby("pair")["pnl_dollar_gross"].sum().sort_values(ascending=False, kind="mergesort")
    top = list(tot.index[:k])
    R = M[~M["pair"].isin(top)]
    return {"dropped": top, "n": len(R), "mean_same": float(R["pnl_dollar_gross"].mean()) if len(R) else np.nan,
            "mean_late": float(R["late_gross"].mean()) if len(R) else np.nan}


def main():
    import parquet_io
    T = parquet_io.read_parquet(IN_TRADES)
    dup = int(T.duplicated(["pool"] + TRADE_KEY).sum())
    if dup:
        raise SystemExit(f"{IN_TRADES}: {dup} duplicate trades -- not a8_delay_check's unique-trades file")
    A = arm_stats(T)
    rows = [dict(r, kind="arm") for r in A.to_dict("records")]
    for pool in sorted(T["pool"].unique()):
        P = A[A["pool"] == pool].set_index("arm")
        if {"mixed", "us_us_gated"} <= set(P.index):
            diff, se = arm_difference(tuple(P.loc["mixed", ["mean_diff", "se_diff_cluster"]]),
                                      tuple(P.loc["us_us_gated", ["mean_diff", "se_diff_cluster"]]))
            rows.append({"kind": "mixed_minus_us_us", "pool": pool, "arm": "mixed-us_us_gated",
                         "mean_diff": diff, "se_diff_cluster": se})
        for k in TOPS:
            r = without_top_pairs(T[T["pool"] == pool], k)
            rows.append({"kind": f"mixed_without_top{k}", "pool": pool, "arm": "mixed", "n": r["n"],
                         "mean_same": r["mean_same"], "mean_late": r["mean_late"], "dropped": ", ".join(r["dropped"])})
    out = pd.DataFrame(rows)
    parquet_io.write_parquet_atomic(out, OUT) if hasattr(parquet_io, "write_parquet_atomic") else out.to_parquet(OUT)
    pd.set_option("display.width", 220)
    pd.set_option("display.max_colwidth", 120)
    print(out.round(2).to_string(index=False))
    print(f"wrote {OUT} ({len(out)} rows)")


if __name__ == "__main__":
    main()

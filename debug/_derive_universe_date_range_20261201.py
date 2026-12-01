"""Paper section 2: the date range of the discovery universe, re-derived through the production loader.

Calls research/wrds_deep_history_episodic_scan.load_wrds_universe (the loader the A7 discovery run used, d18_arm
"exclude") and reports, over the deduplicated series: the earliest and latest non-NaN date, quantiles of each
series' first date, and the same for the series with >= 756 bars (the scan's history gate). Writes
output/research/universe_date_range_20261201.parquet (one row per series: symbol, first, last, n_bars).
Run on CachyOS (needs the WRDS cache; RAM-heavy): .venv/bin/python debug/_derive_universe_date_range_20261201.py
"""
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
os.chdir(ROOT)

from wrds_deep_history_episodic_scan import load_wrds_universe  # noqa: E402

OUT = os.path.join(ROOT, "output", "research", "universe_date_range_20261201.parquet")
MIN_BARS = 756   # the scan's overlapping-history gate (log line "symbols have >=756 bars")


def main():
    uni = load_wrds_universe(d18_arm="exclude")
    rows = []
    for sym, px in uni.items():
        s = px.dropna()
        if s.empty:
            continue
        rows.append({"symbol": sym, "first": pd.Timestamp(s.index.min()), "last": pd.Timestamp(s.index.max()),
                     "n_bars": int(len(s))})
    df = pd.DataFrame(rows)
    df.to_parquet(OUT, index=False)
    print(f"series with data: {len(df)} (loader returned {len(uni)})")
    for label, d in (("all", df), (f">={MIN_BARS} bars", df[df["n_bars"] >= MIN_BARS])):
        q = d["first"].quantile([0.0, 0.1, 0.5, 0.9]).dt.date.tolist()
        print(f"[{label}] n={len(d)} earliest={d['first'].min().date()} latest={d['last'].max().date()} "
              f"first-date q0/q10/q50/q90={q}")
    late = df[df["last"] >= pd.Timestamp("2026-01-01")]
    print(f"series with any row on/after 2026-01-01 (seal check, must be 0): {len(late)}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()

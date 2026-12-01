"""Paper section 2: the date range of the discovery universe, re-derived through the production loader.

Calls research/wrds_deep_history_episodic_scan.load_wrds_universe (the loader the A7 discovery run used, d18_arm
"exclude") and reports, over the deduplicated series: the earliest and latest non-NaN date, quantiles of each
series' first date, and the same for the series with >= 756 bars (the scan's history gate). Writes
output/research/universe_date_range_20261201.parquet (one row per series: symbol, first, last, n_bars).
Run on CachyOS (needs the WRDS cache; RAM-heavy): .venv/bin/python debug/_derive_universe_date_range_20261201.py
"""
import os
import sys
from datetime import datetime

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
os.chdir(ROOT)

from wrds_deep_history_episodic_scan import load_wrds_universe  # noqa: E402

OUT = os.path.join(ROOT, "output", "research", "universe_date_range_20261201.parquet")
MIN_BARS = 756   # the scan's overlapping-history gate (log line "symbols have >=756 bars")


def main():
    uni, split_only = load_wrds_universe(d18_arm="exclude")
    rows = []
    for sym, px in uni.items():
        s = px.dropna()
        if s.empty:
            continue
        f = os.path.join(ROOT, "output", "cache", "wrds", f"{sym}_1D.parquet")
        rows.append({"symbol": sym, "first": pd.Timestamp(s.index.min()), "last": pd.Timestamp(s.index.max()),
                     "n_bars": int(len(s)), "compustat_global": sym in split_only,
                     # local time, to compare with the A7 log's local timestamps
                     "file_mtime": pd.Timestamp(datetime.fromtimestamp(os.path.getmtime(f))) if os.path.exists(f)
                     else pd.NaT})
    df = pd.DataFrame(rows)
    df.to_parquet(OUT, index=False)
    print(f"series with data: {len(df)} (loader returned {len(uni)}; Compustat Global {int(df['compustat_global'].sum())})")
    # the A7 discovery run loaded the cache from 2026-11-02 20:34 (CachyOS local time; 46,218 series then). Files written
    # later are new or repaired since -- listed, not filtered (a repaired file was in the A7 load).
    a7 = pd.Timestamp("2026-11-02 20:34")
    late = df[df["file_mtime"] > a7].sort_values("file_mtime")
    print(f"files modified after the A7 discovery load: {len(late)}")
    print(late.head(30).to_string(index=False))
    for label, d in (("all", df), (f">={MIN_BARS} bars", df[df["n_bars"] >= MIN_BARS]),
                     ("CRSP", df[~df["compustat_global"]]), ("Compustat Global", df[df["compustat_global"]])):
        q = d["first"].quantile([0.0, 0.1, 0.5, 0.9]).dt.date.tolist()
        print(f"[{label}] n={len(d)} earliest={d['first'].min().date()} latest={d['last'].max().date()} "
              f"first-date q0/q10/q50/q90={q}")
    sealed = df[df["last"] >= pd.Timestamp("2026-01-01")]
    print(f"series with any row on/after 2026-01-01 (seal check, must be 0): {len(sealed)}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()

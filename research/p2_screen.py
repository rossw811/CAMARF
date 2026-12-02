"""
Share-class pairs through the real screen -- pre-registered: docs/PREREGISTRATION_P2_SCREEN_2026-12-02.md (committed
389fedf9 before any p-value). Descriptive, one run.

The 12 P2 gated same-claim share-class pairs go through the discovery scan's OWN window code
(wrds_deep_history_episodic_scan.run_rolling_eg_pool: 2,520-bar windows, step 252, both directions, max p) with the
same-company rule off, in two arms: "gated" (rolling-ADV and point-in-time S&P 500 membership gates, as run) and
"ungated" (test only). Each window's p is compared with the A7 Tier 3 BH cutoff (largest rejected p in the real
windows file). Prices and volume come from the scan's own loaders with their file listing restricted to the 24 legs
(every per-file rule unchanged); windows are cut from each pair's own both-finite dates, so the restriction does not
change any window. Not checked: whether the full universe's calendar would add NaN-only dates that change gap handling
(BUG-D125 open question) -- disclosed with the result.
Outputs: output/research/p2_screen_windows.parquet (one row per arm x pair x window), p2_screen_pairs.parquet.
Run (CachyOS): python research/p2_screen.py
"""
import glob as _glob
import os
import sys
import types

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
os.chdir(ROOT)

import parquet_io  # noqa: E402
from config import Config  # noqa: E402

R_DIR = os.path.join("output", "research")
SRC = os.path.join(ROOT, "output", "cache", "wrds")


def family_pairs():
    """The 12 gated P2 pairs as (label_a, label_b), from the same function the P2 real run uses."""
    from p2_share_class_real import family_legs
    fams, labels = family_legs(SRC)
    pairs = set()
    for _, ps in fams["gated"].items():
        for a, b in ps:
            pairs.add(tuple(sorted((labels[a], labels[b]))))
    return sorted(pairs)


def restricted_glob(keep: set):
    """A stand-in for the glob module whose glob() keeps only *_1D.parquet files of the `keep` labels."""
    def g(pattern, *a, **k):
        return [f for f in _glob.glob(pattern, *a, **k) if os.path.basename(f)[:-len("_1D.parquet")] in keep]
    return types.SimpleNamespace(glob=g)


def window_corr(log_price_df, a, b, rows):
    """|corr| of daily log returns inside each tested window (the pair's own both-finite dates, as the scan cuts them)."""
    la, lb = log_price_df[a].to_numpy(float), log_price_df[b].to_numpy(float)
    m = np.isfinite(la) & np.isfinite(lb)
    ra, rb = np.diff(la[m]), np.diff(lb[m])
    W = Config_window()
    out = []
    for r in rows:
        s = int(r["window_start"])
        x, y = ra[s:s + W - 1], rb[s:s + W - 1]
        out.append(float(abs(np.corrcoef(x, y)[0, 1])) if len(x) > 2 else np.nan)
    return out


def Config_window():
    import wrds_deep_history_episodic_scan as sc
    return sc.EPISODIC_WINDOW_BARS


def main():
    import wrds_deep_history_episodic_scan as sc
    import rolling_adv_comparison as rac
    pairs = family_pairs()
    legs = {x for p in pairs for x in p}
    print(f"{len(pairs)} pairs, {len(legs)} legs: {pairs}", flush=True)
    W3 = parquet_io.read_parquet(os.path.join(R_DIR, "wrds_deep_history_episodic_scan_tier3_windows.parquet"),
                                 columns=["pvalue", "fdr_rejected"])
    cutoff = float(W3.loc[W3["fdr_rejected"].astype(bool), "pvalue"].max())
    print(f"A7 Tier 3 cutoff {cutoff:.6g} ({int(W3['fdr_rejected'].sum())} of {len(W3):,} windows rejected)", flush=True)
    del W3
    sc.glob = restricted_glob(legs)
    rac.glob = restricted_glob(legs)
    close, _ = sc.load_wrds_universe(d18_arm="exclude")
    if set(close) != legs:
        raise SystemExit(f"loaded {sorted(set(close))} != legs {sorted(legs)} (missing {sorted(legs - set(close))})")
    ohlcv = rac.load_wrds_universe_ohlcv()
    adv = {s: rac.rolling_adv(df, missing_volume="skip") for s, df in ohlcv.items()}
    membership_df, permno_by_symbol = sc.load_membership_gate()
    log_price_df, _ret = sc.build_log_prices_and_returns_bounded(close, lookback_years=50)
    P = [{"symbol_a": a, "symbol_b": b} for a, b in pairs]
    rows = []
    for arm, kw in (("gated", dict(adv_by_symbol=adv, membership_df=membership_df, permno_by_symbol=permno_by_symbol)),
                    ("ungated", {})):
        flat = sc.run_rolling_eg_pool(P, log_price_df, Config.ANALYSIS.EG_MAX_LAG, workers=2, checkpoint_id=None, **kw)
        for (a, b) in pairs:
            pr = [r for r in flat if {r["symbol_a"], r["symbol_b"]} == {a, b}]
            pr.sort(key=lambda r: int(r["window_start"]))
            cs = window_corr(log_price_df, a, b, pr) if pr else []
            for r, c in zip(pr, cs):
                rows.append({"arm": arm, "symbol_a": a, "symbol_b": b, "window_start": int(r["window_start"]),
                             "window_end_date": r.get("window_end_date"), "pvalue": float(r["pvalue"]),
                             "abs_corr": c, "passes_corr_prefilter": bool(c >= Config.UNIVERSE.MIN_PEARSON_CORR),
                             "below_cutoff": bool(r["pvalue"] <= cutoff)})
        print(f"[{arm}] {len(flat)} windows", flush=True)
    Wd = pd.DataFrame(rows)
    Wd["cutoff"] = cutoff
    S = []
    for arm in ("gated", "ungated"):
        for a, b in pairs:
            g = Wd[(Wd["arm"] == arm) & (Wd["symbol_a"] == a) & (Wd["symbol_b"] == b)] if len(Wd) else Wd
            n = len(g); k = int(g["below_cutoff"].sum()) if n else 0
            S.append({"arm": arm, "symbol_a": a, "symbol_b": b, "n_windows_tested": n, "n_below_cutoff": k,
                      "confirmed_k1": k >= 1, "confirmed_k2": k >= 2,
                      "min_p": float(g["pvalue"].min()) if n else np.nan,
                      "median_p": float(g["pvalue"].median()) if n else np.nan})
    S = pd.DataFrame(S)
    Wd.to_parquet(os.path.join(R_DIR, "p2_screen_windows.parquet"), index=False)
    S.to_parquet(os.path.join(R_DIR, "p2_screen_pairs.parquet"), index=False)
    print(S.to_string(index=False))
    for arm in ("gated", "ungated"):
        s = S[S["arm"] == arm]; t = s[s["n_windows_tested"] > 0]
        print(f"[{arm}] testable pairs {len(t)} of {len(s)}; confirmed k1 {int(t['confirmed_k1'].sum())}, "
              f"k2 {int(t['confirmed_k2'].sum())}")


if __name__ == "__main__":
    main()

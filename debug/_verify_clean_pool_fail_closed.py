"""
Fail-closed pool cleaning and E1 scoring (council 2026-12-01 code lens R2; re-derived 2026-12-01, Development.md).
Written before the fix. Checks:
  1. cache_keyed_by_timeframe: clean_pool's return cache was keyed by symbol only, so a leg first loaded at 1D was
     reused for a 1h pair; daily and hourly timestamps never overlap -> identity share NaN -> pair kept unchecked
     (real A7/A8 k1 pool: CMS/PPL, CMI/FTV, ALGN/UPS, ALGN/FDX, ALGN/TER). An identical 1h pair must be caught even
     when one leg appeared earlier in a 1D pair.
  2. unloadable_leg_dropped: a pair whose identity check cannot run (leg missing, or < MIN_COMMON common returns) is
     removed and counted as `identity_unchecked`, never kept.
  3. no_company_id_dropped: a pair with a leg that has no company id (BUG-D124: same_company() is False for unmapped
     labels) is removed and counted as `company_unknown` -- the D15 rule (unresolved != eligible) for company identity.
  4. ordinary_pair_kept: two mapped, loadable, different companies are kept (no over-correction).
  5. e1_missing_pool_raises: placebo_discovery_e1.score() raises when a pool file is missing (it scored every plant
     as not found).
Run: python debug/_verify_clean_pool_fail_closed.py
"""
import os
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")


def _series(tf, seed, n=300):
    rng = np.random.default_rng(seed)
    if tf == "1D":
        idx = pd.bdate_range("2020-01-01", periods=n)
    else:
        idx = pd.date_range("2024-01-02 14:30", periods=n, freq="h")
    return pd.DataFrame({"close": 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))}, index=idx)


def run_clean(P, loader, ids):
    import research.clean_pool_identity_pairs as cp
    import episodic_pairs_adapter as epa
    saved = (epa._load_symbol, cp.build_company_ids, cp.parquet_io.read_parquet, cp.load_dlc_sides, cp.structural_pair)
    try:
        epa._load_symbol = loader
        cp.build_company_ids = lambda labels: {str(l): ids.get(str(l)) for l in labels}
        # inside clean_pool the only parquet reads are the label map (D15) and the CCM link: empty stand-ins
        cp.parquet_io.read_parquet = lambda p, *a, **k: pd.DataFrame({"label": [], "permno": []})
        cp.load_dlc_sides = lambda *a, **k: {}
        cp.structural_pair = lambda a, b: False
        return cp.clean_pool(P, 1, {})
    finally:
        epa._load_symbol, cp.build_company_ids, cp.parquet_io.read_parquet, cp.load_dlc_sides, cp.structural_pair = saved


def main():
    hourly_x = _series("1h", 7)
    data = {("AAA", "1D"): _series("1D", 1), ("AAA", "1h"): hourly_x, ("BBB", "1h"): hourly_x.copy(),
            ("CCC", "1D"): _series("1D", 3), ("DDD", "1D"): _series("1D", 4), ("EEE", "1D"): _series("1D", 5),
            ("FFF", "1D"): _series("1D", 6)}
    loader = lambda s, tf, preloaded=None: data.get((s, tf))
    ids = {s: frozenset({f"permco:{i}"}) for i, s in enumerate(["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG"])}
    ids["UNMAPPED"] = None
    P = pd.DataFrame({"symbol_a": ["AAA", "AAA", "CCC", "EEE", "FFF"],
                      "symbol_b": ["CCC", "BBB", "GGG", "UNMAPPED", "DDD"],
                      "tf_label": ["1D", "1h", "1D", "1D", "1D"]})
    data[("UNMAPPED", "1D")] = _series("1D", 9)
    C, rows = run_clean(P, loader, ids)
    R = pd.DataFrame(rows).set_index(["symbol_a", "symbol_b"])
    kept = set(zip(C["symbol_a"], C["symbol_b"]))
    check("cache_keyed_by_timeframe", ("AAA", "BBB") not in kept and bool(R.loc[("AAA", "BBB"), "identity"]),
          R.loc[("AAA", "BBB"), ["identical_share", "n_common"]].to_dict())
    check("unloadable_leg_dropped", ("CCC", "GGG") not in kept
          and bool(R.loc[("CCC", "GGG")].get("identity_unchecked", False)), R.loc[("CCC", "GGG")].to_dict())
    check("no_company_id_dropped", ("EEE", "UNMAPPED") not in kept
          and bool(R.loc[("EEE", "UNMAPPED")].get("company_unknown", False)), R.loc[("EEE", "UNMAPPED")].to_dict())
    check("ordinary_pair_kept", ("AAA", "CCC") in kept and ("FFF", "DDD") in kept, sorted(kept))

    import placebo_discovery_e1 as e1
    with tempfile.TemporaryDirectory() as d:
        pd.DataFrame({"plant": ["PL1"], "base": ["AAA"], "arm": ["us"], "half_life": [5.0], "spread_sd": [0.05],
                      "episode_years": [np.nan]}).to_parquet(os.path.join(d, "_e1_plants.parquet"))
        pd.DataFrame({"symbol_a": ["AAA"], "symbol_b": ["PL1"], "pvalue": [1e-6], "fdr_rejected": [True]}).to_parquet(
            os.path.join(d, "wrds_deep_history_episodic_scan_tier3_windows.parquet"))
        pd.DataFrame({"symbol_a": ["AAA"], "symbol_b": ["PL1"], "tf_label": ["1D"], "arm": ["us_us_gated"]}).to_parquet(
            os.path.join(d, "purity_pairs_pit_k1_clean.parquet"))       # k2 deliberately missing
        try:
            e1.score(d, d)
            check("e1_missing_pool_raises", False, "score() ran with purity_pairs_pit_k2_clean.parquet missing")
        except FileNotFoundError as e:
            check("e1_missing_pool_raises", "k2" in str(e), str(e)[:120])
    finish()


def finish():
    print(); print(f"{len(PASS)}/{len(PASS) + len(FAIL)} checks passed")
    if FAIL:
        print("FAILED:", FAIL); sys.exit(1)


if __name__ == "__main__":
    main()

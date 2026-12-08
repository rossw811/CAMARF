"""Synthetic proof for research/placebo_e1_pool_seeds.py.

1. False-share mean and 95% interval equal a hand t computation (n - 1 df).
2. Real tail rate = real windows at the cutoff / real windows; "inside the range" and the count of seeds at or above it
   are right, including a real rate exactly on the range's edge.
3. Batches are reported separately and agree with a hand split.
4. Recovery counts (found | tested, found of all, episodic by length) equal hand counts.
5. A seed directory missing a score file raises (it must not drop out of the pool silently).
6. Seeds scored against different real runs raise.
Run: python debug/_verify_placebo_e1_pool_seeds.py
"""
import os
import shutil
import sys
import tempfile

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
import placebo_e1_pool_seeds as P  # noqa: E402

RES = []


def check(name, ok, detail=""):
    RES.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


def make_seed(root, seed, fs, rate, real=(1000, 5), cutoff=2e-5, rec=None, skip=None):
    d = os.path.join(root, f"v2c_seed{seed}")
    os.makedirs(d)
    F = pd.DataFrame([{"arm": a, "cutoff": cutoff, "n_real_windows": real[0], "n_real_at_cutoff": real[1],
                       "placebo_rate": rate[a], "est_false": np.nan, "false_share": fs[a]} for a in fs])
    rec = rec if rec is not None else pd.DataFrame([{"pool": "k1", "arm": "us", "half_life": 5, "spread_sd": 0.05,
                                                     "episode_years": np.nan, "tested": True, "found": True}])
    files = {"false_share": F, "recovery": rec, "placebo_rates": pd.DataFrame({"arm": list(fs)}),
             "pool": pd.DataFrame({"pool": ["k1"]})}
    for n, D in files.items():
        if n != skip:
            D.to_parquet(os.path.join(d, f"_e1_score_{n}.parquet"))


tmp = tempfile.mkdtemp()
try:
    # 1-3
    root = os.path.join(tmp, "a")
    fsx = {"20260101": 0.2, "20260102": 0.4, "20260103": 0.3, "20260104": 0.9}
    rt = {"20260101": 0.004, "20260102": 0.005, "20260103": 0.006, "20260104": 0.008}
    for s in fsx:
        make_seed(root, s, {"us": fsx[s]}, {"us": rt[s]})
    dirs = P.seed_dirs(root)
    S = P.per_seed(dirs)
    batches = P.parse_batches(["20260101-20260102", "20260103-20260104"], list(dirs))
    M = P.summarize(S, batches).set_index("group")
    x = np.array(list(fsx.values()))
    h = stats.t.ppf(0.975, 3) * x.std(ddof=1) / 2
    r = M.loc["all"]
    check("1 mean and t interval", np.isclose(r["false_share"], x.mean()) and np.isclose(r["fs_lo"], x.mean() - h)
          and np.isclose(r["fs_hi"], x.mean() + h), f"({r['false_share']:.4f} [{r['fs_lo']:.4f}, {r['fs_hi']:.4f}])")
    check("2a real rate = 5/1000", np.isclose(r["real_rate"], 0.005))
    check("2b real rate on the range edge counts as inside; 3 seeds at or above it",
          bool(r["real_inside_range"]) and r["seeds_rate_ge_real"] == 3, f"({r['seeds_rate_ge_real']})")
    b1, b2 = M.loc["20260101-20260102"], M.loc["20260103-20260104"]
    check("3 batches split by hand", np.isclose(b1["false_share"], 0.3) and np.isclose(b2["false_share"], 0.6)
          and b2["n_seeds"] == 2 and not bool(b2["real_inside_range"]), f"({b1['false_share']}, {b2['false_share']})")

    # 3b arm tests: one-sample vs 1 and paired-by-seed equal scipy by hand
    root = os.path.join(tmp, "a2")
    us, intl = [0.2, 0.4, 0.3, 0.9], [0.1, 0.5, 0.2, 0.6]
    for i, s in enumerate(fsx):
        make_seed(root, s, {"us": us[i], "international": intl[i]}, {"us": 0.004, "international": 0.002})
    A = P.arm_tests(P.per_seed(P.seed_dirs(root))).set_index(["test", "arm"])
    p1 = A.loc[("one_sample_vs_1", "us"), "p"]
    pp = A.loc[("paired_by_seed", "international"), "p"]
    check("3b arm tests equal scipy by hand", np.isclose(p1, stats.ttest_1samp(us, 1.0).pvalue)
          and np.isclose(pp, stats.ttest_rel(intl, us).pvalue), f"(one-sample {p1:.4f}, paired {pp:.4f})")

    # 4 recovery
    root = os.path.join(tmp, "b")
    rec = pd.DataFrame([
        {"pool": "k1", "arm": "us", "half_life": 5, "spread_sd": .05, "episode_years": np.nan, "tested": True, "found": True},
        {"pool": "k1", "arm": "us", "half_life": 5, "spread_sd": .05, "episode_years": np.nan, "tested": False, "found": False},
        {"pool": "k1", "arm": "us", "half_life": 60, "spread_sd": .05, "episode_years": np.nan, "tested": True, "found": False},
        {"pool": "k1", "arm": "us", "half_life": 5, "spread_sd": .05, "episode_years": 5.0, "tested": True, "found": True},
        {"pool": "k1", "arm": "us", "half_life": 5, "spread_sd": .05, "episode_years": 2.0, "tested": True, "found": False}])
    for s in ("20260101", "20260102"):
        make_seed(root, s, {"us": 0.1}, {"us": 0.01}, rec=rec)
    R = P.recovery(P.seed_dirs(root), {})
    R = R[R["group"] == "all"].set_index(["kind", "value"])
    hl5 = R.loc[("persistent", "5")]
    allp = R.loc[("persistent", "all")]
    ep5 = R.loc[("episodic", "5.0")]
    check("4a half-life 5: 4 plants, 2 tested, 2 found", (hl5["plants"], hl5["tested"], hl5["found_of_tested"]) == (4, 2, 2))
    check("4b persistent all: 6 plants, 2 found", (allp["plants"], allp["found"]) == (6, 2))
    check("4c episodic 5-year: 2 found of 2; 2-year 0", ep5["found"] == 2 and R.loc[("episodic", "2.0")]["found"] == 0)

    # 5 incomplete seed
    root = os.path.join(tmp, "c")
    make_seed(root, "20260101", {"us": 0.1}, {"us": 0.01})
    make_seed(root, "20260102", {"us": 0.1}, {"us": 0.01}, skip="recovery")
    try:
        P.seed_dirs(root)
        check("5 incomplete seed raises", False)
    except FileNotFoundError:
        check("5 incomplete seed raises", True)

    # 6 different real runs
    root = os.path.join(tmp, "d")
    make_seed(root, "20260101", {"us": 0.1}, {"us": 0.01}, real=(1000, 5))
    make_seed(root, "20260102", {"us": 0.1}, {"us": 0.01}, real=(1001, 5))
    try:
        P.per_seed(P.seed_dirs(root))
        check("6 seeds scored on different real runs raise", False)
    except ValueError:
        check("6 seeds scored on different real runs raise", True)
finally:
    shutil.rmtree(tmp)

print(f"\n{sum(RES)}/{len(RES)} passed")
sys.exit(0 if all(RES) else 1)

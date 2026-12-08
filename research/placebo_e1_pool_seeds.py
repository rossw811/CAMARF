"""Pool the E1 v2c placebo seeds (C-012): every figure Section 3.2 of the paper cites, from the per-seed score files.

Each seed directory (~/CAMARF_e1_runs/v2c_seed<seed>) holds placebo_discovery_e1.score()'s outputs
_e1_score_{recovery,false_share,placebo_rates,pool}.parquet. This script only combines them; the method is the one
the five-seed figures used (registry C-012, reviewed 2026-12-01):
  - false share per arm: mean of the per-seed false shares, 95% interval between seeds (t, n_seeds - 1 df);
  - real tail rate per arm (real windows at the real BH cutoff / real windows tested) against the range of the
    per-seed placebo rates at that cutoff -- "inside the range" means the real rejections are not distinguishable
    from the placebo;
  - planted-pair recovery pooled over seeds: found | tested by half-life (persistent plants), found of all plants by
    half-life, episodic found by episode length.
Every quantity is also reported per batch (the seeds of each launch), so a shift between code states shows up.
Seeds are found by globbing the run root, never listed by hand.

Usage: python research/placebo_e1_pool_seeds.py [--root ~/CAMARF_e1_runs] [--batch 20261024-20261028 ...]
Writes output/research/placebo_e1_pooled_{seeds,summary,recovery,tests}.parquet
Check: debug/_verify_placebo_e1_pool_seeds.py
"""
import argparse
import glob
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import parquet_io  # noqa: E402

PREFIX = "v2c_seed"
OUT = os.path.join(ROOT, "output", "research", "placebo_e1_pooled_{}.parquet")


def seed_dirs(root: str) -> dict:
    """{seed: dir} for every seed directory with all four score files; a directory missing one raises (a seed that
    did not finish must not silently drop out of the pool)."""
    out = {}
    for d in sorted(glob.glob(os.path.join(root, PREFIX + "*"))):
        seed = os.path.basename(d)[len(PREFIX):]
        need = [os.path.join(d, f"_e1_score_{n}.parquet") for n in ("recovery", "false_share", "placebo_rates", "pool")]
        miss = [p for p in need if not os.path.exists(p)]
        if miss:
            raise FileNotFoundError(f"seed {seed} incomplete: {miss}")
        out[seed] = d
    if not out:
        raise FileNotFoundError(f"no {PREFIX}* directories under {root}")
    return out


def mean_ci(x) -> tuple:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 2:
        return (float(x.mean()) if n else np.nan, np.nan, np.nan, n)
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(n)
    h = stats.t.ppf(0.975, n - 1) * se
    return float(m), float(m - h), float(m + h), n


def per_seed(dirs: dict) -> pd.DataFrame:
    rows = []
    for s, d in dirs.items():
        F = parquet_io.read_parquet(os.path.join(d, "_e1_score_false_share.parquet"))
        for r in F.itertuples():
            rows.append({"seed": s, "arm": r.arm, "cutoff": r.cutoff, "placebo_rate": r.placebo_rate,
                         "real_rate": r.n_real_at_cutoff / r.n_real_windows if r.n_real_windows else np.nan,
                         "n_real_windows": r.n_real_windows, "n_real_at_cutoff": r.n_real_at_cutoff,
                         "false_share": r.false_share})
    S = pd.DataFrame(rows)
    # every seed is scored against the SAME real run: its cutoff and counts must agree across seeds
    chk = S.groupby("arm")[["cutoff", "n_real_windows", "n_real_at_cutoff"]].nunique()
    if (chk > 1).any().any():
        raise ValueError(f"seeds were scored against different real runs:\n{chk}")
    return S


def summarize(S: pd.DataFrame, batches: dict) -> pd.DataFrame:
    rows = []
    groups = {"all": S["seed"].unique().tolist(), **batches}
    for g, seeds in groups.items():
        sub = S[S["seed"].isin(seeds)]
        for a, x in sub.groupby("arm"):
            m, lo, hi, n = mean_ci(x["false_share"])
            real = float(x["real_rate"].iloc[0])
            rows.append({"group": g, "arm": a, "n_seeds": n, "false_share": m, "fs_lo": lo, "fs_hi": hi,
                         "real_rate": real, "placebo_rate_min": float(x["placebo_rate"].min()),
                         "placebo_rate_max": float(x["placebo_rate"].max()),
                         "seeds_rate_ge_real": int((x["placebo_rate"] >= real).sum()),
                         "real_inside_range": bool(x["placebo_rate"].min() <= real <= x["placebo_rate"].max())})
    return pd.DataFrame(rows)


def arm_tests(S: pd.DataFrame) -> pd.DataFrame:
    """Review 2026-12-07: per arm, a one-sample t of the per-seed false shares against 1 (does the placebo reject less
    often than the real screen on average?), and every pair of arms compared paired by seed (same placebo universe)."""
    P = S.pivot(index="seed", columns="arm", values="false_share")
    rows = [{"test": "one_sample_vs_1", "arm": a, "other": "", "diff": float(P[a].mean() - 1.0),
             "p": float(stats.ttest_1samp(P[a], 1.0).pvalue)} for a in P.columns]
    cols = list(P.columns)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            rows.append({"test": "paired_by_seed", "arm": a, "other": b, "diff": float((P[a] - P[b]).mean()),
                         "p": float(stats.ttest_rel(P[a], P[b]).pvalue)})
    return pd.DataFrame(rows)


def recovery(dirs: dict, batches: dict) -> pd.DataFrame:
    R = pd.concat([parquet_io.read_parquet(os.path.join(d, "_e1_score_recovery.parquet")).assign(seed=s)
                   for s, d in dirs.items()], ignore_index=True)
    R["kind"] = np.where(R["episode_years"].notna(), "episodic", "persistent")
    rows = []
    groups = {"all": list(dirs), **batches}
    for g, seeds in groups.items():
        sub = R[R["seed"].isin(seeds)]
        for (pool, kind), x in sub.groupby(["pool", "kind"]):
            key = "episode_years" if kind == "episodic" else "half_life"
            for v, y in list(x.groupby(key)) + [("all", x)]:
                t = y[y["tested"]]
                rows.append({"group": g, "pool": pool, "kind": kind, "by": key, "value": str(v), "plants": len(y),
                             "tested": len(t), "found": int(y["found"].sum()), "found_of_tested": int(t["found"].sum())})
    return pd.DataFrame(rows)


def parse_batches(specs, seeds) -> dict:
    out = {}
    for b in specs or []:
        lo, hi = b.split("-")
        out[b] = [s for s in seeds if lo <= s <= hi]
        if not out[b]:
            raise ValueError(f"batch {b} matches no seed")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/CAMARF_e1_runs"))
    ap.add_argument("--batch", nargs="*", default=[], help="seed ranges lo-hi reported separately")
    a = ap.parse_args()
    dirs = seed_dirs(a.root)
    batches = parse_batches(a.batch, list(dirs))
    S = per_seed(dirs)
    M = summarize(S, batches)
    R = recovery(dirs, batches)
    A = arm_tests(S)
    for name, D in (("seeds", S), ("summary", M), ("recovery", R), ("tests", A)):
        parquet_io.write_parquet_atomic(D, OUT.format(name))
    pd.set_option("display.width", 200)
    print(f"seeds ({len(dirs)}): {', '.join(dirs)}")
    print("\n== false share by seed\n" + S.pivot(index="seed", columns="arm", values="false_share").round(3).to_string())
    print("\n== summary\n" + M.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print("\n== arm tests (all seeds)\n" + A.to_string(index=False, float_format=lambda v: f"{v:.3g}"))
    show = R[(R["group"] == "all")]
    print("\n== recovery (all seeds)\n" + show.to_string(index=False))


if __name__ == "__main__":
    main()

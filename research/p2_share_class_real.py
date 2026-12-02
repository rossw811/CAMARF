"""
research/p2_share_class_real.py -- the REAL P2 run, exactly as pre-registered in
docs/PREREGISTRATION_P2_SHARE_CLASS_2026-12-01.md (committed cb891c19 before this script computed anything).

Same family (p2_placebo_power.families), same legs (gated + kept, which also fixes the coverage calendar), same
yearly_family_tests (BH 5% per year, 80% coverage, >= 30 bars), same years 1990-2024 as the 199-draw placebo null --
the only difference is that each leg's log price is its REAL series (placebo_discovery_e1._log_price of its file), not
its placebo rebuild. Chosen arm: fixed_adf (AIC). Comparison arms (labelled non-chosen): fixed_adf_schwert,
fixed_adf_tstat.

Success (gated, AIC): Monte Carlo p = (1 + #{C_null >= C_real}) / (S + 1) < 0.05 against
output/research/p2_placebo_null_distribution.parquet (S = 199).

Outputs (output/research/): p2_real_pairyears.parquet (per pair-year, all arms, both families), p2_real_summary.parquet
Verify: debug/_verify_p2_share_class_real.py
Run on CachyOS: .venv/bin/python -u research/p2_share_class_real.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))

import parquet_io  # noqa: E402
import p2_placebo_power as pp  # noqa: E402
from placebo_discovery_e1 import _log_price  # noqa: E402
from yearly_family_test import yearly_family_tests  # noqa: E402

CHOSEN = "fixed_adf"
ARMS = ("fixed_adf", "fixed_adf_schwert", "fixed_adf_tstat")
FAMS = ("gated", "kept")                  # the null's fam_names; their legs fix the coverage calendar
NULL_PATH = os.path.join(pp.OUT, "p2_placebo_null_distribution.parquet")
S_EXPECTED = 199


def family_legs(src: str):
    """(fams restricted to FAMS, {permno: label} for their legs) -- exactly null_distribution's restriction."""
    fams, labels = pp.families(src)
    fams = {k: fams[k] for k in FAMS}
    legs = {x for F in fams.values() for v in F.values() for pr in v for x in pr}
    return fams, {p: labels[p] for p in legs}


def run_tests(LP: dict, fams: dict, tests=ARMS) -> pd.DataFrame:
    """Per pair-year rows for each family x test; the same call null_distribution makes per draw."""
    out = []
    for test in tests:
        for fname, F in fams.items():
            R = yearly_family_tests(LP, F, alpha=pp.ALPHA, years=list(pp.YEARS), test=test)
            R["family"], R["test"] = fname, test
            out.append(R)
    return pd.concat(out, ignore_index=True)


def counts(R: pd.DataFrame) -> pd.DataFrame:
    """C (confirmed pair-years) and testable count per family x test -- null_distribution's two numbers."""
    return R.groupby(["family", "test"]).agg(confirmed=("rejected", "sum"),
                                             testable=("pvalue", lambda x: int(np.isfinite(x).sum()))).reset_index()


def mc_p(c_real: int, c_null: np.ndarray) -> float:
    c_null = np.asarray(c_null)
    return (1 + int((c_null >= c_real).sum())) / (len(c_null) + 1)


def main(src: str = os.path.join(ROOT, "output", "cache", "wrds")):
    fams, labels = family_legs(src)
    print(f"legs {len(labels)}; gated pair-years {sum(map(len, fams['gated'].values()))}, "
          f"kept {sum(map(len, fams['kept'].values()))}", flush=True)
    LP = {p: _log_price(parquet_io.read_parquet(os.path.join(src, f"{lab}_1D.parquet"))) for p, lab in labels.items()}
    R = run_tests(LP, fams)
    R["label_a"] = R["symbol_a"].map(labels)
    R["label_b"] = R["symbol_b"].map(labels)
    R["chosen_arm"] = R["test"] == CHOSEN
    C = counts(R)
    D = parquet_io.read_parquet(NULL_PATH)
    if D["seed"].nunique() != S_EXPECTED:
        raise RuntimeError(f"null has {D['seed'].nunique()} draws, pre-registered {S_EXPECTED}")
    rows = []
    for r in C.itertuples():
        nd = D[(D.family == r.family) & (D.test == r.test)]
        rows.append({"family": r.family, "test": r.test, "chosen_arm": r.test == CHOSEN,
                     "C_real": int(r.confirmed), "testable_real": int(r.testable),
                     "testable_null_median": float(nd["testable"].median()) if len(nd) else np.nan,
                     "null_median": float(nd["confirmed"].median()) if len(nd) else np.nan,
                     "null_p95": float(np.percentile(nd["confirmed"], 95)) if len(nd) else np.nan,
                     "null_max": int(nd["confirmed"].max()) if len(nd) else -1,
                     "mc_p": mc_p(int(r.confirmed), nd["confirmed"]) if len(nd) else np.nan})
    Sm = pd.DataFrame(rows)
    os.makedirs(pp.OUT, exist_ok=True)
    R.to_parquet(os.path.join(pp.OUT, "p2_real_pairyears.parquet"))
    Sm.to_parquet(os.path.join(pp.OUT, "p2_real_summary.parquet"))
    if os.path.abspath(src) == os.path.join(ROOT, "output", "cache", "wrds"):   # manifest only for the real cache run
        sys.path.insert(0, os.path.join(ROOT, "research"))
        from pipeline_stages import stage   # council 2026-12-01 R1: input manifest
        stage("p2_share_class_real").record()
    pd.set_option("display.width", 200)
    print("\n== P2 real vs placebo null (Monte Carlo p; success = gated fixed_adf mc_p < 0.05)\n" + Sm.round(4).to_string())
    h = Sm[(Sm.family == "gated") & (Sm.test == CHOSEN)].iloc[0]
    print(f"\nHEADLINE (pre-registered): gated AIC C_real = {h.C_real} of {h.testable_real} testable, "
          f"MC p = {h.mc_p:.3f} -> {'SUCCESS' if h.mc_p < 0.05 else 'NOT a success'}")
    G = R[(R.family == "gated") & (R.test == CHOSEN)]
    print("\n== gated, AIC: per pair (testable / confirmed)\n" +
          G.groupby(["label_a", "label_b"]).agg(testable=("pvalue", lambda x: int(np.isfinite(x).sum())),
                                                 confirmed=("rejected", "sum")).to_string())
    print("\n== gated, AIC: per decade\n" + G.groupby(G.year // 10 * 10).agg(
        testable=("pvalue", lambda x: int(np.isfinite(x).sum())), confirmed=("rejected", "sum")).to_string())
    return R, Sm


if __name__ == "__main__":
    main()

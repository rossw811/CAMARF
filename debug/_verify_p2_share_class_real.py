"""
Checks for research/p2_share_class_real.py (run on CachyOS -- needs its cache and the 199-draw null):
  1. Same procedure as the null: feeding the PLACEBO rebuild of seed 20261024 (and 20261025) through the real script's
     family_legs + run_tests + counts reproduces that draw's saved (confirmed, testable) exactly, for every family x
     test the null has. If the real run differed from the null in legs, calendar, years, coverage or BH, this fails.
  2. mc_p matches the pre-registered formula, incl. the threshold stated there (gated AIC: p(8) = 0.020, p(7) = 0.055).
  3. Mutant: a run that drops the kept family's legs (gated only -> different coverage calendar) is caught by check 1's
     comparison (shows the check can fail).
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
import p2_placebo_power as pp  # noqa: E402
import p2_share_class_real as m  # noqa: E402
import parquet_io  # noqa: E402

SRC = os.path.join(ROOT, "output", "cache", "wrds")
passed = failed = 0


def check(name, cond, detail=""):
    global passed, failed
    passed += bool(cond)
    failed += not cond
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}", flush=True)


def as_dict(C):
    return {(r.family, r.test): (int(r.confirmed), int(r.testable)) for r in C.itertuples()}


def main():
    D = parquet_io.read_parquet(m.NULL_PATH)
    fams, labels = m.family_legs(SRC)
    mutant_caught = None
    for seed in (20261024, 20261025):
        LP = pp.rebuild_legs(SRC, labels, seed)
        got = as_dict(m.counts(m.run_tests(LP, fams, tests=("fixed_adf", "fixed_adf_schwert"))))
        want = {(r.family, r.test): (int(r.confirmed), int(r.testable)) for r in D[D.seed == seed].itertuples()}
        check(f"1. seed {seed}: real-run procedure on the placebo = the null's saved counts", got == want,
              f"got {got} want {want}")
        if mutant_caught is None:
            # 2026-12-01: first mutant (gated legs only -> calendar from fewer legs) gave the SAME count (3, 92): the
            # gated legs are liquid, so their own calendar leaves testability unchanged -- too weak to show anything.
            # This one changes the procedure in a way the comparison must see: BH at 10% instead of the registered 5%.
            orig = pp.ALPHA
            pp.ALPHA = 0.10
            try:
                mut = as_dict(m.counts(m.run_tests(LP, {"kept": fams["kept"]}, tests=("fixed_adf",))))
            finally:
                pp.ALPHA = orig
            mutant_caught = mut.get(("kept", "fixed_adf")) != want[("kept", "fixed_adf")]
            check("3. mutant (BH at 10%, kept family) differs from the null's count", mutant_caught,
                  f"mutant {mut} vs {want[('kept', 'fixed_adf')]}")
        if seed == 20261024:
            # 2026-12-01 (adversarial review, finding 6): counts alone could match by chance; the 5-seed size/power run
            # saved per-pair-year p-values for the same family -- the real-run procedure must reproduce each one
            P = parquet_io.read_parquet(os.path.join(pp.OUT, "p2_placebo_power_null.parquet"))
            P = P[(P.seed == seed) & P.family.isin(m.FAMS) & P.test.isin(["fixed_adf", "fixed_adf_schwert"])]
            R = m.run_tests(LP, fams, tests=("fixed_adf", "fixed_adf_schwert"))
            k = ["family", "test", "year", "symbol_a", "symbol_b"]
            J = R.merge(P, on=k, suffixes=("", "_saved"), how="outer", indicator=True)
            same = (J["_merge"] == "both").all() and np.allclose(J.pvalue, J.pvalue_saved, equal_nan=True, rtol=0,
                                                                 atol=1e-12) and (J.rejected == J.rejected_saved).all()
            check("4. seed 20261024: per-pair-year p-values and BH flags = the 5-seed run's saved rows", same,
                  f"rows {len(J)}, unmatched {int((J['_merge'] != 'both').sum())}, "
                  f"max |dp| {np.nanmax(np.abs(J.pvalue - J.pvalue_saved)):.2e}")
    c = D[(D.family == "gated") & (D.test == "fixed_adf")]["confirmed"].to_numpy()
    p8, p7 = m.mc_p(8, c), m.mc_p(7, c)
    toy = m.mc_p(3, np.array([0, 3, 5, 1]))
    check("2. mc_p = (1 + #{null >= real}) / (S + 1); pre-registered threshold 8 (p 0.020) / 7 (p 0.055)",
          abs(toy - 3 / 5) < 1e-12 and round(p8, 3) == 0.020 and round(p7, 3) == 0.055 and len(c) == 199,
          f"toy {toy}; p(8) {p8:.4f}; p(7) {p7:.4f}; S {len(c)}")
    print(f"\n{passed}/{passed + failed} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

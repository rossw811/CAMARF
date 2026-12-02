"""
A8 holdout results by discovery arm and before costs -- DESCRIPTIVE, POST HOC (Ross 2026-12-01: decision list #2,
claim focus DECISIONS_2026-12-01 #6). Not a test and never a decision input: the arms and the gross basis were chosen
after the A8 result was known, and nothing here enters the DSR family.

Question it answers for the paper: E1 puts US-gated rejections at the placebo level and international / mixed above it;
do the arms whose discoveries exceed the null trade better? And is the A8 null "no edge" or "an edge eaten by costs"?

Reads exactly what strategy_search.eval_phase reads (primary arm, Amendment 8 trade files, fingerprint-checked pools),
with the same dollar P&L, seal, splits, embargo and capital-sim replay. Each pool pair's arm comes from the pool's own
`arm` column (clean_pool_identity_pairs.discovery_arm).
Outputs (output/research/):
  a8_by_arm_gross_selected.parquet -- the dev-selected configuration per pool x split: capital-sim holdout Sharpe and
      trades taken, and equal-notional holdout Sharpe, for subset in {all, each arm} x basis in {net, gross}.
  a8_by_arm_gross_all.parquet -- every configuration: equal-notional holdout Sharpe, trades and summed P&L per subset x
      basis (no replay; the across-grid view, so no reading rests on one selected configuration).
Built-in check (reproduce first): the selected configuration's capital-sim net Sharpe on ALL holdout trades must equal
summary.parquet's holdout_capsim_sharpe for every pool x split, else the script stops before writing anything.
Caveat: a capital-sim replay of one arm's trades is not that arm's share of the joint book (capital is not shared).
Run (CachyOS): python research/a8_by_arm_gross.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
os.chdir(ROOT)

import parquet_io  # noqa: E402
import strategy_search as ss  # noqa: E402

OUT_SEL = os.path.join("output", "research", "a8_by_arm_gross_selected.parquet")
OUT_ALL = os.path.join("output", "research", "a8_by_arm_gross_all.parquet")


def with_basis(H: pd.DataFrame, basis: str) -> pd.DataFrame:
    """net = as evaluated; gross = the same trades with costs set to zero (pnl_dollar_net := pnl_dollar_gross)."""
    return H if basis == "net" else H.assign(pnl_dollar_net=H["pnl_dollar_gross"].astype(float))


def eqn_sharpe(H: pd.DataFrame, start, end) -> float:
    import portfolio_math as pm
    return ss.sharpe_daily(pm.daily_pnl_from_trades(H, "pnl_dollar_net", start=start, end=end).to_numpy())


def main():
    import pnl_dollar
    S = parquet_io.read_parquet(os.path.join(ss._OUT, "summary.parquet"))
    grid = [c["id"] for c in ss.build_grid()]
    sel_rows, all_rows = [], []
    for pname, ppath in ss.POOLS.items():
        d = os.path.join(ss._OUT, pname)
        if ss._read_fp(d) != ss.pool_fingerprint(ppath):
            raise SystemExit(f"{d}: trade files do not match {ppath} (fingerprint) -- not the A8 outputs")
        pool = parquet_io.read_parquet(ppath)
        arm_of = {frozenset((a, b)): arm for a, b, arm in zip(pool["symbol_a"], pool["symbol_b"], pool["arm"])}
        t0 = pd.to_datetime(pool["eligible_from"]).min().normalize()
        cache = {}
        for cid in grid:
            f = os.path.join(d, f"{cid}.parquet")
            if not os.path.exists(f):
                continue
            T = parquet_io.read_parquet(f)
            if len(T) == 0:
                cache[cid] = T
                continue
            D = pnl_dollar.add_dollar_pnl(T)
            D = ss.seal_trades(D[D["pnl_dollar_status"] == "ok"]).copy()
            D["arm"] = [arm_of.get(frozenset((a, b))) for a, b in zip(D["symbol_a"], D["symbol_b"])]
            if D["arm"].isna().any():
                raise SystemExit(f"{pname}/{cid}: {int(D['arm'].isna().sum())} trades on pairs not in the pool")
            cache[cid] = D
        arms = sorted(pool["arm"].unique())
        T_end = max(pd.to_datetime(x["exit_time"]).max() for x in cache.values() if len(x))
        for s in ss.SPLITS:
            sel = S[(S["pool"] == pname) & (S["split"] == s)]
            sel_cid = sel["selected"].iloc[0] if len(sel) else None
            for cid, D in cache.items():
                if not len(D):
                    continue
                _, hold, c = ss.split_trades(D, t0, T_end, s)
                start = c + (T_end - t0) * ss.EMBARGO_PCT
                for subset in ["all"] + arms:
                    H0 = hold if subset == "all" else hold[hold["arm"] == subset]
                    for basis in ("net", "gross"):
                        H = with_basis(H0, basis)
                        row = {"pool": pname, "split": s, "config": cid, "subset": subset, "basis": basis,
                               "n_trades": len(H), "sum_pnl": float(H["pnl_dollar_net"].sum()) if len(H) else 0.0,
                               "eqn_sharpe": eqn_sharpe(H, start, T_end) if len(H) else np.nan}
                        all_rows.append(row)
                        if cid == sel_cid:
                            cs, n = ss._capsim_sharpe(H, start, T_end) if len(H) else (np.nan, 0)
                            sel_rows.append({**row, "capsim_sharpe": cs, "n_taken": n})
            print(f"{pname} split {s}: done", flush=True)
    SEL, ALL = pd.DataFrame(sel_rows), pd.DataFrame(all_rows)
    # reproduce first: the evaluation's own number for every pool x split
    chk = SEL[(SEL["subset"] == "all") & (SEL["basis"] == "net")].merge(S, on=["pool", "split"])
    bad = chk[~np.isclose(chk["capsim_sharpe"], chk["holdout_capsim_sharpe"], rtol=0, atol=1e-9, equal_nan=True)]
    print(chk[["pool", "split", "config", "capsim_sharpe", "holdout_capsim_sharpe"]].to_string(index=False))
    if len(chk) != len(S) or len(bad):
        raise SystemExit(f"REPRODUCTION FAILED: {len(bad)} of {len(chk)} cells differ from summary.parquet -- nothing written")
    SEL.to_parquet(OUT_SEL, index=False)
    ALL.to_parquet(OUT_ALL, index=False)
    print(f"reproduction OK ({len(chk)} cells); wrote {OUT_SEL}, {OUT_ALL}")
    from pipeline_stages import stage   # council 2026-12-01 R1: input manifest
    stage("a8_by_arm_gross").record()
    print(SEL.pivot_table(index=["pool", "split"], columns=["subset", "basis"], values="capsim_sharpe").round(3).to_string())
    A = ALL.groupby(["pool", "split", "subset", "basis"]).agg(
        median_eqn=("eqn_sharpe", "median"), share_pos=("eqn_sharpe", lambda x: float((x > 0).mean())),
        median_trades=("n_trades", "median")).round(3)
    print(A.to_string())


if __name__ == "__main__":
    main()

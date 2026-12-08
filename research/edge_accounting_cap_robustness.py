"""Robustness of the capped-entry edge-accounting arm (C-009, review 2026-12-07). Descriptive; reads the cap arm's
trade files only and changes nothing upstream.

Per pool (k1, k2), same-era span, built from research/edge_accounting.py's own functions:
  1. the all-corrected cell's Sharpe with a stationary block-bootstrap 95% interval, at the cell's own Politis-White
     block and at the block the Shapley intervals use (the all-old column's);
  2. the joint-bootstrap interval of the Shapley difference P - S (is "P moves results most" established?);
  3. fragility of the all-corrected point-in-time cell: without trades that exit at the end of their pair's data
     ('eod'), and without the best 1 / 3 / 5 pairs by summed trade return.
Usage: python research/edge_accounting_cap_robustness.py
Writes output/research/edge_accounting_cap_robustness.parquet
Check: debug/_verify_edge_accounting_cap_robustness.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "research")]
import parquet_io  # noqa: E402
from config import Config  # noqa: E402
import edge_accounting as E  # noqa: E402

OUT = os.path.join(ROOT, "output", "research", "edge_accounting_cap_robustness.parquet")
ALL_CORRECTED = (1, 1, 1)


def corrected_pit_trades(T: pd.DataFrame) -> pd.DataFrame:
    """The all-corrected point-in-time cell's trades, exactly as cell_returns(T, P=1, X=1) keeps them, with the
    columns the fragility checks need."""
    U = T[E.in_universe(T) & (T["status_holes"] != "unrealizable_gap")].copy()
    U["ret"] = U["pnl_dollar_net"] / U["notional_dollar_entry"]
    U["pair"] = U["symbol_a"].astype(str) + "/" + U["symbol_b"].astype(str)
    return U


def cell_sharpe(U: pd.DataFrame, lo, hi) -> float:
    days = pd.bdate_range(lo, hi)
    C = pd.DataFrame({"exit_time": pd.to_datetime(U["exit_time"]).values, "ret": U["ret"].to_numpy(float)})
    e = E._exits(C)
    C = C[((e >= lo) & (e <= hi)).to_numpy()]
    return E.sharpe(E.daily_series(C, days))


def fragility(U: pd.DataFrame, lo, hi, tops=(1, 3, 5)) -> list:
    rows = [{"check": "all", "sharpe": cell_sharpe(U, lo, hi), "n_trades": len(U), "detail": ""}]
    eod = (U["exit_reason"] == "eod").to_numpy()
    rows.append({"check": "without_eod", "sharpe": cell_sharpe(U[~eod], lo, hi), "n_trades": int((~eod).sum()),
                 "detail": f"{int(eod.sum())} eod trades, return {U['ret'][eod].sum():+.3f} of {U['ret'].sum():+.3f}"})
    best = U.groupby("pair")["ret"].sum().sort_values(ascending=False).index
    for n in tops:
        keep = ~U["pair"].isin(best[:n])
        rows.append({"check": f"without_top{n}", "sharpe": cell_sharpe(U[keep], lo, hi), "n_trades": int(keep.sum()),
                     "detail": ", ".join(best[:n])})
    return rows


def main():
    from pit_wfa_trade_bootstrap import politis_white_block_length
    rows = []
    for k in (1, 2):
        T = {a: parquet_io.read_parquet(E.trades_path(a, k, E.CAP_SUFFIX)) for a in ("wh", "pit")}
        _, mats = E.span_table(T, Config.DATA.SEALED_FROM)
        M = mats["same_era"]
        lo, hi = E.eval_spans(T, Config.DATA.SEALED_FROM)["same_era"]
        j = E.CELLS.index(ALL_CORRECTED)
        head = max(1, int(round(politis_white_block_length(M[:, E.CELLS.index((0, 0, 0))]))))
        own = max(1, int(round(politis_white_block_length(M[:, j]))))
        for name, b in (("cell_ci_own_block", own), ("cell_ci_headline_block", head)):
            B = E.joint_bootstrap_sharpes(M[:, [j]], b)[:, 0]
            rows.append({"pool": f"k{k}", "check": name, "sharpe": E.sharpe(M[:, j]), "lo95": np.nanpercentile(B, 2.5),
                         "hi95": np.nanpercentile(B, 97.5), "block": b})
        B = E.joint_bootstrap_sharpes(M, head)
        d = np.array([(lambda s: s["P"] - s["S"])(E.shapley({c: B[r, i] for i, c in enumerate(E.CELLS)}))
                      for r in range(len(B))])
        v = {c: E.sharpe(M[:, i]) for i, c in enumerate(E.CELLS)}
        sh = E.shapley(v)
        rows.append({"pool": f"k{k}", "check": "shapley_P_minus_S", "sharpe": sh["P"] - sh["S"],
                     "lo95": np.nanpercentile(d, 2.5), "hi95": np.nanpercentile(d, 97.5), "block": head})
        for r in fragility(corrected_pit_trades(T["pit"]), lo, hi):
            rows.append({"pool": f"k{k}", **r})
    D = pd.DataFrame(rows)
    parquet_io.write_parquet_atomic(D, OUT)
    pd.set_option("display.width", 220)
    print(D.to_string(index=False, float_format=lambda x: f"{x:+.3f}"))


if __name__ == "__main__":
    main()

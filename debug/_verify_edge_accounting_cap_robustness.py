"""Synthetic proof for research/edge_accounting_cap_robustness.py.

1. corrected_pit_trades keeps exactly the trades edge_accounting.cell_returns(P=1, X=1) keeps, with the same returns.
2. cell_sharpe equals the Sharpe of edge_accounting's own daily series on the same span.
3. without_eod drops exactly the eod trades; without_top1 drops every trade of the pair with the largest summed return.
4. Trades exiting outside the span are ignored.
Run: python debug/_verify_edge_accounting_cap_robustness.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "research")]
import edge_accounting as E  # noqa: E402
import edge_accounting_cap_robustness as R  # noqa: E402

RES = []


def check(name, ok, detail=""):
    RES.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


rng = np.random.default_rng(7)
n = 60
days = pd.bdate_range("2010-01-04", periods=200)
T = pd.DataFrame({
    "symbol_a": rng.choice(["A", "B", "C"], n), "symbol_b": "Z",
    "exit_time": rng.choice(days, n), "exit_reason": rng.choice(["stop", "eod", "max_hold"], n),
    "pnl_dollar_net": rng.normal(10, 50, n), "notional_dollar_entry": 10_000.0,
    "status_noholes": rng.choice(["ok", "missing_price"], n, p=[0.9, 0.1]),
    "status_holes": rng.choice(["ok", "unrealizable_gap"], n, p=[0.9, 0.1]),
    "pnl_net": 0.0, "n_shares_a": 1.0, "hedge_ratio": 1.0})
T.loc[T["symbol_a"] == "A", "pnl_dollar_net"] += 200          # pair A/Z is the best by construction
lo, hi = days[0], days[-1]

U = R.corrected_pit_trades(T)
C = E.cell_returns(T, True, True)
check("1 same trades and returns as cell_returns(P=1, X=1)", len(U) == len(C)
      and np.allclose(np.sort(U["ret"].to_numpy()), np.sort(C["ret"].to_numpy())), f"({len(U)} vs {len(C)})")

want = E.sharpe(E.daily_series(C, pd.bdate_range(lo, hi)))
check("2 cell_sharpe = edge_accounting daily-series Sharpe", np.isclose(R.cell_sharpe(U, lo, hi), want),
      f"({R.cell_sharpe(U, lo, hi):.4f} vs {want:.4f})")

F = {r["check"]: r for r in R.fragility(U, lo, hi, tops=(1,))}
check("3a without_eod drops exactly the eod trades", F["without_eod"]["n_trades"] == int((U["exit_reason"] != "eod").sum()))
check("3b without_top1 drops pair A/Z", F["without_top1"]["detail"] == "A/Z"
      and F["without_top1"]["n_trades"] == int((U["pair"] != "A/Z").sum()))

late = U.copy()
late.loc[late.index[0], "exit_time"] = hi + pd.Timedelta(days=30)
check("4 exits outside the span are ignored",
      np.isclose(R.cell_sharpe(late, lo, hi), R.cell_sharpe(late.iloc[1:], lo, hi)))

print(f"\n{sum(RES)}/{len(RES)} passed")
sys.exit(0 if all(RES) else 1)

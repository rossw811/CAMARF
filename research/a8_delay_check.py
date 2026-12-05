"""
C-015's one-day-delayed execution check -- DESCRIPTIVE, POST HOC (proposed by the 2026-12-02 adversarial review; Ross
approved 2026-12-03). Not a test and never a decision input; nothing here enters the DSR family.

Question: is the mixed (US-international) arm's A8 holdout gain the non-synchronous-close artifact? A mixed pair compares
a US close with a home-market close taken hours earlier; stale-price gaps mean-revert mechanically, so a rule that fades
them books paper P&L that no one could execute at those closes. If so, entering and exiting every trade one session
later (each leg at its own next close) removes it, while synchronous arms (US-US gated, and international pairs that
mostly share a market) change little.

Method: the SAME A8 trades (primary arm, Amendment 8 trade files, fingerprint-checked pools), the same hedge ratio,
side, sizing and cost model (pnl_dollar.add_dollar_pnl), the same seal, splits and embargo as research/a8_by_arm_gross.py.
Only the prices change: delayed_loader() makes a lookup at date t return the leg's first valid close strictly after t.
P&L stays booked on the original exit date, so a Sharpe difference comes only from the prices. Comparisons use the
trades priced on both bases ("matched"); trades the delay cannot price (no next close, a next close more than
data._MAX_FILL_BARS business days later, or one on/after the seal) are counted, not dropped silently.

Built-in check (reproduce first): on the original prices this script must reproduce a8_by_arm_gross_all.parquet
(n_trades, sum_pnl, eqn_sharpe for every pool x split x configuration x subset x basis) to 1e-9, else it stops before
writing anything.

Outputs (output/research/):
  a8_delay_check_cells.parquet  -- per pool x split x configuration x subset (all, each arm, mixed by the GVKEY leg's
      exchange): matched trades, summed gross P&L and equal-notional gross/net Sharpe, same-day vs delayed.
  a8_delay_check_trades.parquet -- unique trades (deduplicated across configurations), whole sealed-clean period:
      arm, GVKEY-leg market, gross/cost same-day vs delayed (mechanism diagnostic; includes development data).
Run (CachyOS): python research/a8_delay_check.py
Synthetic proof: debug/_verify_a8_delay_check.py
"""
import os
import sys
from typing import Callable, Optional

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))

from config import Config  # noqa: E402

OUT_CELLS = os.path.join("output", "research", "a8_delay_check_cells.parquet")
OUT_TRADES = os.path.join("output", "research", "a8_delay_check_trades.parquet")
REF_ALL = os.path.join("output", "research", "a8_by_arm_gross_all.parquet")
TRADE_KEY = ["symbol_a", "symbol_b", "entry_time", "exit_time", "side"]


def delayed_loader(base: Callable[[str], Optional[pd.DataFrame]], k: int = 1,
                   sealed_from=Config.DATA.SEALED_FROM,
                   traded: Callable[[str], Optional[pd.DatetimeIndex]] = None) -> Callable[[str], Optional[pd.DataFrame]]:
    """Wrap a pnl_dollar price loader so that the row at each valid date d carries the values of the leg's k-th
    tradable close strictly after d. With pnl_dollar's at-or-before lookup, a trade dated t is then priced at the leg's
    first tradable close strictly after t, on the leg's own market. Rows on/after the seal are dropped first (no sealed
    value can enter); a successor more than data._MAX_FILL_BARS business days away is NaN (an outage is never a fill).
    `traded(symbol)` -> the days the leg actually traded (None = every valid row). Review 2026-12-04: Compustat Global
    files keep a row on home-market holidays (local close carried forward, no volume, close_usd moving with FX), which
    the valid-row rule alone took as the "next close" for 2.8% of k1 mixed foreign-leg prices (253 of 9,034)."""
    from data import _MAX_FILL_BARS
    seal = pd.Timestamp(sealed_from)
    memo = {}

    def load(symbol):
        if symbol in memo:
            return memo[symbol]
        F = base(symbol)
        out = None
        if F is not None:
            G = F[F.index < seal]
            c, tr = G["close"].to_numpy(float), G["tr"].to_numpy(float)
            G = G[np.isfinite(c) & (c > 0) & np.isfinite(tr) & (tr > 0)]
            if k == 0:
                out = G.copy()
            else:
                days = traded(symbol) if traded is not None else None
                S = G if days is None else G[G.index.isin(days)]          # possible successors
                j = S.index.searchsorted(G.index, side="right") + (k - 1)  # k-th successor strictly after each row
                far = j >= len(S)
                jj = np.where(far, 0, j)
                out = pd.DataFrame(S.to_numpy()[jj] if len(S) else np.full(G.shape, np.nan),
                                   index=G.index, columns=G.columns).astype(float)
                if len(S):
                    gap = np.busday_count(G.index.values.astype("datetime64[D]"),
                                          S.index.values[jj].astype("datetime64[D]"))
                    far = far | (gap > _MAX_FILL_BARS)
                out.loc[far, :] = np.nan
            out.attrs = dict(F.attrs)
        memo[symbol] = out
        return out
    return load


def traded_days(symbol: str) -> Optional[pd.DatetimeIndex]:
    """Days with volume > 0 in the file pnl_dollar.load_daily_prices reads for `symbol` (same source order: WRDS, then
    the yfinance daily cache). None when that file has no volume column (no filter)."""
    import parquet_io
    import pnl_dollar
    for path in (os.path.join(pnl_dollar._WRDS_DIR, f"{symbol}_1D.parquet"),
                 os.path.join(pnl_dollar._YF_DIR, f"{symbol}_1day.parquet")):
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            continue
        try:
            d = parquet_io.read_parquet(path)
        except Exception:
            continue
        if "close" not in d.columns:
            continue
        if "volume" not in d.columns:
            return None
        v = d["volume"]
        idx = pd.to_datetime(v.index)
        idx = idx.tz_localize(None).normalize() if idx.tz is not None else idx.normalize()
        vol = pd.to_numeric(v, errors="coerce").to_numpy(float)
        return pd.DatetimeIndex(idx[np.isfinite(vol) & (vol > 0)]).unique()
    return None


def _gvkey_market(a, b) -> str:
    import market_calendar
    g = [s for s in (a, b) if str(s).startswith("GVKEY")]
    return market_calendar.market_of(g[0]) if len(g) == 1 else ""


def main():
    os.chdir(ROOT)
    import parquet_io
    import pnl_dollar
    import portfolio_math as pm
    import strategy_search as ss

    def eqn(H, col, start, end):
        return ss.sharpe_daily(pm.daily_pnl_from_trades(H, col, start=start, end=end).to_numpy()) if len(H) else np.nan

    ref = parquet_io.read_parquet(REF_ALL)
    grid = [c["id"] for c in ss.build_grid()]
    late = delayed_loader(pnl_dollar.load_daily_prices, k=1, traded=traded_days)
    rows, trade_rows, repro = [], [], []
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
            T = T.reset_index(drop=True)
            D = pnl_dollar.add_dollar_pnl(T)                       # exactly a8_by_arm_gross's call
            L = pnl_dollar.add_dollar_pnl(T, price_loader=late)    # same trades, next-close prices
            D["late_gross"], D["late_cost"] = L["pnl_dollar_gross"].to_numpy(), L["pnl_dollar_cost"].to_numpy()
            D["late_ok"] = (L["pnl_dollar_status"] == "ok").to_numpy()
            D = ss.seal_trades(D[D["pnl_dollar_status"] == "ok"]).copy()
            D["arm"] = [arm_of.get(frozenset((a, b))) for a, b in zip(D["symbol_a"], D["symbol_b"])]
            if D["arm"].isna().any():
                raise SystemExit(f"{pname}/{cid}: {int(D['arm'].isna().sum())} trades on pairs not in the pool")
            D["gv_market"] = [_gvkey_market(a, b) for a, b in zip(D["symbol_a"], D["symbol_b"])]
            cache[cid] = D
            trade_rows.append(D[TRADE_KEY + ["arm", "gv_market", "pnl_dollar_gross", "pnl_dollar_cost",
                                             "late_gross", "late_cost", "late_ok"]].assign(pool=pname))
        print(f"{pname}: priced {len(cache)} configurations", flush=True)
        arms = sorted(pool["arm"].unique())
        T_end = max(pd.to_datetime(x["exit_time"]).max() for x in cache.values() if len(x))
        for s in ss.SPLITS:
            for cid, D in cache.items():
                if not len(D):
                    continue
                _, hold, c = ss.split_trades(D, t0, T_end, s)
                start = c + (T_end - t0) * ss.EMBARGO_PCT
                mk = sorted(m for m in hold.loc[hold["arm"] == "mixed", "gv_market"].unique() if m)
                for subset in ["all"] + arms + [f"mixed@{m}" for m in mk]:
                    if subset.startswith("mixed@"):
                        H0 = hold[(hold["arm"] == "mixed") & (hold["gv_market"] == subset[6:])]
                    else:
                        H0 = hold if subset == "all" else hold[hold["arm"] == subset]
                        for basis, col in (("net", "pnl_dollar_net"), ("gross", "pnl_dollar_gross")):
                            repro.append({"pool": pname, "split": s, "config": cid, "subset": subset, "basis": basis,
                                          "n_trades": len(H0),
                                          "sum_pnl": float(H0[col].sum()) if len(H0) else 0.0,
                                          "eqn_sharpe": eqn(H0.assign(_x=H0[col].astype(float)), "_x", start, T_end)})
                    M = H0[H0["late_ok"]].assign(late_net=lambda x: x["late_gross"] - x["late_cost"])
                    rows.append({"pool": pname, "split": s, "config": cid, "subset": subset,
                                 "n_trades": len(H0), "n_matched": len(M),
                                 "sum_gross_sameday": float(M["pnl_dollar_gross"].sum()),
                                 "sum_gross_delayed": float(M["late_gross"].sum()),
                                 "eqn_gross_sameday": eqn(M, "pnl_dollar_gross", start, T_end),
                                 "eqn_gross_delayed": eqn(M, "late_gross", start, T_end),
                                 "eqn_net_sameday": eqn(M, "pnl_dollar_net", start, T_end),
                                 "eqn_net_delayed": eqn(M, "late_net", start, T_end)})
            print(f"{pname} split {s}: done", flush=True)
    # reproduce first: the original-price path must equal a8_by_arm_gross_all.parquet
    R = pd.DataFrame(repro)
    key = ["pool", "split", "config", "subset", "basis"]
    chk = R.merge(ref, on=key, how="outer", suffixes=("", "_ref"), indicator=True)
    bad = chk[(chk["_merge"] != "both")
              | (chk["n_trades"] != chk["n_trades_ref"])
              | ~np.isclose(chk["sum_pnl"], chk["sum_pnl_ref"], rtol=0, atol=1e-9)
              | ~np.isclose(chk["eqn_sharpe"], chk["eqn_sharpe_ref"], rtol=0, atol=1e-9, equal_nan=True)]
    print(f"reproduction: {len(chk)} rows compared with {REF_ALL}, {len(bad)} differ")
    if len(bad):
        print(bad.head(20).to_string())
        raise SystemExit("REPRODUCTION FAILED -- nothing written")
    C = pd.DataFrame(rows)
    TR = pd.concat(trade_rows, ignore_index=True).drop_duplicates(["pool"] + TRADE_KEY)
    C.to_parquet(OUT_CELLS, index=False)
    TR.to_parquet(OUT_TRADES, index=False)
    print(f"wrote {OUT_CELLS} ({len(C)} rows), {OUT_TRADES} ({len(TR)} unique trades)")
    from pipeline_stages import stage
    stage("a8_delay_check").record()
    report(C, TR)


def report(C: pd.DataFrame, TR: pd.DataFrame):
    pd.set_option("display.width", 200)
    base = C[~C["subset"].str.startswith("mixed@")]
    A = base.groupby(["pool", "split", "subset"]).agg(
        cfgs=("config", "size"), n_trades=("n_trades", "sum"), n_matched=("n_matched", "sum"),
        med_gross_same=("eqn_gross_sameday", "median"), med_gross_late=("eqn_gross_delayed", "median"),
        pos_gross_same=("eqn_gross_sameday", lambda x: float((x > 0).mean())),
        pos_gross_late=("eqn_gross_delayed", lambda x: float((x > 0).mean())),
        med_net_same=("eqn_net_sameday", "median"), med_net_late=("eqn_net_delayed", "median"))
    A["matched_share"] = A.pop("n_matched") / A.pop("n_trades").clip(lower=1)
    print("\nHoldout, all configurations, equal-notional Sharpe (median over configurations; share > 0):")
    print(A.round(3).to_string())
    T = TR[TR["late_ok"]]
    print(f"\nUnique trades, whole sealed-clean period (mechanism diagnostic): {len(TR)} trades, "
          f"{len(T)} priced on both bases")
    for keys in (["pool", "arm"], ["pool", "arm", "gv_market"]):
        G = T.groupby(keys).agg(n=("late_gross", "size"),
                                mean_same=("pnl_dollar_gross", "mean"), mean_late=("late_gross", "mean"))
        diff = T.assign(d=T["late_gross"] - T["pnl_dollar_gross"]).groupby(keys)["d"]
        G["mean_diff"] = diff.mean()
        G["se_diff"] = diff.std(ddof=1) / np.sqrt(diff.size())
        print(G[G["n"] >= 20].round(2).to_string())


if __name__ == "__main__":
    main()

"""Synthetic proof for research/a8_delay_check.py (C-015's one-day-delayed execution check, Ross 2026-12-03).

1. delayed_loader: a lookup at date t returns the leg's FIRST valid close strictly after t (also when the leg did not
   trade on t); the last bar has no successor.
2. Gap guard: if the next valid close is more than data._MAX_FILL_BARS business days later, the lookup is NaN (the trade
   becomes missing_price), never a stale far-away fill.
3. Seal: nothing dated on/after the seal is ever returned; a trade exiting on the last pre-seal day cannot be delayed.
4. add_dollar_pnl through the delayed loader equals a hand computation from next-day prices.
5. Detects the artifact: a "foreign" leg whose close is the US leg's previous close (fully stale) and a rule that
   fades same-day divergence -- gross P&L is strongly positive at same-day closes and ~0 one day later.
6. A synchronous pair with a genuinely mean-reverting spread keeps its profit under the delay (the check does not
   kill every edge).
Run: python debug/_verify_a8_delay_check.py
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
os.chdir(ROOT)

import pnl_dollar  # noqa: E402
from a8_delay_check import delayed_loader  # noqa: E402

RES = []


def check(name, ok, detail=""):
    RES.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


def frame(dates, px):
    F = pd.DataFrame({"close": px, "tr": px, "share_px": px}, index=pd.DatetimeIndex(dates))
    F.attrs["usd"] = True
    return F


def trades(rows):
    return pd.DataFrame([{"tf": "1D", "hedge_ratio": b, "symbol_a": "A", "symbol_b": "B", "entry_time": e,
                          "exit_time": x, "side": s, "n_shares_a": 1.0} for e, x, s, b in rows])


# 1. next valid close strictly after t; non-trading day; last bar
d = pd.bdate_range("2020-01-06", periods=6)          # Mon..Mon
F = frame(d, [10.0, 11.0, np.nan, 13.0, 14.0, 15.0])  # d[2] invalid (holiday)
L = delayed_loader(lambda s: F, k=1, sealed_from="2030-01-01")("A")
r = pnl_dollar._at_or_before(L, d[0])
check("1a lookup at t -> next close", r is not None and r["close"] == 11.0, f"(got {None if r is None else r['close']})")
r = pnl_dollar._at_or_before(L, d[1])
check("1b next close skips the invalid day", r["close"] == 13.0, f"(got {r['close']})")
r = pnl_dollar._at_or_before(L, d[2])
check("1c leg not trading on t -> first close after t", r["close"] == 13.0, f"(got {r['close']})")
r = pnl_dollar._at_or_before(L, d[5])
check("1d last bar has no successor", r is None or not np.isfinite(r["close"]) or r.name < d[5],
      "(lookup at the last bar must not return a value dated <= t)")
check("1e lookup at the last bar is not a same-day fill", r is None or r["close"] != 15.0)

# 2. gap guard
from data import _MAX_FILL_BARS  # noqa: E402
gd = list(pd.bdate_range("2020-01-06", periods=3)) + [pd.Timestamp("2020-01-08") + pd.offsets.BDay(_MAX_FILL_BARS + 2)]
G = delayed_loader(lambda s: frame(gd, [1.0, 2.0, 3.0, 4.0]), k=1, sealed_from="2030-01-01")("A")
r = pnl_dollar._at_or_before(G, gd[2])
check("2 next close beyond the gap limit -> NaN", r is not None and not np.isfinite(r["close"]), f"(got {r['close']})")

# 3. seal
sd = pd.bdate_range("2025-12-29", periods=5)          # 29,30,31 Dec, 1(holiday-free here),2 Jan
S = delayed_loader(lambda s: frame(sd, [1.0, 2.0, 3.0, 4.0, 5.0]), k=1, sealed_from="2026-01-01")("A")
check("3a no row dated on/after the seal", S.index.max() < pd.Timestamp("2026-01-01"))
check("3b no value from on/after the seal", float(np.nanmax(S["close"])) <= 3.0, f"(max {np.nanmax(S['close'])})")
r = pnl_dollar._at_or_before(S, sd[2])
check("3c exit on the last pre-seal day cannot be delayed", r is None or not np.isfinite(r["close"]) or r["close"] != 4.0)

# 4. hand computation
d4 = pd.bdate_range("2021-03-01", periods=6)
pa, pb = [100, 102, 101, 105, 107, 110.0], [50, 50.5, 49, 52, 53, 54.0]
base = {"A": frame(d4, pa), "B": frame(d4, pb)}
T = trades([(d4[1], d4[3], "long", 1.5)])
D = pnl_dollar.add_dollar_pnl(T, price_loader=delayed_loader(base.get, k=1, sealed_from="2030-01-01"),
                              commission_per_share=0.0, slippage_bps=0.0, check_holes=False)
want = 10_000 * ((pa[4] / pa[2] - 1) - 1.5 * (pb[4] / pb[2] - 1))
check("4 delayed P&L = hand computation from next-day closes",
      D["pnl_dollar_status"].iloc[0] == "ok" and np.isclose(D["pnl_dollar_gross"].iloc[0], want, rtol=0, atol=1e-9),
      f"(got {D['pnl_dollar_gross'].iloc[0]:.6f}, want {want:.6f})")


def fade_trades(spread, dates, c):
    """Short the spread when it is above c, long when below -c; one-day hold (signal at t's close)."""
    rows = []
    for i in range(len(dates) - 3):
        if spread[i] > c:
            rows.append((dates[i], dates[i + 1], "short", 1.0))
        elif spread[i] < -c:
            rows.append((dates[i], dates[i + 1], "long", 1.0))
    return trades(rows)


def mean_se(x):
    x = np.asarray(x, float)
    return x.mean(), x.std(ddof=1) / np.sqrt(len(x))


rng = np.random.default_rng(20261203)
n = 4000
dd = pd.bdate_range("2000-01-03", periods=n)
r_us = rng.normal(0, 0.01, n)
lus = np.cumsum(r_us)
# 5. fully stale foreign close: F_t = US_{t-1}
lf = np.r_[0.0, lus[:-1]]
src = {"A": frame(dd, np.exp(lus)), "B": frame(dd, np.exp(lf))}
T5 = fade_trades(lus - lf, dd, 0.01)
g0 = pnl_dollar.add_dollar_pnl(T5, price_loader=src.get, commission_per_share=0, slippage_bps=0, check_holes=False)
g1 = pnl_dollar.add_dollar_pnl(T5, price_loader=delayed_loader(src.get, k=1, sealed_from="2030-01-01"),
                               commission_per_share=0, slippage_bps=0, check_holes=False)
m0, s0 = mean_se(g0["pnl_dollar_gross"].dropna())
m1, s1 = mean_se(g1["pnl_dollar_gross"].dropna())
check("5a stale-close pair: same-day gross strongly positive", m0 > 5 * s0, f"(mean {m0:.1f}, SE {s0:.1f}, n {len(T5)})")
check("5b stale-close pair: one-day-delayed gross ~ 0", abs(m1) < 3 * s1, f"(mean {m1:.1f}, SE {s1:.1f})")

# 6. synchronous mean-reverting spread (AR(1), phi 0.5): the edge survives a one-day delay, smaller
e = np.zeros(n)
for i in range(1, n):
    e[i] = 0.5 * e[i - 1] + rng.normal(0, 0.01)
lb = np.cumsum(rng.normal(0, 0.01, n))
la = lb + e
src6 = {"A": frame(dd, np.exp(la)), "B": frame(dd, np.exp(lb))}
T6 = fade_trades(e, dd, 0.01)
h0 = pnl_dollar.add_dollar_pnl(T6, price_loader=src6.get, commission_per_share=0, slippage_bps=0, check_holes=False)
h1 = pnl_dollar.add_dollar_pnl(T6, price_loader=delayed_loader(src6.get, k=1, sealed_from="2030-01-01"),
                               commission_per_share=0, slippage_bps=0, check_holes=False)
m0, s0 = mean_se(h0["pnl_dollar_gross"].dropna())
m1, s1 = mean_se(h1["pnl_dollar_gross"].dropna())
check("6 synchronous mean-reverting pair: delayed gross still positive", m0 > 5 * s0 and m1 > 3 * s1,
      f"(same-day {m0:.1f}+-{s0:.1f}, delayed {m1:.1f}+-{s1:.1f})")

# 7. review 2026-12-04: Compustat Global files keep a row on home-market holidays (local close carried forward, no
#    volume, close_usd still moving with FX). Such a row is not a close anyone could trade at, so it is never the
#    "next close": with `traded` given, the successor is the next day with volume.
d7 = pd.bdate_range("2018-12-21", periods=5)                    # 21 Fri, 24 Mon, 25 hol, 26 hol, 27 Thu
F7 = frame(d7, [396.1, 387.0, 387.0, 387.0, 385.5])
traded7 = lambda s: d7[[0, 1, 4]]
r = pnl_dollar._at_or_before(delayed_loader(lambda s: F7, k=1, sealed_from="2030-01-01", traded=traded7)("A"), d7[1])
check("7a holiday rows skipped: next close after 24 Dec is 27 Dec", r is not None and r["close"] == 385.5,
      f"(got {None if r is None else r['close']})")
r = pnl_dollar._at_or_before(delayed_loader(lambda s: F7, k=1, sealed_from="2030-01-01", traded=traded7)("A"), d7[2])
check("7b lookup dated on a holiday -> first traded close after it", r is not None and r["close"] == 385.5,
      f"(got {None if r is None else r['close']})")
r = pnl_dollar._at_or_before(delayed_loader(lambda s: F7, k=1, sealed_from="2030-01-01")("A"), d7[1])
check("7c without `traded` the old behaviour (holiday row used) is reproduced", r["close"] == 387.0,
      f"(got {r['close']})")

print(f"\n{sum(RES)}/{len(RES)} passed")
sys.exit(0 if all(RES) else 1)

"""
research/pipeline_stages.py -- the discovery -> pools -> search chain declared ONCE for lineage.py (2026-09-27).

Every script in the chain gets its stage from here (`stage(name)`) and calls `.record()` after a successful run, so
the dependency graph cannot drift between scripts. `python research/pipeline_stages.py` prints the whole chain's
status (up to date / stale and why).

Chain:
  episodic_scan (1D, WRDS) ─┐
  intraday_scan_1h ─────────┼─> adapter ─> comparison_arms ─> pit_eligibility ─> clean_pools ─> pool_spreads
  intraday_scan_4h ─────────┘                                      ▲                                   │
                              (tier-3 windows also feed pit_eligibility)          squeeze_features <─┘
                                                                       strategy_search <─ clean_pools, squeeze_features
Notes: squeeze_features rewrites the spread files IN PLACE, so the spread directories are ITS outputs and
pool_spreads declares only its report (otherwise a squeeze run would look like tampering with pool_spreads' output).
"""
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)

from lineage import Lineage

_R = "output/research"
_CORE = ["analysis.py", "universe_loader.py", "config.py", "stats.py", "data.py"]
_SPREAD_DIRS = ["output/results/1D", "output/results/1hr", "output/results/4hr"]
# Episodic window-grid offsets (bars): quarter steps of the scan's EPISODIC_STEP_BARS = 252 (equality checked by
# debug/_verify_episodic_grid_offset.py); the D18 report's arms differed by a median 42 days of grid placement.
_EPISODIC_STEP_BARS = 252
GRID_OFFSETS = tuple(_EPISODIC_STEP_BARS * k // 4 for k in (1, 2, 3))


def _declare(lin: Lineage) -> Lineage:
    lin.stage("episodic_scan",
              code=["research/wrds_deep_history_episodic_scan.py", "data_wrds.py", "research/rolling_adv_comparison.py"]
              + _CORE, inputs=["output/cache/wrds"],
              outputs=[f"{_R}/wrds_deep_history_episodic_scan_{n}.parquet" for n in
                       ("tier1", "tier2_windows", "tier2_confirmed", "tier3_pairs", "tier3_windows", "tier3_confirmed")],
              params={"lookback_years": 50, "d18_arm": "exclude"})
    # D18 sensitivity arm (Ross 2026-10-02): same scan with CRSP midpoint days and quote-only files INCLUDED
    lin.stage("episodic_scan_d18incl",
              code=["research/wrds_deep_history_episodic_scan.py", "data_wrds.py", "research/rolling_adv_comparison.py"]
              + _CORE, inputs=["output/cache/wrds", "output/cache/wrds/_quote_only"],
              outputs=[f"{_R}/wrds_deep_history_episodic_scan_{n}_d18incl.parquet" for n in
                       ("tier1", "tier2_windows", "tier2_confirmed", "tier3_pairs", "tier3_windows", "tier3_confirmed")],
              params={"lookback_years": 50, "d18_arm": "include"})
    # Grid-phase robustness arm (Ross 2026-10-07): Tier 2/3 window tests re-run with the window grid shifted; Tier 1
    # and Tier 3's candidate list are the offset-0 primary run's files (they do not depend on the grid).
    for off in GRID_OFFSETS:
        lin.stage(f"episodic_scan_grid{off}",
                  code=["research/wrds_deep_history_episodic_scan.py", "data_wrds.py",
                        "research/rolling_adv_comparison.py"] + _CORE,
                  inputs=["output/cache/wrds", f"{_R}/wrds_deep_history_episodic_scan_tier1.parquet",
                          f"{_R}/wrds_deep_history_episodic_scan_tier3_pairs.parquet"],
                  outputs=[f"{_R}/wrds_deep_history_episodic_scan_{n}_grid{off}.parquet" for n in
                           ("tier2_windows", "tier2_confirmed", "tier3_windows", "tier3_confirmed")],
                  params={"lookback_years": 50, "d18_arm": "exclude", "grid_offset": off})
    # Missing-volume arm (Ross 2026-10-28, BUG-D122): priced days without volume count as zero in the Tier 2/3 ADV gate;
    # Tier 1 and Tier 3's candidate list are the primary run's files (neither reads ADV).
    lin.stage("episodic_scan_advzero",
              code=["research/wrds_deep_history_episodic_scan.py", "data_wrds.py",
                    "research/rolling_adv_comparison.py"] + _CORE,
              inputs=["output/cache/wrds", f"{_R}/wrds_deep_history_episodic_scan_tier1.parquet",
                      f"{_R}/wrds_deep_history_episodic_scan_tier3_pairs.parquet"],
              outputs=[f"{_R}/wrds_deep_history_episodic_scan_{n}_advzero.parquet" for n in
                       ("tier2_windows", "tier2_confirmed", "tier3_windows", "tier3_confirmed")],
              params={"lookback_years": 50, "d18_arm": "exclude", "adv_missing": "zero"})
    for tf in ("1h", "4h"):
        lin.stage(f"intraday_scan_{tf}", code=["research/intraday_episodic_scan.py",
                                               "research/wrds_deep_history_episodic_scan.py"] + _CORE,
                  inputs=["output/cache", "output/research/intraday_cache_coverage.parquet"],
                  outputs=[f"{_R}/intraday_episodic_scan_{tf}_tier3_windows.parquet"], params={"tf": tf})
    lin.stage("adapter", code=["research/episodic_pairs_adapter.py"] + _CORE,
              inputs=["episodic_scan", "intraday_scan_1h", "intraday_scan_4h"],
              outputs=[f"{_R}/episodic_confirmed_pairs_adapter_output.parquet"])
    lin.stage("comparison_arms", code=["research/build_comparison_arm_pairs.py"], inputs=["adapter"],
              outputs=[f"{_R}/{n}_pairs.parquet" for n in ("purity", "hybrid", "tiered")])
    lin.stage("pit_eligibility", code=["research/purity_pit_eligibility.py"],
              inputs=["comparison_arms", "episodic_scan", "intraday_scan_1h", "intraday_scan_4h"],
              outputs=[f"{_R}/purity_pairs_pit_k{k}.parquet" for k in (1, 2)])
    lin.stage("clean_pools", code=["research/clean_pool_identity_pairs.py", "research/episodic_pairs_adapter.py"],
              inputs=["pit_eligibility"],
              outputs=[f"{_R}/purity_pairs_pit_k{k}_clean.parquet" for k in (1, 2)]
              + [f"{_R}/clean_pool_identity_pairs_report.parquet"])
    lin.stage("pool_spreads", code=["research/regenerate_pool_spread_series.py", "research/episodic_pairs_adapter.py"]
              + _CORE, inputs=["clean_pools"], outputs=[f"{_R}/regenerate_pool_spread_series_report.parquet"])
    lin.stage("squeeze_features", code=["research/squeeze_momentum_features.py"], inputs=["pool_spreads"],
              outputs=_SPREAD_DIRS)
    lin.stage("strategy_search", code=["research/strategy_search.py", "portfolio_sim.py", "portfolio_math.py",
                                       "pnl_dollar.py", "backtest.py", "deflated_sharpe.py"],
              inputs=["clean_pools", "squeeze_features", "docs/PREREGISTRATION_STRATEGY_SEARCH_2026-09-27.md"],
              outputs=[f"{_R}/strategy_search"])
    # Claim scripts (council 2026-12-01 R1: input manifests for every paper-cited result). Each records after a
    # successful run; inputs name upstream stages where one exists, else files/directories.
    for sfx in ("", "_cap"):   # C-009 (default configuration) and its capped-entry comparison arm (2026-12-02)
        lin.stage("edge_accounting" + sfx,   # recorded by the eval phase over the trade files the run phase wrote
                  code=["research/edge_accounting.py", "research/clean_pool_identity_pairs.py", "backtest.py",
                        "pnl_dollar.py", "portfolio_sim.py", "portfolio_math.py", "research/pit_wfa_trade_bootstrap.py"]
                  + _CORE,
                  inputs=["clean_pools", "comparison_arms", "output/results_wholehistory", "output/results/1D"]
                  + [f"{_R}/edge_accounting_trades_{a}_k{k}{sfx}.parquet" for a in ("wh", "pit") for k in (1, 2)],
                  outputs=[f"{_R}/edge_accounting_{n}k{k}{sfx}.parquet" for n in ("", "shapley_", "capsim_")
                           for k in (1, 2)],
                  params={"entry_cap": bool(sfx)})
    lin.stage("fullsample_gated_arm",   # C-010
              code=["research/fullsample_gated_arm.py", "research/clean_pool_identity_pairs.py"] + _CORE,
              inputs=["episodic_scan", "clean_pools"],
              outputs=[f"{_R}/fullsample_gated_arm_{n}.parquet" for n in ("pairs", "summary")])
    lin.stage("p2_share_class_real",   # C-011
              code=["research/p2_share_class_real.py", "research/p2_placebo_power.py", "research/p2_share_class_family.py",
                    "docs/PREREGISTRATION_P2_SHARE_CLASS_2026-12-01.md"],
              inputs=["output/cache/wrds", f"{_R}/p2_placebo_null_distribution.parquet"],
              outputs=[f"{_R}/p2_real_{n}.parquet" for n in ("pairyears", "summary")])
    lin.stage("a8_by_arm_gross",   # descriptive, post hoc (DECISIONS_2026-12-01 #6)
              code=["research/a8_by_arm_gross.py", "research/strategy_search.py", "pnl_dollar.py", "portfolio_sim.py",
                    "portfolio_math.py"],
              inputs=["strategy_search", "clean_pools"],
              outputs=[f"{_R}/a8_by_arm_gross_{n}.parquet" for n in ("selected", "all")])
    lin.stage("a8_delay_check",    # descriptive, post hoc: C-015 one-day-delayed execution (Ross 2026-12-03)
              code=["research/a8_delay_check.py", "research/strategy_search.py", "pnl_dollar.py", "portfolio_math.py",
                    "market_calendar.py"],
              inputs=["a8_by_arm_gross", "strategy_search", "clean_pools"],
              outputs=[f"{_R}/a8_delay_check_{n}.parquet" for n in ("cells", "trades")])
    return lin


def pipeline() -> Lineage:
    return _declare(Lineage())


def stage(name: str):
    return pipeline()._stages[name]


if __name__ == "__main__":
    for n, s in pipeline().status().items():
        print(f"{'OK   ' if s['up_to_date'] else 'STALE'}  {n:18s} {s['reason'][:150]}")

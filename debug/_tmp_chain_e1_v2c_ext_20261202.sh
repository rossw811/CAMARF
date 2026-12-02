#!/bin/bash
# E1 v2c EXTENSION (Ross 2026-12-01: claim focus on the false share by market, DECISIONS_2026-12-01 #6, #8); based on the 2026-11-12 v2c chain: v2b + top volatility bin without replacement (every stress
# day once). v2b seed 1 stopped at the guard (0.757); 5-seed proxy: v2c whole-history share 0.92-1.40 x real.
# 5 MORE seeds (20261029, 20261030, 20261031, 20261101, 20261102), declared before any of them ran; pooled with seeds
# 20261024-28 by the same estimator (DECISIONS_2026-12-01 #8). Same pipeline as the 2026-11-12 chain plus one guard
# (check_fail_closed). Worktree ~/CAMARF_e1; outputs kept in ~/CAMARF_e1_runs/v2c_seed<seed>/.
# ~11-13 h per seed measured on seeds 2-5; one heavy job at a time.
set -u
MAIN=~/CAMARF; E=~/CAMARF_e1; RUNS=~/CAMARF_e1_runs; PY=$MAIN/.venv/bin/python
L=$MAIN/logs/latest/latest_run_e1_v2c_ext_20261202.log
if pgrep -f "_tmp_chain_a8_cachyos" > /dev/null; then echo "$(date '+%F %T') A8 chain still running -- not started" >> $L; exit 1; fi
# bash keeps reading the file it opened: pull, then re-exec the pulled script (A8 relaunch 4, 2026-11-11)
if [ "${1:-}" != "--pulled" ]; then
  cd $MAIN && git pull -q --ff-only origin main || { echo "$(date '+%F %T') git pull failed -- STOPPED" >> $L; exit 1; }
  exec bash "$MAIN/debug/_tmp_chain_e1_v2c_ext_20261202.sh" --pulled
fi
cd $MAIN
echo "$(date '+%F %T') E1 v2c start; main at $(git log --oneline -1 | cut -c1-60)" >> $L
mkdir -p $RUNS
cd $E && git checkout -q --detach $(git -C $MAIN rev-parse HEAD) || { echo "checkout failed -- STOPPED" >> $L; exit 1; }
echo "$(date '+%F %T') E1 v2c worktree at $(git log --oneline -1 | cut -c1-60)" >> $L
ln -sfn $MAIN/.venv $E/.venv
clear_outputs() {   # placebo cache and every derived output of the worktree; never the real cache
  local W=$E/output/cache/wrds
  [ -L $W ] && { echo "GUARD: $W is a symlink -- STOPPED" >> $L; exit 1; }
  case "$(realpath -m $W)" in "$(realpath $E)"/*) ;; *) echo "GUARD: $W outside the worktree -- STOPPED" >> $L; exit 1;; esac
  rm -rf $W $E/output/cache/_universe_loader_memo $E/output/results $E/output/lineage $E/output/reports $E/output/research
  mkdir -p $W $E/output/research $E/logs/latest
}
for SEED in 20261029 20261030 20261031 20261101 20261102; do
  [ -d $RUNS/v2c_seed$SEED ] && { echo "$(date '+%F %T') [$SEED] already complete, skipped" >> $L; continue; }
  O=$E/output/research
  run() { local name=$1; shift; echo "$(date '+%F %T') [$SEED] START $name" >> $L
    "$@" > $O/_stdout_e1v2c_$name.log 2>&1 || { echo "$(date '+%F %T') [$SEED] FAILED $name -- STOPPED" >> $L; exit 1; }
    echo "$(date '+%F %T') [$SEED] done $name" >> $L; }
  clear_outputs
  run build $PY -u research/placebo_discovery_e1.py build --src $MAIN/output/cache/wrds --dst $E/output/cache/wrds --seed $SEED --version v2c
  run check_us_plants $PY -c "
import sys, pandas as pd; sys.path.insert(0, '.')
from research.wrds_deep_history_episodic_scan import load_membership_gate
P = pd.read_parquet('output/cache/wrds/_e1_plants.parquet'); us = P[P.arm == 'us']
m, pm = load_membership_gate()
bad = [r.plant for r in us.itertuples() if pm.get(r.plant) is None or m[m.permno == pm[r.plant]].empty]
print(len(us), 'US plants;', len(bad), 'unresolved', bad[:5]); sys.exit(1 if bad or len(us) == 0 else 0)"
  echo "$(date '+%F %T') [$SEED] START discovery" >> $L
  # own process group (setsid execs in place, so $! = PGID): the guard kills the pool workers too (2026-11-12: a
  # plain kill left 15 orphaned workers holding ~27 GB on CachyOS)
  setsid $PY -u research/wrds_deep_history_episodic_scan.py --fresh --d18 exclude > $O/_stdout_e1v2c_discovery.log 2>&1 &
  DPID=$!
  until grep -q "\[TIER 1\] Saved ->" $O/_stdout_e1v2c_discovery.log 2>/dev/null || ! kill -0 $DPID 2>/dev/null; do sleep 60; done
  if ! $PY -u research/placebo_discovery_e1.py check_tier1 --research $O --real-research $MAIN/output/research >> $L 2>&1; then
    kill -- -$DPID 2>/dev/null; echo "$(date '+%F %T') [$SEED] GUARD: tier-1 candidate gap -- discovery killed, STOPPED" >> $L; exit 1
  fi
  wait $DPID || { echo "$(date '+%F %T') [$SEED] FAILED discovery -- STOPPED" >> $L; exit 1; }
  echo "$(date '+%F %T') [$SEED] done discovery" >> $L
  run adapter $PY -u research/episodic_pairs_adapter.py --fresh
  run comparison_arms $PY -u research/build_comparison_arm_pairs.py
  run pit_eligibility $PY -u research/purity_pit_eligibility.py
  run clean_pools $PY -u research/clean_pool_identity_pairs.py
  # 2026-12-02: seeds 1-5 ran before the fail-closed pool rule (139d531b). Stop if it removes any planted pair; log how
  # many other pairs it alone removed (recovery reads pools; the false share reads Tier 3 windows, not pools).
  run check_fail_closed $PY -c "
import sys, pandas as pd
R = pd.read_parquet('output/research/clean_pool_identity_pairs_report.parquet')
P = set(pd.read_parquet('output/cache/wrds/_e1_plants.parquet')['plant'])
pl = R.symbol_a.isin(P) | R.symbol_b.isin(P)
new = R.identity_unchecked | R.company_unknown
old = R.identity | R.same_company | R.unverified_leg | R.dlc_twin | R.structural
print('plant pairs removed by the new rule:', int((pl & new).sum()), '| other pairs removed by it alone:', int((~pl & new & ~old).sum()))
sys.exit(1 if (pl & new).any() else 0)"
  run score $PY -u research/placebo_discovery_e1.py score --research $O --dst $E/output/cache/wrds --real-research $MAIN/output/research
  mkdir -p $RUNS/v2c_seed$SEED && mv $O $RUNS/v2c_seed$SEED/research && cp $E/output/cache/wrds/_e1_*.parquet $RUNS/v2c_seed$SEED/
  echo "$(date '+%F %T') [$SEED] seed complete -> $RUNS/v2c_seed$SEED" >> $L
done
echo "$(date '+%F %T') E1 v2c extension complete" >> $L

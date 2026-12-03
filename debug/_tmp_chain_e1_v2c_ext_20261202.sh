#!/bin/bash
# E1 v2c EXTENSION (Ross 2026-12-01: claim focus on the false share by market, DECISIONS_2026-12-01 #6, #8); based on the 2026-11-12 v2c chain: v2b + top volatility bin without replacement (every stress
# day once). v2b seed 1 stopped at the guard (0.757); 5-seed proxy: v2c whole-history share 0.92-1.40 x real.
# 5 MORE seeds (20261029, 20261030, 20261031, 20261101, 20261102), declared before any of them ran; pooled with seeds
# 20261024-28 by the same estimator (DECISIONS_2026-12-01 #8). Same pipeline as the 2026-11-12 chain plus one guard
# (check_fail_closed). Worktree ~/CAMARF_e1; outputs kept in ~/CAMARF_e1_runs/v2c_seed<seed>/.
# ~11-13 h per seed measured on seeds 2-5; one heavy job at a time.
#
# SAFE TO STOP AT ANY TIME (Ross 2026-12-02: "make it so the scripts can save at anytime"). Kill the chain and the
# discovery process group whenever; relaunch the same command to resume:
#   - $RUNS/_inprogress holds "<seed> <commit>" of the seed being computed. A relaunch finishes that seed on the commit
#     it started on (the worktree is checked out there), so one seed never mixes code versions; later seeds use main.
#   - each finished step leaves $O/_done_<step>; a resumed seed skips those steps and reruns the interrupted one.
#   - discovery resumes inside a tier from the scan's own checkpoints (atomic part files); its lineage guard reuses
#     them only when inputs and code are unchanged, else it moves them to a backup and starts the tier clean.
#   - a completed seed is moved to $RUNS/v2c_seed<seed>/ and never recomputed.
set -u
# E1_* overrides exist only for debug/_verify_chain_resume_e1.sh (a throwaway repo and a stub python); unset in real runs
MAIN=${E1_MAIN:-$HOME/CAMARF}; E=${E1_WT:-$HOME/CAMARF_e1}; RUNS=${E1_RUNS:-$HOME/CAMARF_e1_runs}
PY=${E1_PY:-$MAIN/.venv/bin/python}; SEEDS=${E1_SEEDS:-"20261029 20261030 20261031 20261101 20261102"}
L=$MAIN/logs/latest/latest_run_e1_v2c_ext_20261202.log
STAMP=$RUNS/_inprogress
if pgrep -f "_tmp_chain_a8_cachyos" > /dev/null; then echo "$(date '+%F %T') A8 chain still running -- not started" >> $L; exit 1; fi
# bash keeps reading the file it opened: pull, then re-exec the pulled script (A8 relaunch 4, 2026-11-11)
if [ "${1:-}" != "--pulled" ] && [ -z "${E1_NOPULL:-}" ]; then
  cd $MAIN && git pull -q --ff-only origin main || { echo "$(date '+%F %T') git pull failed -- STOPPED" >> $L; exit 1; }
  exec bash "$MAIN/debug/_tmp_chain_e1_v2c_ext_20261202.sh" --pulled
fi
cd $MAIN
HEAD_C=$(git rev-parse HEAD)
echo "$(date '+%F %T') E1 v2c start; main at $(git log --oneline -1 | cut -c1-60)" >> $L
mkdir -p $RUNS $MAIN/logs/latest
ln -sfn $MAIN/.venv $E/.venv
clear_outputs() {   # placebo cache and every derived output of the worktree; never the real cache
  local W=$E/output/cache/wrds
  [ -L $W ] && { echo "GUARD: $W is a symlink -- STOPPED" >> $L; exit 1; }
  case "$(realpath -m $W)" in "$(realpath $E)"/*) ;; *) echo "GUARD: $W outside the worktree -- STOPPED" >> $L; exit 1;; esac
  rm -rf $W $E/output/cache/_universe_loader_memo $E/output/results $E/output/lineage $E/output/reports $E/output/research
  mkdir -p $W $E/output/research $E/logs/latest
}
for SEED in $SEEDS; do
  # complete = research/ moved in, the last step below (a kill during the final copy leaves the seed incomplete)
  [ -d $RUNS/v2c_seed$SEED/research ] && { echo "$(date '+%F %T') [$SEED] already complete, skipped" >> $L; continue; }
  O=$E/output/research
  if [ -f $STAMP ] && [ "$(cut -d' ' -f1 $STAMP)" = "$SEED" ]; then
    C=$(cut -d' ' -f2 $STAMP); RESUME=1
  else
    C=$HEAD_C; RESUME=0
  fi
  cd $E && git checkout -q --detach $C || { echo "$(date '+%F %T') [$SEED] checkout $C failed -- STOPPED" >> $L; exit 1; }
  if [ $RESUME = 1 ]; then
    echo "$(date '+%F %T') [$SEED] RESUME at $(git log --oneline -1 | cut -c1-60); done: $(cd $O && ls _done_* 2>/dev/null | sed 's/_done_//' | tr '\n' ' ')" >> $L
  else
    clear_outputs
    echo "$SEED $C" > $STAMP.tmp && mv $STAMP.tmp $STAMP
    echo "$(date '+%F %T') [$SEED] fresh at $(git log --oneline -1 | cut -c1-60)" >> $L
  fi
  run() { local name=$1; shift
    [ -f $O/_done_$name ] && { echo "$(date '+%F %T') [$SEED] skip $name (done)" >> $L; return; }
    echo "$(date '+%F %T') [$SEED] START $name" >> $L
    "$@" > $O/_stdout_e1v2c_$name.log 2>&1 || { echo "$(date '+%F %T') [$SEED] FAILED $name -- STOPPED" >> $L; exit 1; }
    touch $O/_done_$name
    echo "$(date '+%F %T') [$SEED] done $name" >> $L; }
  run build $PY -u research/placebo_discovery_e1.py build --src $MAIN/output/cache/wrds --dst $E/output/cache/wrds --seed $SEED --version v2c
  run check_us_plants $PY -c "
import sys, pandas as pd; sys.path.insert(0, '.')
from research.wrds_deep_history_episodic_scan import load_membership_gate
P = pd.read_parquet('output/cache/wrds/_e1_plants.parquet'); us = P[P.arm == 'us']
m, pm = load_membership_gate()
bad = [r.plant for r in us.itertuples() if pm.get(r.plant) is None or m[m.permno == pm[r.plant]].empty]
print(len(us), 'US plants;', len(bad), 'unresolved', bad[:5]); sys.exit(1 if bad or len(us) == 0 else 0)"
  if [ -f $O/_done_discovery ]; then
    echo "$(date '+%F %T') [$SEED] skip discovery (done)" >> $L
  else
    echo "$(date '+%F %T') [$SEED] START discovery" >> $L
    # own process group (setsid execs in place, so $! = PGID): the guard kills the pool workers too (2026-11-12: a
    # plain kill left 15 orphaned workers holding ~27 GB on CachyOS). Log appended: a resumed run keeps the earlier part.
    setsid $PY -u research/wrds_deep_history_episodic_scan.py --fresh --d18 exclude >> $O/_stdout_e1v2c_discovery.log 2>&1 &
    DPID=$!
    if [ ! -f $O/_done_check_tier1 ]; then
      until grep -q "\[TIER 1\] Saved ->" $O/_stdout_e1v2c_discovery.log 2>/dev/null || ! kill -0 $DPID 2>/dev/null; do sleep 60; done
      if ! $PY -u research/placebo_discovery_e1.py check_tier1 --research $O --real-research $MAIN/output/research >> $L 2>&1; then
        kill -- -$DPID 2>/dev/null; echo "$(date '+%F %T') [$SEED] GUARD: tier-1 candidate gap -- discovery killed, STOPPED" >> $L; exit 1
      fi
      touch $O/_done_check_tier1
    fi
    wait $DPID || { echo "$(date '+%F %T') [$SEED] FAILED discovery -- STOPPED" >> $L; exit 1; }
    grep "lineage:" $O/_stdout_e1v2c_discovery.log | tail -1 | sed "s/^/$(date '+%F %T') [$SEED] /" >> $L
    touch $O/_done_discovery
    echo "$(date '+%F %T') [$SEED] done discovery" >> $L
  fi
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
  mkdir -p $RUNS/v2c_seed$SEED && cp $E/output/cache/wrds/_e1_*.parquet $RUNS/v2c_seed$SEED/ \
    && echo "$C" > $RUNS/v2c_seed$SEED/commit.txt && mv $O $RUNS/v2c_seed$SEED/research \
    || { echo "$(date '+%F %T') [$SEED] FAILED saving the seed -- STOPPED" >> $L; exit 1; }
  rm -f $STAMP
  echo "$(date '+%F %T') [$SEED] seed complete at ${C:0:9} -> $RUNS/v2c_seed$SEED" >> $L
done
echo "$(date '+%F %T') E1 v2c extension complete" >> $L

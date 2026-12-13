#!/bin/bash
# 2026-12-13 Amendment 6 sensitivity arm (monthly re-decided membership, `--arm dyn`) re-run on the CURRENT pools and code
# (A8: k1 797 / k2 69 pairs, BUG-D121/D122/D123 fixed). The 2026-10-25 run (code 8b44e622, pools 759 / 64) is what draft
# s4.3 cites as "not repeated on the current ones". Ross 2026-12-13: "run the rerun". Nothing is re-discovered and no
# rule changes: same grid, splits, criterion; only the inputs are the current ones. Every step stops the chain on failure.
cd ~/CAMARF || exit 1
L=logs/latest/latest_run_a6_rerun_20261213.log; S=output/research; PY=.venv/bin/python
export PYTHONUTF8=1
if [ "$1" != "--pulled" ]; then
  git pull -q --ff-only origin main || { echo "$(date '+%F %T') git pull failed -- STOPPED" >> $L; exit 1; }
  exec bash "$0" --pulled
fi
run() { local name=$1; shift; echo "$(date '+%F %T') START $name: $*" >> $L
  "$@" > $S/_stdout_a6r_$name.log 2>&1 || { echo "$(date '+%F %T') FAILED $name -- STOPPED" >> $L; exit 1; }
  echo "$(date '+%F %T') done $name" >> $L; }
seal_gate() { $PY seal.py --audit > $S/_stdout_a6r_seal_audit_$1.log 2>&1 \
  || { echo "$(date '+%F %T') GUARD: live caches hold sealed rows ($1) -- STOPPED" >> $L; exit 1; }
  echo "$(date '+%F %T') seal audit ($1): 0 live files with sealed rows" >> $L; }

echo "$(date '+%F %T') start: $(git log --oneline -1 | cut -c1-90) on $(hostname)" >> $L
seal_gate start
# The 2026-10-25 outputs are kept, never overwritten.
K=$S/_superseded_a6_20261025; mkdir -p $K
for f in $S/strategy_search/*_dyn.parquet $S/strategy_search/trials_dyn.json \
         $S/purity_pairs_pit_k1_clean_dyn.parquet $S/purity_pairs_pit_k2_clean_dyn.parquet; do
  [ -e "$f" ] && { cp -n "$f" $K/ || exit 1; }; done
[ -s $K/summary_dyn.parquet ] || { echo "GUARD: no 2026-10-25 summary_dyn to keep -- STOPPED" >> $L; exit 1; }
echo "$(date '+%F %T') 2026-10-25 A6 outputs kept in $K: $(ls $K | wc -l) files" >> $L

run verify_dyn $PY -u debug/_verify_dynamic_pool_amendment6.py
run verify_gate $PY -u debug/_verify_eligible_from_gate.py
run build_dyn $PY -u research/build_dynamic_pools.py
$PY - <<'EOF' >> $L 2>&1 || { echo "$(date '+%F %T') GUARD: dyn pools differ from the clean pools -- STOPPED" >> $L; exit 1; }
import pandas as pd
c = ["symbol_a", "symbol_b", "tf_label", "eligible_from"]
for k in (1, 2):
    a = pd.read_parquet(f"output/research/purity_pairs_pit_k{k}_clean.parquet")[c].sort_values(c[:3]).reset_index(drop=True)
    b = pd.read_parquet(f"output/research/purity_pairs_pit_k{k}_clean_dyn.parquet")[c].sort_values(c[:3]).reset_index(drop=True)
    same = a.equals(b)
    print(f"dyn pool k{k}: {len(b)} pairs; same pairs + eligible_from as the A8 clean pool ({len(a)}): {same}")
    assert same
EOF
seal_gate before_search
T0=$(date +%s)
run search_run_dyn $PY -u research/strategy_search.py run --fresh --arm dyn
DT=$(( $(date +%s) - T0 ))
for p in pit_k1_dyn pit_k2_dyn; do n=$(find $S/strategy_search/$p -maxdepth 1 -name "*.parquet" -newermt "@$T0" | wc -l)
  echo "$(date '+%F %T') $p: $n fresh trade files; run took ${DT}s" >> $L
  [ "$n" -eq 216 ] || { echo "GUARD: expected 216 fresh files in $p -- STOPPED" >> $L; exit 1; }; done
[ "$DT" -ge 120 ] || { echo "GUARD: 432 backtests in ${DT}s is implausible -- STOPPED" >> $L; exit 1; }
# Combined trial count: A8 primary 1,728 (as passed in the A8 chain) + hlbc 432 + this arm 432 = 2,592 (most conservative).
run search_eval_dyn $PY -u research/strategy_search.py eval --arm dyn --n-trials-combined 2592
echo "$(date '+%F %T') A6 rerun chain complete" >> $L

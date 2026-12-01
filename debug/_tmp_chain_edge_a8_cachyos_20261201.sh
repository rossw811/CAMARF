#!/bin/bash
# Edge accounting re-run on the A8 code (Ross: queued "edge-accounting rerun on the A8 pools", recommendations taken
# 2026-12-01). Design unchanged (docs/EDGE_ACCOUNTING_DESIGN_2026-10-25.md + the 11-04 span / capital-sim fixes). Why: the
# 11-04 run (fb8929e3) predates BUG-D123 (rolling half-life, fixed a0e3676e / e53db23c / 2aa51cbb); A8's pools equal A7's,
# but its half-lives (time stop, half-life gate) and trades differ. All four phases: the whole-history spreads must be
# rebuilt with the fixed half-life too. The 11-04 outputs are kept. One heavy job (nothing else runs on CachyOS).
cd ~/CAMARF || exit 1
L=logs/latest/latest_run_edge_a8_20261201.log; S=output/research; PY=.venv/bin/python
export PYTHONUTF8=1
echo "$(date '+%F %T') start: $(git log --oneline -1 | cut -c1-90) on $(hostname)" >> $L
K=$S/_superseded_edge_20261104; mkdir -p $K
for f in $S/edge_accounting_*.parquet; do cp -n "$f" $K/ || { echo "$(date '+%F %T') keep failed -- STOPPED" >> $L; exit 1; }; done
[ -d output/results_wholehistory ] && { [ -e $K/results_wholehistory ] || cp -r output/results_wholehistory $K/results_wholehistory \
  || { echo "$(date '+%F %T') keep wh failed -- STOPPED" >> $L; exit 1; }; }
echo "$(date '+%F %T') 11-04 outputs kept in $K" >> $L
$PY seal.py --audit > logs/edge_a8_seal_audit.log 2>&1 || { echo "$(date '+%F %T') GUARD: sealed rows in live caches -- STOPPED" >> $L; exit 1; }
echo "$(date '+%F %T') seal audit: 0 live files with sealed rows" >> $L
run() { local name=$1; shift; echo "$(date '+%F %T') START $name" >> $L
  "$@" > logs/edge_a8_$name.log 2>&1 || { echo "$(date '+%F %T') FAILED $name -- STOPPED" >> $L; exit 1; }
  echo "$(date '+%F %T') done $name" >> $L; }
run pools   nice -n 10 $PY -u research/edge_accounting.py pools
run spreads nice -n 10 $PY -u research/edge_accounting.py spreads
run run     nice -n 10 $PY -u research/edge_accounting.py run
run eval    nice -n 10 $PY -u research/edge_accounting.py eval
echo "$(date '+%F %T') edge accounting complete" >> $L

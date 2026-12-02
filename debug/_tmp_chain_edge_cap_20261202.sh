#!/bin/bash
# Capped-entry edge-accounting comparison arm (Ross 2026-12-01 decision list #1, "go with the recommendation"; council
# finding 2): research/edge_accounting.py run/eval --entry-cap (ENTRY_ZSCORE_MAX = STOP_ZSCORE). Pools and spreads are
# the existing ones (shared with C-009). Queued behind the E1 seed extension: one heavy job at a time on CachyOS.
set -u
MAIN=~/CAMARF; PY=$MAIN/.venv/bin/python
L=$MAIN/logs/latest/latest_run_edge_cap_20261202.log
echo "$(date '+%F %T') queued; waiting for the E1 seed extension chain to exit" >> $L
while pgrep -f "_tmp_chain_e1_v2c_ext_20261202" > /dev/null; do sleep 300; done
if ! grep -q "E1 v2c extension complete" $MAIN/logs/latest/latest_run_e1_v2c_ext_20261202.log; then
  echo "$(date '+%F %T') E1 extension chain exited WITHOUT completing -- not started (check it first)" >> $L; exit 1
fi
cd $MAIN && git pull -q --ff-only origin main || { echo "$(date '+%F %T') git pull failed -- STOPPED" >> $L; exit 1; }
echo "$(date '+%F %T') start; main at $(git log --oneline -1 | cut -c1-60)" >> $L
for ph in run eval; do
  echo "$(date '+%F %T') START $ph --entry-cap" >> $L
  $PY -u research/edge_accounting.py $ph --entry-cap > $MAIN/logs/edge_cap_${ph}_20261202.log 2>&1 \
    || { echo "$(date '+%F %T') FAILED $ph -- STOPPED" >> $L; exit 1; }
  echo "$(date '+%F %T') done $ph" >> $L
done
echo "$(date '+%F %T') edge cap complete" >> $L

#!/bin/bash
# Capped-entry edge-accounting comparison arm (Ross 2026-12-01 decision list #1, "go with the recommendation"; council
# finding 2): research/edge_accounting.py run/eval --entry-cap (ENTRY_ZSCORE_MAX = STOP_ZSCORE). Pools and spreads are
# the existing ones (shared with C-009). Queued behind the E1 seed extension: one heavy job at a time on CachyOS.
#
# SAFE TO STOP AT ANY TIME (Ross 2026-12-02). Relaunch the same command to resume: the run phase writes each (arm, k)
# trade file atomically and, with --resume, skips the files already on disk. It resumes only when the code fingerprint
# (every tracked .py blob in main) equals the one stamped at the first launch; after any code change it recomputes all.
set -u
MAIN=~/CAMARF; PY=$MAIN/.venv/bin/python
L=$MAIN/logs/latest/latest_run_edge_cap_20261202.log
STAMP=$MAIN/output/research/_edge_cap_inprogress
echo "$(date '+%F %T') queued; waiting for the E1 seed extension chain to exit" >> $L
while pgrep -f "_tmp_chain_e1_v2c_ext_20261202" > /dev/null; do sleep 300; done
if ! grep -q "E1 v2c extension complete" $MAIN/logs/latest/latest_run_e1_v2c_ext_20261202.log; then
  echo "$(date '+%F %T') E1 extension chain exited WITHOUT completing -- not started (check it first)" >> $L; exit 1
fi
cd $MAIN && git pull -q --ff-only origin main || { echo "$(date '+%F %T') git pull failed -- STOPPED" >> $L; exit 1; }
FP=$(git ls-files -s -- '*.py' | sha1sum | cut -c1-16)
if [ -f $STAMP ] && [ "$(cat $STAMP)" = "$FP" ]; then
  RES=--resume; echo "$(date '+%F %T') RESUME (code fingerprint $FP unchanged); main at $(git log --oneline -1 | cut -c1-60)" >> $L
else
  RES=; echo "$FP" > $STAMP.tmp && mv $STAMP.tmp $STAMP
  echo "$(date '+%F %T') start fresh (fingerprint $FP); main at $(git log --oneline -1 | cut -c1-60)" >> $L
fi
for ph in run eval; do
  echo "$(date '+%F %T') START $ph --entry-cap" >> $L
  $PY -u research/edge_accounting.py $ph --entry-cap $([ $ph = run ] && echo $RES) >> $MAIN/logs/edge_cap_${ph}_20261202.log 2>&1 \
    || { echo "$(date '+%F %T') FAILED $ph -- STOPPED" >> $L; exit 1; }
  echo "$(date '+%F %T') done $ph" >> $L
done
rm -f $STAMP
echo "$(date '+%F %T') edge cap complete" >> $L

#!/bin/bash
# Stop-anytime resume of the E1 seed chain (Ross 2026-12-02: "make it so the scripts can save at anytime").
# Runs the real chain against a throwaway git repo + worktree, with a stub python that records each step and can die
# once at a chosen step (a kill). Checks:
#   1. the killed run stops at that step and leaves the in-progress stamp "<seed> <commit>"
#   2. the relaunch does NOT recompute the seed's finished steps (build, check_us_plants, discovery)
#   3. the relaunched seed finishes on the commit it started on although main moved; the next seed uses the new main
#   4. both seeds complete, the stamp is gone, and a third launch recomputes nothing
# Usage (CachyOS or any Linux with setsid): bash debug/_verify_chain_resume_e1.sh [chain.sh]
set -u
CHAIN=$(realpath "${1:-debug/_tmp_chain_e1_v2c_ext_20261202.sh}")
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
pass=0; fail=0
check() { if eval "$2"; then echo "[PASS] $1"; pass=$((pass+1)); else echo "[FAIL] $1 ($3)"; fail=$((fail+1)); fi; }

git init -q "$T/main"; cd "$T/main"; git config user.email t@t; git config user.name t
echo 1 > f; git add f; git commit -qm c1; C1=$(git rev-parse HEAD)
git worktree add -q --detach "$T/wt" HEAD
cat > "$T/py" <<EOF
#!/bin/bash
case "\$*" in
  *placebo_discovery_e1.py\ build*) s=build ;;
  *load_membership_gate*) s=check_us_plants ;;
  *wrds_deep_history_episodic_scan.py*) s=discovery ;;
  *check_tier1*) s=check_tier1 ;;
  *episodic_pairs_adapter*) s=adapter ;;
  *build_comparison_arm_pairs*) s=comparison_arms ;;
  *purity_pit_eligibility*) s=pit_eligibility ;;
  *clean_pool_identity_pairs*) s=clean_pools ;;
  *identity_unchecked*) s=check_fail_closed ;;
  *placebo_discovery_e1.py\ score*) s=score ;;
  *) s=unknown ;;
esac
echo "\$s" >> "$T/calls"
if [ -f "$T/fail_at" ] && [ "\$(cat "$T/fail_at")" = "\$s" ]; then rm "$T/fail_at"; exit 1; fi
[ \$s = build ] && touch output/cache/wrds/_e1_plants.parquet
[ \$s = discovery ] && { echo "lineage: stub"; echo "[TIER 1] Saved -> stub"; }
exit 0
EOF
chmod +x "$T/py"
export E1_MAIN="$T/main" E1_WT="$T/wt" E1_RUNS="$T/runs" E1_PY="$T/py" E1_SEEDS="11 22" E1_NOPULL=1
n() { grep -cx "$1" "$T/calls" 2>/dev/null || true; }

# run 1: killed at the adapter step of seed 11
echo adapter > "$T/fail_at"
bash "$CHAIN" > /dev/null 2>&1; rc1=$?
check "1 killed run stops, stamp = seed 11 at c1" '[ $rc1 -ne 0 ] && [ "$(cat $T/runs/_inprogress 2>/dev/null)" = "11 $C1" ]' \
      "rc $rc1, stamp '$(cat $T/runs/_inprogress 2>/dev/null)'"

# main moves on (a new commit), then relaunch
cd "$T/main"; echo 2 > f; git commit -qam c2; C2=$(git rev-parse HEAD); rm -f "$T/calls"
bash "$CHAIN" > /dev/null 2>&1; rc2=$?
check "2 relaunch skips seed 11's finished steps (build/discovery ran once, for seed 22 only)" \
      '[ $rc2 -eq 0 ] && [ "$(n build)" = 1 ] && [ "$(n discovery)" = 1 ] && [ "$(n check_us_plants)" = 1 ] && [ "$(n adapter)" = 2 ]' \
      "rc $rc2, build $(n build), discovery $(n discovery), adapter $(n adapter)"
check "3 seed 11 finished on c1 (its start), seed 22 on c2 (new main)" \
      '[ "$(cat $T/runs/v2c_seed11/commit.txt 2>/dev/null)" = "$C1" ] && [ "$(cat $T/runs/v2c_seed22/commit.txt 2>/dev/null)" = "$C2" ]' \
      "11: $(cat $T/runs/v2c_seed11/commit.txt 2>/dev/null | cut -c1-9), 22: $(cat $T/runs/v2c_seed22/commit.txt 2>/dev/null | cut -c1-9)"
rm -f "$T/calls"
bash "$CHAIN" > /dev/null 2>&1; rc3=$?
check "4 both seeds complete, stamp gone, a third launch recomputes nothing" \
      '[ $rc3 -eq 0 ] && [ -d $T/runs/v2c_seed11/research ] && [ -d $T/runs/v2c_seed22/research ] && [ ! -f $T/runs/_inprogress ] && [ ! -s $T/calls ]' \
      "rc $rc3, calls '$(cat $T/calls 2>/dev/null | tr '\n' ' ')'"
echo; echo "$pass passed, $fail failed"
[ $fail -eq 0 ]

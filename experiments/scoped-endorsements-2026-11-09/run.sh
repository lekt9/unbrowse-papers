#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
SAMPLES=${SAMPLES:-10000}
STEPS=${STEPS:-40}
export NO_COLOR=1
if [[ "$("$QUINT" --version)" != '0.33.1' ]]; then
  echo 'This experiment requires Quint 0.33.1' >&2
  exit 2
fi
"$QUINT" typecheck endorsements.qnt
"$QUINT" test endorsements.qnt --main=scoped --match='^scoped_' --seed=0x1
# These weakened policies must fail an assertion, rather than merely failing to parse or run.
expect_assertion_failure() {
  local module=$1
  local test=$2
  local output=$3
  local rc=0
  "$QUINT" test endorsements.qnt --main="$module" --match="$test" --seed=0x1 > "$output" 2>&1 || rc=$?
  if [[ "$rc" == 0 ]] || ! grep -q 'QNT508' "$output"; then
    cat "$output"
    echo "Expected assertion violation in $module" >&2
    exit 1
  fi
  echo "EXPECTED_ASSERTION_FAILURE $module $test"
}
expect_assertion_failure unsafe_rank_override scoped_rejected_and_allowed_paths_are_reachable unsafe-rank.log
expect_assertion_failure unsafe_warning_ban scoped_warning_cannot_erase_influence unsafe-warning.log
for seed in 0x1 0x2; do
  echo "all_invariants samples=$SAMPLES steps=$STEPS seed=$seed"
  "$QUINT" run endorsements.qnt --main=scoped --invariant=all_invariants \
    --seed="$seed" --max-samples="$SAMPLES" --max-steps="$STEPS" --verbosity=1
done
echo 'SCOPED_ENDORSEMENTS_COMPLETE'

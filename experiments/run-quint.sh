#!/bin/sh
# The Quint gate: type-check every model in this repo, then run the fast deterministic checks.
# The long sweeps (20k sequences, the 1,944-policy grid) stay manual: CI guards against drift,
# it does not re-run a 36-minute evaluation on every push.
set -eu
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
find . -name '*.qnt' -not -path './*/results/*' | sort | while read -r f; do
  "$QUINT" typecheck "$f" >/dev/null || { echo "typecheck failed: $f"; exit 1; }
done
echo 'typecheck: all models'
for model in quint-pick-2026-11-10 quint-supply-concentration-2026-11-10 quint-loop-2026-11-10 quint-coins-rc-2026-11-10; do
  echo "== $model"
  QUINT="$QUINT" sh "$model/check.sh"
done
echo '== scoped endorsements (the shared safety boundary)'
"$QUINT" test scoped-endorsements-2026-11-09/endorsements.qnt --main=scoped --match='scoped_' --seed=0x1
echo QUINT_ALL_PASSED

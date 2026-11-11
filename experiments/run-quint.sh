#!/bin/sh
# The Quint gate: type-check every model in this repo, then run the fast deterministic checks.
# The models that predate the decisions of 10 Nov 2026 were removed that day (they are in this branch's history).
set -eu
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
find . -name '*.qnt' -not -path './*/results/*' | sort | while read -r f; do
  "$QUINT" typecheck "$f" >/dev/null || { echo "typecheck failed: $f"; exit 1; }
done
echo 'typecheck: all models'
for model in quint-coins-rc-2026-11-10 quint-failcap-2026-11-11; do
  echo "== $model"
  QUINT="$QUINT" SAMPLES=0 bash "$model/check.sh"
done
echo QUINT_ALL_PASSED

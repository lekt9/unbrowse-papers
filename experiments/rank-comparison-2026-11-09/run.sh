#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
SAMPLES=${SAMPLES:-10000}
STEPS=${STEPS:-25}
version=$("$QUINT" --version)
if [[ "$version" != "0.33.1" ]]; then
  echo "Expected Quint 0.33.1; found $version" >&2
  exit 2
fi
python3 - <<'PY'
from pathlib import Path
import hashlib
expected = Path('source.sha256').read_text().split()[0]
assert hashlib.sha256(Path('coins-source.qnt').read_bytes()).hexdigest() == expected, 'Frozen model changed'
PY
"$QUINT" typecheck comparison.qnt
"$QUINT" test comparison.qnt --main=comparison --match='^comparison_' --seed=0x1
for seed in 0x1 0x2; do
  echo "candidate_invariants samples=$SAMPLES steps=$STEPS seed=$seed"
  "$QUINT" run comparison.qnt --main=comparison --invariant=candidate_invariants \
    --seed="$seed" --max-samples="$SAMPLES" --max-steps="$STEPS" --verbosity=1
done
"$QUINT" repl -q -r comparison.qnt::comparison \
  'candidate_report' 'mature_report' 'dust_report' 'pump_comparison' 'identity_comparison' 'unseen_break_report' </dev/null
echo 'RANK_COMPARISON_COMPLETE'

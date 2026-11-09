#!/bin/sh
# Deterministic gate for the closed-loop model.
set -eu
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
"$QUINT" typecheck loop.qnt
"$QUINT" test loop.qnt --main=tests --seed=0x1
"$QUINT" run loop.qnt --main=numbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=report.now.itf.json --verbosity=1 >/dev/null
python3 - <<'PY'
import json
a=json.load(open('report.itf.json'))['states'][-1]
b=json.load(open('report.now.itf.json'))['states'][-1]
pick=lambda s:[v for k,v in s.items() if 'out' in k][0]
if pick(a)!=pick(b):
    raise SystemExit('report.itf.json no longer matches loop.qnt; regenerate and review it')
print('LOOP_CHECK_PASSED (report values match the model)')
PY
rm -f report.now.itf.json

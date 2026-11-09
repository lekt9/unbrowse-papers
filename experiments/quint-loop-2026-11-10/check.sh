#!/bin/sh
# Deterministic gate for the closed-loop model.
set -eu
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
"$QUINT" typecheck economics.qnt
"$QUINT" typecheck loop.qnt
"$QUINT" typecheck hold.qnt
"$QUINT" typecheck demandfacts.qnt
"$QUINT" test loop.qnt --main=tests --seed=0x1
"$QUINT" test hold.qnt --main=holdtests --seed=0x1
"$QUINT" test demandfacts.qnt --main=demandtests --seed=0x1
"$QUINT" run hold.qnt --main=holdnumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=hold.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run demandfacts.qnt --main=demandnumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=demand.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run loop.qnt --main=numbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=report.now.itf.json --verbosity=1 >/dev/null
python3 - <<'PY'
import json
a=json.load(open('report.itf.json'))['states'][-1]
b=json.load(open('report.now.itf.json'))['states'][-1]
pick=lambda s:[v for k,v in s.items() if 'out' in k][0]
if pick(a)!=pick(b):
    raise SystemExit('report.itf.json no longer matches loop.qnt; regenerate and review it')
h=json.load(open('hold.now.itf.json'))['states'][-1]
hb=[v for k,v in h.items() if 'out' in k][0]
ha=json.load(open('report.hold.itf.json'))['states'][-1]
hab=[v for k,v in ha.items() if 'out' in k][0]
if hb!=hab:
    raise SystemExit('report.hold.itf.json no longer matches hold.qnt; regenerate and review it')
print('LOOP_CHECK_PASSED (report values match the models)')
PY
rm -f report.now.itf.json hold.now.itf.json

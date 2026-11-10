#!/bin/sh
# Deterministic gate for the closed-loop model.
set -eu
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
"$QUINT" typecheck economics.qnt
"$QUINT" typecheck loop.qnt
"$QUINT" typecheck hold.qnt
"$QUINT" typecheck demandfacts.qnt
"$QUINT" typecheck compete.qnt
"$QUINT" typecheck licence.qnt
"$QUINT" typecheck scale.qnt
"$QUINT" typecheck bertrand.qnt
"$QUINT" typecheck rankpick.qnt
"$QUINT" typecheck defect.qnt
"$QUINT" typecheck expose.qnt
"$QUINT" typecheck pump.qnt
"$QUINT" typecheck window.qnt
"$QUINT" test loop.qnt --main=tests --seed=0x1
"$QUINT" test hold.qnt --main=holdtests --seed=0x1
"$QUINT" test demandfacts.qnt --main=demandtests --seed=0x1
"$QUINT" test compete.qnt --main=competetests --seed=0x1
"$QUINT" test licence.qnt --main=licencetests --seed=0x1
"$QUINT" test scale.qnt --main=scaletests --seed=0x1
"$QUINT" test bertrand.qnt --main=bertrandtests --seed=0x1
"$QUINT" test rankpick.qnt --main=rankpicktests --seed=0x1
"$QUINT" test defect.qnt --main=defecttests --seed=0x1
"$QUINT" test expose.qnt --main=exposetests --seed=0x1
"$QUINT" test pump.qnt --main=pumptests --seed=0x1
"$QUINT" test window.qnt --main=windowtests --seed=0x1
"$QUINT" run hold.qnt --main=holdnumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=hold.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run demandfacts.qnt --main=demandnumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=demand.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run compete.qnt --main=competenumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=compete.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run licence.qnt --main=licencenumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=licence.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run scale.qnt --main=scalenumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=scale.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run bertrand.qnt --main=bertrandnumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=bertrand.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run rankpick.qnt --main=rankpicknumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=rankpick.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run defect.qnt --main=defectnumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=defect.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run expose.qnt --main=exposenumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=expose.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run pump.qnt --main=pumpnumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=pump.now.itf.json --verbosity=1 >/dev/null
"$QUINT" run window.qnt --main=windownumbers --step=stay --invariant=holds --max-steps=0 --n-threads=1 \
  --mbt --out-itf=window.now.itf.json --verbosity=1 >/dev/null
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
d=[v for k,v in json.load(open('demand.now.itf.json'))['states'][-1].items() if 'facts' in k]
de=[v for k,v in json.load(open('report.demand.itf.json'))['states'][-1].items() if 'facts' in k]
if d!=de:
    raise SystemExit('report.demand.itf.json no longer matches demandfacts.qnt; regenerate and review it')
df=[v for k,v in json.load(open('defect.now.itf.json'))['states'][-1].items() if 'out' in k]
dfe=[v for k,v in json.load(open('report.defect.itf.json'))['states'][-1].items() if 'out' in k]
if df!=dfe:
    raise SystemExit('report.defect.itf.json no longer matches defect.qnt; regenerate and review it')
rp=[v for k,v in json.load(open('rankpick.now.itf.json'))['states'][-1].items() if 'out' in k]
rpe=[v for k,v in json.load(open('report.rankpick.itf.json'))['states'][-1].items() if 'out' in k]
if rp!=rpe:
    raise SystemExit('report.rankpick.itf.json no longer matches rankpick.qnt; regenerate and review it')
bt=[v for k,v in json.load(open('bertrand.now.itf.json'))['states'][-1].items() if 'out' in k]
bte=[v for k,v in json.load(open('report.bertrand.itf.json'))['states'][-1].items() if 'out' in k]
if bt!=bte:
    raise SystemExit('report.bertrand.itf.json no longer matches bertrand.qnt; regenerate and review it')
sc=[v for k,v in json.load(open('scale.now.itf.json'))['states'][-1].items() if 'out' in k]
sce=[v for k,v in json.load(open('report.scale.itf.json'))['states'][-1].items() if 'out' in k]
if sc!=sce:
    raise SystemExit('report.scale.itf.json no longer matches scale.qnt; regenerate and review it')
l=[v for k,v in json.load(open('licence.now.itf.json'))['states'][-1].items() if 'out' in k]
le=[v for k,v in json.load(open('report.licence.itf.json'))['states'][-1].items() if 'out' in k]
if l!=le:
    raise SystemExit('report.licence.itf.json no longer matches licence.qnt; regenerate and review it')
c=[v for k,v in json.load(open('compete.now.itf.json'))['states'][-1].items() if 'out' in k]
ce=[v for k,v in json.load(open('report.compete.itf.json'))['states'][-1].items() if 'out' in k]
if c!=ce:
    raise SystemExit('report.compete.itf.json no longer matches compete.qnt; regenerate and review it')
wn=[v for k,v in json.load(open('window.now.itf.json'))['states'][-1].items() if 'out' in k]
wne=[v for k,v in json.load(open('report.window.itf.json'))['states'][-1].items() if 'out' in k]
if wn!=wne:
    raise SystemExit('report.window.itf.json no longer matches window.qnt; regenerate and review it')
p=[v for k,v in json.load(open('pump.now.itf.json'))['states'][-1].items() if 'out' in k]
pe=[v for k,v in json.load(open('report.pump.itf.json'))['states'][-1].items() if 'out' in k]
if p!=pe:
    raise SystemExit('report.pump.itf.json no longer matches pump.qnt; regenerate and review it')
x=[v for k,v in json.load(open('expose.now.itf.json'))['states'][-1].items() if 'out' in k]
xe=[v for k,v in json.load(open('report.expose.itf.json'))['states'][-1].items() if 'out' in k]
if x!=xe:
    raise SystemExit('report.expose.itf.json no longer matches expose.qnt; regenerate and review it')
print('LOOP_CHECK_PASSED (report values match the models)')
PY
rm -f window.now.itf.json pump.now.itf.json expose.now.itf.json defect.now.itf.json rankpick.now.itf.json bertrand.now.itf.json report.now.itf.json hold.now.itf.json demand.now.itf.json compete.now.itf.json licence.now.itf.json scale.now.itf.json

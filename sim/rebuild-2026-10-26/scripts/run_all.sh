#!/usr/bin/env bash
# Run site_learn.sh for every site in ../sites.json, one at a time, each in its own systemd unit so
# systemd accounts the CPU time and peak memory of the node + Kuri + core + Chrome together.
#   systemd-run --user --unit=unbm-orch --collect bash run_all.sh <rundir>
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RUN="${1:?rundir}"
mkdir -p "$RUN"
N=$(python3 -I -c 'import json,sys;print(len(json.load(open(sys.argv[1]))))' "$HERE/../sites.json")
echo "start $(date -u +%FT%TZ) sites=$N" >>"$RUN/progress.log"
for i in $(seq 0 $((N-1))); do
  eval "$(python3 -I -c '
import json,sys,shlex
s=json.load(open(sys.argv[1]))[int(sys.argv[2])]
for k in ("id","url","intent"): print(f"S_{k.upper()}={shlex.quote(s[k])}")
print("S_PARAMS="+shlex.quote(json.dumps(s["params"])))' "$HERE/../sites.json" "$i")"
  OUT="$RUN/$S_ID"
  [ -f "$OUT/systemd.txt" ] && continue   # resume: done already
  mkdir -p "$OUT"
  echo "$(date -u +%FT%TZ) begin $S_ID" >>"$RUN/progress.log"
  systemd-run --user --wait --collect --unit="unbm-$i-$(date +%s)" \
    -p MemoryMax=7G -p CPUAccounting=yes -p MemoryAccounting=yes -p IOAccounting=yes \
    bash "$HERE/site_learn.sh" "$S_ID" "$S_URL" "$S_INTENT" "$S_PARAMS" "$OUT" >"$OUT/systemd.tmp" 2>&1
  mv "$OUT/systemd.tmp" "$OUT/systemd.txt"
  echo "$(date -u +%FT%TZ) end $S_ID" >>"$RUN/progress.log"
  sleep 3
done
echo "done $(date -u +%FT%TZ)" >>"$RUN/progress.log"

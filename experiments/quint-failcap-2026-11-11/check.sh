#!/usr/bin/env bash
# Runs each rule against each invariant with fixed seeds and prints one line each, expected to hold or to fail as the
# README's table says. A line marked UNEXPECTED is a failure; the script exits non-zero if there is one.
#
#   bash experiments/quint-failcap-2026-11-11/check.sh      # SAMPLES=20000 STEPS=300 by default; SAMPLES=0 is quick
set -uo pipefail
cd "$(dirname "$0")"
QUINT=${QUINT:-quint}
SAMPLES=${SAMPLES:-20000}
[ "$SAMPLES" = 0 ] && SAMPLES=2000
STEPS=${STEPS:-300}
bad=0

verdict() { # main invariant -> ok | violation
  local sd
  for sd in 0x1 0x2 0x3 0x4 0x5; do
    # quint exits non-zero on a violation, so read its output rather than its status (pipefail is on)
    out=$($QUINT run --main="$1" --invariant="$2" --seed="$sd" --max-samples="$SAMPLES" --max-steps="$STEPS" \
          failcap.qnt 2>&1 | sed $'s/\x1b\\[[0-9;]*m//g')
    if grep -qE '^\[violation\]' <<<"$out"; then echo violation; return; fi
    grep -qE '^\[ok\]' <<<"$out" || { echo "error: $(tail -2 <<<"$out" | tr '\n' ' ')"; return; }
    [ "$3" = ok ] && { echo ok; return; }     # a holding invariant is sampled once, at the full size
  done
  echo ok
}

while read -r main inv want; do
  got=$(verdict "$main" "$inv" "$want")
  if [ "$got" = "$want" ]; then echo "$main $inv: $got (expected)"; else echo "$main $inv: $got UNEXPECTED (want $want)"; bad=1; fi
done <<'T'
linesRule backedByOthers violation
usdRule backedByOthers ok
usdRule backedByHonest ok
usdRuleColluder backedByOthers ok
usdRuleColluder backedByHonest violation
T
[ "$bad" = 0 ] && echo FAILCAP_QUINT_PASSED
exit "$bad"

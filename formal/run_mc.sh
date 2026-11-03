#!/bin/sh
# Check the proofs, then run the Monte Carlo over the Lean model.
set -e
cd "$(dirname "$0")"
LEAN=${LEAN:-$(command -v lean || echo "$HOME/.elan/bin/lean")}
OUT=$(mktemp -d)
"$LEAN" UnbEconomy.lean -o "$OUT/UnbEconomy.olean" > /dev/null
echo "proofs: UnbEconomy.lean checks ($(grep -c '^theorem' UnbEconomy.lean) theorems)"
"$LEAN" UnbSeats.lean -o "$OUT/UnbSeats.olean" > /dev/null
echo "proofs: UnbSeats.lean checks ($(grep -c '^theorem' UnbSeats.lean) theorems)"
"$LEAN" UnbDesign.lean > /dev/null
echo "proofs: UnbDesign.lean checks ($(grep -c '^theorem' UnbDesign.lean) theorems)"
LEAN_PATH="$OUT:$("$LEAN" --print-libdir)" "$LEAN" UnbLaunch.lean -o "$OUT/UnbLaunch.olean" > /dev/null
echo "proofs: UnbLaunch.lean checks ($(grep -c '^theorem' UnbLaunch.lean) theorems)"
LEAN_PATH="$OUT:$("$LEAN" --print-libdir)" "$LEAN" UnbShare.lean > /dev/null
echo "proofs: UnbShare.lean checks ($(grep -c '^theorem' UnbShare.lean) theorems; spec §57–§60)"
LEAN_PATH="$OUT:$("$LEAN" --print-libdir)" "$LEAN" UnbPool.lean -o "$OUT/UnbPool.olean" > /dev/null
echo "proofs: UnbPool.lean checks ($(grep -c '^theorem' UnbPool.lean) theorems; spec §71)"
LEAN_PATH="$OUT:$("$LEAN" --print-libdir)" "$LEAN" UnbVerify.lean > /dev/null
echo "proofs: UnbVerify.lean checks ($(grep -c '^theorem' UnbVerify.lean) theorems; spec §73)"
LEAN_PATH="$OUT:$("$LEAN" --print-libdir)" "$LEAN" UnbContest.lean > /dev/null
echo "proofs: UnbContest.lean checks ($(grep -c '^theorem' UnbContest.lean) theorems; proposed, spec §56, not in the adopted count)"
"$LEAN" UnbWitness.lean > /dev/null
echo "proofs: UnbWitness.lean checks ($(grep -c '^theorem' UnbWitness.lean) theorems; proposed, spec §86, not in the adopted count)"
LEAN_PATH="$OUT:$("$LEAN" --print-libdir)" "$LEAN" --run UnbMonteCarlo.lean
rm -rf "$OUT"

#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PATH=/Users/lewistham/.nvm/versions/node/v22.23.3/bin:$PATH
QUINT=${QUINT:-/Users/lewistham/unbrowse-work/quint-tools/node_modules/.bin/quint}
"$QUINT" typecheck strategic.qnt
"$QUINT" test strategic.qnt --main=fixtures --match='arithmeticTest|enumerationTest|eligibilityTest|noFutureTest|horizonTwoTest|massTest|honestAliasRetentionTest|warningExcludedTest' --seed=0x1
"$QUINT" test strategic.qnt --main=coverage --seed=0x1
mkdir -p results
if "$QUINT" test strategic.qnt --main=fixtures --match=negativeFalseUniversalTest --seed=0x1 >results/negative.log 2>&1; then
  echo 'ERROR: false universal guarantee was accepted'; exit 1
fi
rg 'QNT508' results/negative.log >/dev/null
printf 'Expected counterexample confirmed (QNT508).\n'

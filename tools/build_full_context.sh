#!/bin/sh
# Rebuild UNBROWSE-FULL-CONTEXT.md (README + whitepaper + spec + economy + PRD + check pack; no investor memo).
set -e
cd "$(dirname "$0")/../src"
for x in whitepaper mvp economy; do python3 ../tools/wpmath.py $x.html /tmp/${x}_m.html && python3 ../tools/wp2md.py /tmp/${x}_m.html /tmp/$x.md; done
cd .. && python3 tools/build_full_context.py

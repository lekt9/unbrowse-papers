#!/bin/sh
# The arXiv paper "Mining the Machine Web" (route coins; main.tex + references.bib), written by hand.
# It is its own paper, not generated from the whitepaper (src/whitepaper.html is the whitepaper).
#   ./build.sh        main.tex -> main.pdf -> arxiv-upload.tar.gz (checked to compile from the tarball alone)
#   ./build.sh v2     the arXiv:2604.00694 v2 replacement (internal-apis-v2/), a separate, older paper
# Needs pdflatex + bibtex (TeX Live). Builds exactly as arXiv does: no shell-escape.
set -e
cd "$(dirname "$0")"
# ./build.sh v2: the arXiv:2604.00694 v2 source (internal-apis-v2/). Writes only
# arxiv-upload-v2.tar.gz; never touches main.tex's arxiv-upload.tar.gz.
if [ "$1" = "v2" ]; then
  cd internal-apis-v2
  mkdir -p anc && cp ../../archive/sim/unit_econ/coverage_model.py anc/
  pdflatex -no-shell-escape unbrowse && pdflatex -no-shell-escape unbrowse
  rm -f ../arxiv-upload-v2.tar.gz
  tar czf ../arxiv-upload-v2.tar.gz 00README.json unbrowse.tex anc/coverage_model.py
  echo "built internal-apis-v2/unbrowse.pdf and arxiv-upload-v2.tar.gz"
  exit 0
fi
# Ancillary files (arXiv serves anc/ next to the paper): the Quint model of the route-coin rules that the paper's
# evaluation reports, its check script, and a short README, copied fresh. QUINT_DIR names the model's directory
# (core draft PR #540, spec/coins); it defaults to the local checkout.
QUINT_DIR=${QUINT_DIR:-$HOME/unbrowse-work/quint-coins-2026-11-09/unbrowse-settlement/spec/coins}
[ -f "$QUINT_DIR/coins.qnt" ] || { echo "build.sh: no coins.qnt in $QUINT_DIR (set QUINT_DIR)" >&2; exit 1; }
rm -rf anc && mkdir -p anc
cp "$QUINT_DIR/coins.qnt" "$QUINT_DIR/check.sh" anc/
chmod +x anc/check.sh
cat > anc/README.md <<'README'
# The route-coin model

`coins.qnt` is the Quint specification of the route-coin contracts and the client's rank that the paper's
evaluation reports. Module `coins_current` is the design; the other modules switch one open choice each.
It needs Quint 0.33.1 (`npm i -g @informalsystems/quint@0.33.1`).

    ./check.sh                                    # every result; hours at the defaults
    SAMPLES=2000 STEPS=20 ./check.sh              # the sizes of the run the paper reports
    quint test --main coins_current --match '^n_' coins.qnt     # the 21 scenarios of the current design
    echo selection_report | quint -r coins.qnt::coins_current   # print one scenario's numbers

`check.sh` prints one line per result and marks any unexpected one. Random simulation samples bounded traces:
it is not a proof and not exhaustive model checking.
README
TEX="pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error"
$TEX main >/dev/null
bibtex main >/dev/null
$TEX main >/dev/null
$TEX main >/dev/null
if grep -E 'undefined|Rerun to get' main.log; then echo "build.sh: unresolved references in main.log" >&2; exit 1; fi
rm -f arxiv-upload.tar.gz
COPYFILE_DISABLE=1 tar czf arxiv-upload.tar.gz main.tex main.bbl references.bib anc/coins.qnt anc/check.sh anc/README.md
# Prove the tarball compiles on its own, as arXiv will (pdflatex only; bibliography from main.bbl).
T=$(mktemp -d)
tar xzf arxiv-upload.tar.gz -C "$T"
(cd "$T" && $TEX main >/dev/null && $TEX main >/dev/null && $TEX main >/dev/null)
cmp -s main.tex "$T/main.tex"
P1=$(pdfinfo main.pdf 2>/dev/null | awk '/^Pages/{print $2}')
P2=$(pdfinfo "$T/main.pdf" 2>/dev/null | awk '/^Pages/{print $2}')
rm -rf "$T"
[ "$P1" = "$P2" ] || { echo "build.sh: tarball builds $P2 pages, repo builds $P1" >&2; exit 1; }
echo "built main.pdf ($P1 pages) and arxiv-upload.tar.gz (compiles on its own)"

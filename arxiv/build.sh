#!/bin/sh
# The arXiv paper "Mining the Machine Web" (main.tex + references.bib), written by hand.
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
# Ancillary files (arXiv serves anc/ next to the paper): the Lean proofs and the Monte Carlo, copied fresh.
rm -rf anc && mkdir -p anc
cp ../formal/UnbEconomy.lean ../formal/UnbSeats.lean ../formal/UnbDesign.lean ../formal/UnbLaunch.lean ../formal/UnbShare.lean ../formal/UnbPool.lean ../formal/UnbVerify.lean ../formal/UnbMonteCarlo.lean anc/
# The proposed UnbContest.lean (spec §56) doesn't ship, so the bundled run_mc.sh skips it.
grep -v 'UnbContest' ../formal/run_mc.sh > anc/run_mc.sh
TEX="pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error"
$TEX main >/dev/null
bibtex main >/dev/null
$TEX main >/dev/null
$TEX main >/dev/null
if grep -E 'undefined|Rerun to get' main.log; then echo "build.sh: unresolved references in main.log" >&2; exit 1; fi
rm -f arxiv-upload.tar.gz
COPYFILE_DISABLE=1 tar czf arxiv-upload.tar.gz main.tex main.bbl references.bib anc/UnbEconomy.lean anc/UnbSeats.lean anc/UnbDesign.lean anc/UnbLaunch.lean anc/UnbShare.lean anc/UnbPool.lean anc/UnbVerify.lean anc/UnbMonteCarlo.lean anc/run_mc.sh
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

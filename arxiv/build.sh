#!/bin/sh
# One paper. The arXiv source is GENERATED from the whitepaper (src/whitepaper.html):
#   ./build.sh        whitepaper -> main.tex + figs/ -> main.pdf -> arxiv-upload.tar.gz
#   ./build.sh v2     the arXiv:2604.00694 v2 replacement (internal-apis-v2/), a separate, older paper
# Needs python3, node (src/node_modules: cd ../src && npm ci) and a LaTeX engine (tectonic, or pdflatex).
# Never edit main.tex by hand: edit src/whitepaper.html and rerun.
set -e
cd "$(dirname "$0")"
if command -v tectonic >/dev/null 2>&1; then TEC=tectonic; else TEC="$HOME/.local/tectonic-dl/tectonic"; fi
# ./build.sh v2: the arXiv:2604.00694 v2 source (internal-apis-v2/). Writes only
# arxiv-upload-v2.tar.gz; never touches main.tex's arxiv-upload.tar.gz.
if [ "$1" = "v2" ]; then
  cd internal-apis-v2
  mkdir -p anc && cp ../../sim/unit_econ/coverage_model.py anc/
  if [ -x "$TEC" ] || command -v "$TEC" >/dev/null 2>&1; then "$TEC" unbrowse.tex; else pdflatex unbrowse && pdflatex unbrowse; fi
  rm -f ../arxiv-upload-v2.tar.gz
  tar czf ../arxiv-upload-v2.tar.gz 00README.json unbrowse.tex anc/coverage_model.py
  echo "built internal-apis-v2/unbrowse.pdf and arxiv-upload-v2.tar.gz"
  exit 0
fi
python3 html2tex.py ../src/whitepaper.html main.tex figs
node svg2pdf.mjs figs
rm -f figs/*.svg
# Keep the shipped copy of the Lean proofs in step with the repository's (the paper cites them).
if [ -f ../formal/UnbEconomy.lean ]; then mkdir -p formal && cp ../formal/UnbEconomy.lean ../formal/UnbMonteCarlo.lean ../formal/run_mc.sh formal/; fi
if [ -x "$TEC" ] || command -v "$TEC" >/dev/null 2>&1; then
  "$TEC" main.tex
else
  pdflatex main && pdflatex main
fi
rm -f arxiv-upload.tar.gz
tar czf arxiv-upload.tar.gz main.tex figs formal/UnbEconomy.lean formal/UnbMonteCarlo.lean formal/run_mc.sh
echo "built main.pdf and arxiv-upload.tar.gz from src/whitepaper.html"

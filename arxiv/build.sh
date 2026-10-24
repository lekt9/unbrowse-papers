#!/bin/sh
# Rebuild the paper and the arXiv upload. Needs a LaTeX engine
# (tectonic, or latexmk/pdflatex + bibtex). Run from anywhere.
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
# Keep the shipped copy of the Lean proofs in step with the repository's.
if [ -f ../formal/UnbEconomy.lean ]; then mkdir -p formal && cp ../formal/UnbEconomy.lean ../formal/UnbMonteCarlo.lean ../formal/run_mc.sh formal/; fi
if [ -x "$TEC" ] || command -v "$TEC" >/dev/null 2>&1; then
  "$TEC" --keep-intermediates main.tex
else
  pdflatex main && bibtex main && pdflatex main && pdflatex main
fi
rm -f arxiv-upload.tar.gz
tar czf arxiv-upload.tar.gz main.tex main.bbl references.bib formal/UnbEconomy.lean formal/UnbMonteCarlo.lean formal/run_mc.sh
echo "built main.pdf and arxiv-upload.tar.gz"

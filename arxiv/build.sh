#!/bin/sh
# Rebuild the paper and the arXiv upload. Needs python3 and a LaTeX engine
# (tectonic, or latexmk/pdflatex + bibtex). Run from anywhere.
set -e
cd "$(dirname "$0")"
python3 sim/panels.py
# Keep the shipped copy of the Lean proofs in step with the repository's.
if [ -f ../formal/UnbEconomy.lean ]; then mkdir -p formal && cp ../formal/UnbEconomy.lean formal/; fi
if command -v tectonic >/dev/null 2>&1; then TEC=tectonic; else TEC="$HOME/.local/tectonic-dl/tectonic"; fi
if [ -x "$TEC" ] || command -v "$TEC" >/dev/null 2>&1; then
  "$TEC" --keep-intermediates main.tex
else
  pdflatex main && bibtex main && pdflatex main && pdflatex main
fi
rm -f arxiv-upload.tar.gz
tar czf arxiv-upload.tar.gz main.tex main.bbl references.bib figures/system.pdf figures/storage.pdf sim/panels.py sim/results.tex sim/capture.dat formal/UnbEconomy.lean
echo "built main.pdf and arxiv-upload.tar.gz"

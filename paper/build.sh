#!/bin/sh
# Build the maintenance paper. Needs tectonic (or pdflatex + bibtex).
set -e
cd "$(dirname "$0")"
if command -v tectonic >/dev/null 2>&1; then TEC=tectonic; else TEC="$HOME/.local/tectonic-dl/tectonic"; fi
if [ -x "$TEC" ] || command -v "$TEC" >/dev/null 2>&1; then
  "$TEC" internal-apis-maintenance.tex
else
  pdflatex internal-apis-maintenance && bibtex internal-apis-maintenance && pdflatex internal-apis-maintenance && pdflatex internal-apis-maintenance
fi

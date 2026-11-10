# Joint design search (26 Oct 2026)

*Records the design as of 26 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Searches the UNB design variables together, against every corner of the environment ranges at once, and keeps only designs that pass everywhere. Explained in `notes/design-variables.md` §2 and §6; proofs of the optimal settings in `formal/UnbDesign.lean`.

Run from the repo root (standard library, deterministic, under a second):

    python3 -I sim/design-opt-2026-10-26/optimize.py

It prints `DESIGN_OPT_DONE` and rewrites `RESULTS.md` and `results.json`. Every input, with its class and source, is in `ENV` and `PAYER_CHECK` at the top of `optimize.py`.

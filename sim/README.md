# Simulations and measurements

Each folder is one dated experiment: the question it answers, its inputs, the script that ran and the tables it wrote.
Folders are snapshots. A later decision replaces an experiment rather than editing it, so an older folder stays as the
evidence for what was decided then. The folder's README says what it models and its status.

| folder | answers | status |
|---|---|---|
| `rebuild-2026-10-26/` | what it costs to rebuild a route, scripted and model-driven (spec §39) | measured; current (calc `mapvalue.*` cites it) |
| `design-opt-2026-10-26/` | joint search over the UNB design variables against every corner of the environment ranges | evidence for `notes/design-variables.md` and `formal/UnbDesign.lean` |
| `launch-2026-10-27/` | pure-UNB limits, founder majority handed to indexers, the 20% reserve (spec §48) | its reserve-paid bounties are superseded by `bounty-2026-11-02/` (spec §80) |
| `rating-2026-10-27/` | honest ratings and refund policing, mechanisms M0-M21 (Draft 57) | evidence; Draft 57 baseline |
| `contest-2026-10-28/` | contests on results (spec §56) | proposed; modelled on assumed inputs |
| `serving-2026-10-28/` | assigned key-share seats against a serving market (spec §51) | evidence for §51 |
| `stake-share-2026-10-28/` | stake and market share (spec §57 to §60; §71 route pool since 31 Oct) | §57 to §60 retired, kept as evidence; the §71 runs are current |
| `adoption-2026-10-29/` | a new contributor's first months: payment and friction points (spec §63) | evidence |
| `host-binding-2026-10-29/` | which hosts real pages call for data, and what binds them (spec §62) | measured once, 29 Oct 2026 |
| `capability-bounties-2026-11-02/` | launch sponsorship and agent commitments (PR #43) | superseded the same day by bounty stakes (spec §80) |
| `bounty-2026-11-02/` | bounty stakes of spec §80 as amended by §84 | current |

## Running one

From the repo root. A script that needs only the standard library runs as `python3 -I sim/<folder>/<script>.py`; one
that needs numpy or scipy carries a PEP 723 header (dependencies resolved as of a fixed date) and runs as
`uv run sim/<folder>/<script>.py`. Every run is seeded, so a rerun writes the same `tables*.md`; `git diff` after a
rerun is the check. Known differences between committed outputs and a rerun of the committed code (4 Nov 2026):
stake-share's `results*.json` predate the `builder_pool_share` column a rerun adds (as NaN), `tables-coverage.md`
and `results-coverage.json` differ in the last scenario's column, and design-opt's `results.json` differs in the last
digit of some floats on Linux. Rerun before citing those.

`python3 -I sim/test_sims.py` (prints `SIM_CHECK_PASSED`; CI runs it with numpy and scipy installed) pins small seeded
runs of the stake-share, contest and serving models, runs the bounty and design-search scripts end to end in a scratch
copy, and tests `simkit` and the launch pool. `uv run sim/launch-2026-10-27/crosscheck.py` checks the launch formulas
against the Lean export.

## Conventions for a new experiment

- One folder `sim/<topic>-<date>/` with a README (question, owner's words, status, how to run, what is assumed).
- Read protocol numbers from `protocol/params.toml` and calculator inputs from `calc/params.toml` through
  `sim/simkit.py`, never by copying a number into the script.
- Put the folder and `sim/` on `sys.path` once (`sys.path[:0] = [HERE, os.path.dirname(HERE)]`), then import
  `simkit` for seed averaging and writing the tables and results.
- Add a row to the table above in the same change.

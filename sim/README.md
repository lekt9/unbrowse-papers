# Simulations and measurements

Each folder is one dated experiment: the question it answers, its inputs, the script that ran and the tables it wrote.
Folders are snapshots. A later decision replaces an experiment rather than editing it, so an older folder stays as the
evidence for what was decided then. The folder's README says what it models and its status.

Every model here except `fail-cap-2026-11-11/` is of a design before route coins (10 November 2026): the bond, the route pool, bounty shares and
the 55/30/5/5/5 split. The current design is `protocol/spec/`, and its evidence is the Quint spec in unbrowse-core
(`unbrowse-settlement/spec/coins/`, core draft PR #540). Only the two measurements, `rebuild-2026-10-26/` and
`host-binding-2026-10-29/`, measure the world rather than a design.

| folder | answers | status |
|---|---|---|
| `rebuild-2026-10-26/` | what it costs to rebuild a route, scripted and model-driven (spec §39) | measured; still cited (the papers' browse cost, calc `mapvalue.*`) |
| `design-opt-2026-10-26/` | joint search over the UNB design variables against every corner of the environment ranges | evidence for `notes/design-variables.md` and `formal/UnbDesign.lean` |
| `launch-2026-10-27/` | pure-UNB limits, founder majority handed to indexers, the 20% reserve (spec §48) | its reserve-paid bounties are superseded by `bounty-2026-11-02/` (spec §80) |
| `rating-2026-10-27/` | honest ratings and refund policing, mechanisms M0-M21 (Draft 57) | evidence; Draft 57 baseline |
| `contest-2026-10-28/` | contests on results (spec §56) | proposed; modelled on assumed inputs |
| `serving-2026-10-28/` | assigned key-share seats against a serving market (spec §51) | evidence for §51 |
| `stake-share-2026-10-28/` | stake and market share (spec §57 to §60; §71 route pool since 31 Oct) | §57 to §60 and the §71 route pool retired, kept as evidence |
| `adoption-2026-10-29/` | a new contributor's first months: payment and friction points (spec §63) | evidence |
| `host-binding-2026-10-29/` | which hosts real pages call for data, and what binds them (spec §62) | measured once, 29 Oct 2026; the binding rule it measured is still `R2.27` |
| `capability-bounties-2026-11-02/` | launch sponsorship and agent commitments (PR #43) | superseded the same day by bounty stakes (spec §80) |
| `bounty-2026-11-02/` | bounty stakes of spec §80 as amended by §84 | superseded by bounties as limit orders (`coin.bounty-limit`, 10 Nov 2026) |
| `fail-cap-2026-11-11/` | whether the free-failure cap bounds marking working fetches failed (`open.fail-keep-body`); replaces calc S5/E4 | route-coin design; evidence for `refund.usd-others` (proposed) |

## Running one

From the repo root. A script that needs only the standard library runs as `python3 -I sim/<folder>/<script>.py`; one
that needs numpy or scipy carries a PEP 723 header (dependencies resolved as of a fixed date) and runs as
`uv run sim/<folder>/<script>.py`. Every run is seeded, so a rerun writes the same `tables*.md`; `git diff` after a
rerun is the check. Known differences between committed outputs and a rerun of the committed code (4 Nov 2026):
stake-share's `results*.json` predate the `builder_pool_share` column a rerun adds (as NaN), `tables-coverage.md`
and `results-coverage.json` differ in the last scenario's column, and design-opt's `results.json` differs in the last
digit of some floats on Linux. Rerun before citing those.

`python3 -I sim/test_sims.py` (prints `SIM_CHECK_PASSED`; CI runs it with numpy and scipy installed) runs
`sim/test_simkit.py` and every `sim/<folder>/test_*.py`: small seeded runs of each model with pinned numbers, each
runner's scenarios against the model's inputs and outputs, and the scripts whose outputs are deterministic run end to
end in a scratch copy (`simkit.run_copy`). Tests needing numpy or scipy skip without them.

## Conventions for a new experiment

- One folder `sim/<topic>-<date>/` with a README (question, owner's words, status, how to run, what is assumed).
- Read protocol numbers and calculator inputs through `sim/simkit.py`, never by copying a number into the script.
  `simkit` reads the protocol parameters from `calc/protocol-before-route-coins.toml`, as they stood before route
  coins; a model of the current design reads `protocol/params.toml`.
- Put the folder and `sim/` on `sys.path` once (`sys.path[:0] = [HERE, os.path.dirname(HERE)]`), then import
  `simkit` for seed averaging and writing the tables and results.
- Add a `test_<module>.py` next to the model (a small seeded run with pinned numbers; it imports the model plainly,
  `import sim`, and runs through `sim/test_sims.py`, which puts the folder on the path), and a row to the table above, in the same change.

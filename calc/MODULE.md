# calc: Unbrowse / UNB economy calculator

**Owns.** Every economic number the whitepaper uses (`params.toml`, each tagged with a source class `cls`: MEASURED,
DOCUMENTED, DECIDED, UNMEASURED or MODEL; UNMEASURED inputs carry `lo`/`hi` or `alts` and `settle`; table in `INPUTS.md`),
the models behind them, Lewis's design questions as registered scenarios, the re-run of past red-team and market
results under the current draft, and the missed-anything pass. Python 3.11 standard library only, seeded.

**Defaults** are the current protocol: `protocol/params.toml` and `protocol/spec/*.md` (rules R*.*), spec through §91
(4 Nov 2026), whitepaper Draft 63. Fee split 55/30/5/5/5 (R4.1: contributor / website / server / burn / platform), the
contributor share split again 70/30 between the serving entry and the route's pool (R6.25, `route_pool.entry_share`),
50% of every listing wallet's claim withheld and staked (R6.9, `bond.withheld_share`), payments in USDC (R0.6), the
pool's 4% fee to its LPs (R9.28) and the proposed 4% trade tax to Unbrowse (R9.28a), nothing released per paid dollar
(R9.1, R9.14: `flywheel.release_rule` = none). Every key that twins a protocol parameter is named by that parameter's
`calc` field, and `python3 -I tools/protocol.py check` fails on a difference. Change a number in `params.toml` only when
the protocol changes; everything else is a `--set` override.

**Historical questions.** Most of the calculator was built on Drafts 51 to 58, before the spec retired seats, key shares
and the ring (§51), the earned refund right (§70.1 item 2), the sponsor and trial credits (§76), per-route pledges and the
bond price (§85), delegation (§89) and earned release (R9.14). `retired.py` lists every question that models a retired
rule and the rule that retired it; those questions keep running as history, at the values they were built on: the
retired rules' parameters live in `historical.toml` (each with `retired`), and `retired.PIN` gives them back
`flywheel.release_rule` = paid. REPORT.md lists them apart, the UNDECIDED pass and the flips skip them, and their
verdicts are never counted with the current ones. `tests/test_retired.py` runs every current question without
`historical.toml`, so a current question that reads a retired parameter fails the check. The audit behind the split:
`DRIFT-2026-11-04.md`. Current questions: M1, G1, Q6, P1, P5, P6, P7, P9, H2, D1.

## Run

`-I` keeps the working directory off the import path, so run the package directory, not `-m`:

```
python3 -I calc list                                   # question ids
python3 -I calc ask P5                                  # one question, current defaults
python3 -I calc run --set pool.company_lp_share=1 --set fees.company_flat_fee=0.03 P5
python3 -I calc all                                     # every question + missed-anything + UNDECIDED pass -> REPORT.md, INPUTS.md (~4 min)
python3 -I calc all --no-sweep                          # skip the UNDECIDED pass (~80 s)
python3 -I calc all --fast                              # skips E0 (the 70 s Monte Carlo reproduction)
python3 -I calc undecided Q9 R1                         # UNDECIDED pass for some questions
python3 -I calc inputs                                  # INPUTS.md only (classes, ranges; no flip columns)
python3 -I calc params                                  # every parameter, value, source
python3 -I calc check                                   # tests; prints CALC_CHECK_PASSED
```

`python3 -m calc ...` (without `-I`) also works from the repo root. `calc/index.html` opens in any browser, no server;
parameters can go in the URL: `index.html#pool.depth_usd=10000&fees.split=60/30/5/5` (the pre-§47 split).

## Map

| file | owns |
|---|---|
| `params.toml`, `params.py` | current parameters, sources, source class and range; `--set` parsing; `load(historical=False)` leaves `historical.toml` out |
| `historical.toml`, `retired.py` | parameters of retired rules, pinned (`retired` = the rule that retired each); the historical questions, why each is historical, and `PIN` (current defaults a historical question keeps at its old value) |
| `inputs.py` | writes `INPUTS.md`: every input with class, source, range, and (after `all`) the verdicts it flips |
| `undecided.py` | UNDECIDED pass: sweeps every UNMEASURED (and spread MEASURED) input per question, bisects flips, joint worst corner; FIRM holds/breaks/depends or UNDECIDED, plus the input to settle first |
| `growth.py` | comparable networks' sourced growth (npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face, ProgrammableWeb), their median early doubling, the DAU fit from saved telemetry, churn that matches the comparables (`churn_for_doubling`), loop doubling over measured spreads; literature for the growth model |
| `data/` | `telemetry-2026-10-26.json`: prod admin aggregates (people only, no accounts or emails) the `[growth]` inputs cite |
| `headline.py` | exactly the formulas `index.html` mirrors in JS (`test_js_parity` fails on one without a JS twin) (map size over time `sites_at` / `network_path` / `map_routes` / `map_prize`, per-seat fee `seat_fee` / `fee_ratio`, `loop_doubling`, pool, seats, cold start, pledge path, issuance, bond cost, refund padding, pos_seats committee math, exit loss, CoC/PfC, minimum seat stake, map value, the monthly token flywheel `flywheel_path`) |
| `models/` | pure model functions by domain (`models/__init__.py` lists them): `pool.py` pool with other traders, accumulation, lending and dumps, reserve sales, `cp_cost_to_buy_value`; `identity.py` identity cost; `paths.py` unit of account, price and demand paths; `treasury.py` vesting, milestone wash; `fees.py` split and self-pay, company revenue, locks, Zipf holder cover, copier income; `capacity.py` Draft 58 capacity ramp, bond price rule and capacity under a bond scale (B1); `bounty.py` bounty release / re-release / respond window (D1, integer UNB as the contract rounds); `pos.py` pos_seats models: insider blocks, earned-only halving release, withholding under leak vs benching, buying fixed UNB for stake, and exit loss / CoC/PfC / least stake / map replacement at P (Q8-Q14, X1); `ring.py` ERC-8004 agentId placement (sequential), register-and-discard grinding (13H/12), shared holders on one ring, the binomial capture kept for comparison, the ring attack at month t (R2, G2); `flywheel.py` memoised `headline.flywheel_path` runs and the crash response (F1-F6, missed). `paths.py` also holds the Q4 pledge scenarios and `pool.py` the N3 dump-then-buy. Questions share computations through these modules; the only thing one question module takes from another is `questions/map.py`'s public checkpoint and parameter lists (`POINTS`, `MAP_PARAMS`, `GROWTH_PARAMS`, `first_month`, `fmt_month`) |
| `legacy.py` | red team S1-S8 recomputed with calc's models (byte-identical to `archive/sim/redteam_sim.out`) |
| `market_mc.py` | vendored verbatim from `archive/sim/market_mc.py` (E1-E9); do not edit |
| `market51.py` | E1-E9 comparison with `archive/sim/RESULTS.md`, and Draft 51 variants |
| `registry.py` | `Question` / `Result` (`Result.values` and `Result.cite` carry what missed.py reads, by key, not by label or by slicing prose), the `@question` decorator and its allowed groups, `DOMAIN_ERRORS` / `margin_at` for the sweeps; never imports the questions |
| `fmt.py` | `usd` / `pct` / `num` / `table`, the one number format every question and the report use; `short` for input values in INPUTS.md and status lines |
| `questions/` | `__init__.py` `MODULES` (report order) and `load_all()`; `map.py` M1 (map size over time; shared `POINTS`, `MAP_PARAMS`, `GROWTH_PARAMS`), `growth.py` G1 (two-sided growth vs comparables) and G2 (per-seat fee month table, attack cost / prize to the ceiling), `chat.py` Q1-Q7, `pos.py` Q8-Q14 (proof-of-stake seats), `analysis.py` X1-X4 (token-thesis run's questions), `flywheel.py` F1-F6 (dynamic flywheel vs seat security), `ring.py` R1 (ring placement and grinding), R2 (ring seats as the map grows, k = 5R/N), `redteam.py` S0-S8, `market.py` E0-E9, `past.py` P1-P12, `new.py` N1-N4, `bounty.py` D1 (bounties, spec §80 adopted 2 Nov 2026: release split, self-dealing, the silence burn, a failed route's re-release; replaces S4's retired Draft 50 bounty and match), `proposals.py` H1-H2 (27 Oct: holders paid 5% on passed lines, adopted in spec §47.2 and now the default; compare with `--set fees.split=60/30/5/5`) and B1 (capacity scaled by the bond's dollar value, `--set capacity.bond_scale=whole`; write-up `PROPOSALS-2026-10-27.md`) |
| `missed.py` | (a) changed results, (b) flip points, (c) sweep-found failure modes, (d) paper claims |
| `report.py`, `report_header.md` | text block per question, REPORT.md (its fixed prose is `report_header.md`) |
| `__main__.py` | CLI; writes REPORT.md and INPUTS.md for `all`; the only place a ParamError becomes an exit status |
| `tests/` | unittest; `test_retired.py` current questions run without `historical.toml`; `pinned.py` every fast question's metric and verdict at the defaults (`test_questions` asserts them); `fixtures/` the red team's archived output; `test_map.py` R(t), k and prize; `test_growth.py` exponential early phase at the comparables' rate, ceiling respected, loop doubling vs the simulated loop, least fee tight and attack cost / prize >= 1.5 to the ceiling; JS/Python parity on 9 parameter sets plus the full 60-month flywheel path on 3; reproduction of S1-S8 and E4/E6/E7 (E1-E9 with `CALC_SLOW=1`) |

## Map size over time and the map prize

The map is never the live site count. `sites(t)` starts at today's registry (`map.sites0` = 512 hosts passing checks,
1.256 tools each, prod admin overview 2026-10-26; GET unbrowse.ai/api/v1/sites' total of 641-643 counts tools, not sites)
and grows toward the indexable web (`map.ceiling_sites`: Netcraft active sites July 2026, about 216.7M; swept from Common
Crawl CC-MAIN-2026-21's 33.9M registered domains to Netcraft's 1,494,915,628 hostnames; Verisign DNIB Q2 2026 401.6M
registrations as a cross-check). Default `map.growth = network`: the two-sided model (`headline.flywheel_path` run for
`growth.horizon_months` on its noise-free path, cached in `network_path`). Published sites draw agents (inflow x
((1 - phi) + phi (S/S0)^eta)), agents refer agents and churn, agents' learns are shared to the registry, paid calls fund
contributors (from fees only: `flywheel.release_rule` = none, R9.14) who add routes down to the depth paid use pays for,
unmaintained routes break; coverage of demand is the Zipf
mass of the covered sites. Couplings in `[growth]` are measured from prod telemetry (`data/telemetry-2026-10-26.json`)
except `discovery_elasticity`; breakage, agent market and contributor response are swept. G1 compares the result with six
comparable networks (`growth.py`). `map.growth = logistic` keeps the old Richards curve (`map.midpoint_months`,
`map.shape`, read only then). R(t) = sites(t) x `map.routes_per_site` (measured 1.137-1.59). Historical questions only:
honest seat positions N(t) = `seats.honest_seats` x (sites(t) / sites0)^`seats.holder_growth`; k = 5R/N. Checkpoints: months 0, 6, 12, 24, 36, 48, 60
and the ceiling (`questions/map.py` `POINTS`); "first month below" searches to month 1,200.

Per-seat fee (historical, seats retired by spec §51; `seats.fee_rule` = least, a proposal from the design-variables run, not Draft 51): each seat pays
ceil(1.5 x rebuild / 3) micro-dollars less its gas per key version (`seat_fee`; formal/UnbDesign.lean `minFee_meets`,
`minFee_least` on branch analysis/design-variables-2026-10-26). An attacker reading a route pays t x (fee + gas), so
`fee_ratio` = t x (fee + gas) / rebuild (105.9 scripted, 1.5 model-driven) is added to R2's attack cost, to G2's, and to
the flywheel's CoC/PfC at every month. `none` = Draft 51.

Map value is the rebuild cost: R(t) x measured cost to relearn one route, in two regimes shown side by side
(`mapvalue.regime` picks the one a verdict uses; the UNDECIDED pass sweeps both): scripted merged engine $0.00017 a route
(Fargate price; $0.0010 at Browserbase's) and a model driving $0.126 (median, 26 cold tasks), both from
`sim/rebuild-2026-10-26/` (`dollars.json`, `README.md`, `agent_eval_run.jsonl`; spec §39). No flat
map value. Seat capture is hypergeometric over the 5 nearest ring positions (`capture_fraction`); the binomial is kept as
`capture_fraction_binomial` for comparison. E*/S* reproductions (`legacy.py`, `market_mc.py`) keep the red team's fixed
2,000 routes by design so they stay byte-identical; current-draft questions use R(t). `market_mc.py` internals are not swept.

## Seat rules (historical: spec §51)

`seats.mode` switches the seat rule the calculator reports as chosen: `record` (Draft 51, a payer record per seat), `bond`
(fixed `seats.fixed_bond_usd` seat bond) or `pos` (pos_seats: key holders sampled by staked UNB, `[pos]` parameters).
Q8-Q14 always compare all three. Epoch = 1 day. Reading keys through colluding holders is not slashable
(`pos.p_detect_read` = 0), so pos_seats' cost of corruption for copying is the exit loss, not the stake.

## Flywheel (F1-F6; historical: seats §51, earned release R9.14)

`flywheel_path(P)` steps 60 months on the two-sided growth model: earned-only release per verified paid dollar (halving
budget, rest burns) and the fee split pay contributors against `entry_cost_usd / payback_months`; they add routes to the
paid depth and maintain them; agents follow measured inflow, referral and churn, with discovery scaling with published
sites, up to `agent_market`; anchor price = `value_band` x annual paid use / circulating UNB, plus a
momentum premium and seeded shocks (Park-Miller, identical in JS); non-insider earned UNB staked is seat stake; CoC/PfC
is Q9's worst case. Questions use the noise-free path (`noise_vol` 0) and report 40 seeds for robustness. Contributor
counts and agent market are assumptions awaiting Lewis's numbers; agent demand is measured (`[growth]`); the reachable web
is `map.ceiling_sites` (sourced) and the map starts at `map.sites0`; F1 sweeps them and both rebuild regimes. Ratios
include the per-seat fee under `seats.fee_rule` = least; F1 also reports stake alone.

## Invariants

- A question states its question, assumptions (parameter keys with value and source), metric, threshold, result and a
  verdict that starts with `holds`, `breaks` or `depends`. REPORT.md adds a status: FIRM if no UNMEASURED input in its
  range flips the verdict, else UNDECIDED with the input to settle first.
- No guessed numbers: a new input gets `cls`; UNMEASURED needs a range and `settle`, MEASURED needs a dated source.
- `headline.py` and the `<script id="model">` block in `index.html` change together; `test_js_parity` fails otherwise.
- Reproductions match the old scripts exactly; if an old result is changed on purpose, say why in the question's answer.
- Lean in `formal/` is cited (theorem names in tests and answers), never modified here.

## Add a question

Add a function under `questions/` with `@question(id, group, title, ask, params, metric, threshold, margin=..., knobs=[...])`
returning `Result(answer, verdict, metric, ...)`. A `margin(P) > 0` means the threshold is met; give `knobs` with a plausible
range and the missed-anything pass will find where the verdict flips. Prove it: `python3 -I calc ask <id>` then
`python3 -I calc check`.

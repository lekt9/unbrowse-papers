# calc: Unbrowse / UNB economy calculator

**Owns.** Every economic number the whitepaper uses (`params.toml`, each tagged with its source section or `assumption`),
the models behind them, Lewis's design questions as registered scenarios, the re-run of past red-team and market
results under the current draft, and the missed-anything pass. Python 3.11 standard library only, seeded.

**Defaults** are Whitepaper Draft 51 (95e0bf7). Change a number in `params.toml` only when the paper's Annex B changes;
everything else is a `--set` override.

## Run

`-I` keeps the working directory off the import path, so run the package directory, not `-m`:

```
python3 -I calc list                                   # question ids
python3 -I calc ask Q5                                  # one question, Draft 51 defaults
python3 -I calc run --set seats.seat_bond_usd=50 --set pool.depth_usd=10000 Q5
python3 -I calc all                                     # every question + missed-anything pass -> calc/REPORT.md (~80 s)
python3 -I calc all --fast                              # skips E0 (the 70 s Monte Carlo reproduction)
python3 -I calc params                                  # every parameter, value, source
python3 -I calc check                                   # tests; prints CALC_CHECK_PASSED
```

`python3 -m calc ...` (without `-I`) also works from the repo root. `calc/index.html` opens in any browser, no server;
parameters can go in the URL: `index.html#pool.depth_usd=10000&fees.split=60/30/5/5`.

## Map

| file | owns |
|---|---|
| `params.toml`, `params.py` | parameters and sources; `--set` parsing |
| `headline.py` | core formulas mirrored in JS by `index.html` (pool, seats, cold start, pledge path, issuance, bond cost, refund padding, pos_seats committee math, exit loss, CoC/PfC, minimum seat stake, map value, the monthly token flywheel `flywheel_path`) |
| `pos.py` | pos_seats models: insider blocks, earned-only halving release, withholding under leak vs benching, buying fixed UNB for stake |
| `models.py` | pool with other traders, accumulation, lending and dumps, identity cost, unit of account, vesting, split and self-pay, locks |
| `legacy.py` | red team S1-S8 recomputed with calc's models (byte-identical to `archive/sim/redteam_sim.out`) |
| `market_mc.py` | vendored verbatim from `archive/sim/market_mc.py` (E1-E9); do not edit |
| `market51.py` | E1-E9 comparison with `archive/sim/RESULTS.md`, and Draft 51 variants |
| `registry.py` | `Question` / `Result`, formatting |
| `questions/` | `chat.py` Q1-Q7, `pos.py` Q8-Q14 (proof-of-stake seats), `analysis.py` X1-X4 (token-thesis run's questions), `flywheel.py` F1-F6 (dynamic flywheel vs seat security), `redteam.py` S0-S8, `market.py` E0-E9, `past.py` P1-P12, `new.py` N1-N4 |
| `missed.py` | (a) changed results, (b) flip points, (c) sweep-found failure modes, (d) paper claims |
| `report.py`, `__main__.py` | text block per question, REPORT.md, CLI |
| `tests/` | unittest; JS/Python parity on 9 parameter sets plus the full 60-month flywheel path on 3; reproduction of S1-S8 and E4/E6/E7 (E1-E9 with `CALC_SLOW=1`) |

## Seat rules

`seats.mode` switches the seat rule the calculator reports as chosen: `record` (Draft 51, a payer record per seat), `bond`
(fixed `seats.fixed_bond_usd` seat bond) or `pos` (pos_seats: key holders sampled by staked UNB, `[pos]` parameters).
Q8-Q14 always compare all three. Epoch = 1 day. Reading keys through colluding holders is not slashable
(`pos.p_detect_read` = 0), so pos_seats' cost of corruption for copying is the exit loss, not the stake.

## Flywheel (F1-F6)

`flywheel_path(P)` steps 60 months: earned-only release per verified paid dollar (halving budget, rest burns) pays
contributors against `entry_cost_usd / payback_months`; they add and maintain routes; Zipf demand coverage and quality
draw agents (logistic toward `agent_market`); anchor price = `value_band` x annual paid use / circulating UNB, plus a
momentum premium and seeded shocks (Park-Miller, identical in JS); non-insider earned UNB staked is seat stake; CoC/PfC
is Q9's worst case. Questions use the noise-free path (`noise_vol` 0) and report 40 seeds for robustness. Contributor
counts, agent market and reachable web are assumptions awaiting Lewis's numbers; F1 sweeps them.

## Invariants

- A question states its question, assumptions (parameter keys with value and source), metric, threshold, result and a
  verdict that starts with `holds`, `breaks` or `depends`.
- `headline.py` and the `<script id="model">` block in `index.html` change together; `test_js_parity` fails otherwise.
- Reproductions match the old scripts exactly; if an old result is changed on purpose, say why in the question's answer.
- Lean in `formal/` is cited (theorem names in tests and answers), never modified here.

## Add a question

Add a function under `questions/` with `@question(id, group, title, ask, params, metric, threshold, margin=..., knobs=[...])`
returning `Result(answer, verdict, metric, ...)`. A `margin(P) > 0` means the threshold is met; give `knobs` with a plausible
range and the missed-anything pass will find where the verdict flips. Prove it: `python3 -I calc ask <id>` then
`python3 -I calc check`.

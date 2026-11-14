# Stake and market share (28 Oct 2026, spec §57; §71 since 31 Oct)

*Records the design as of 31 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

**Since 31 Oct 2026, spec §71 replaces §57's bond target (R6.22, "stake backs share") with the route pool: stake assigned to a route earns 30% of its contributor share, while picks stay by results. The §57 to §60 sections below describe the retired rule and are kept as evidence; the §71 section at the end is the current one.**

Owner, 28 Oct 2026: "what if we just let them buy market share - incentives are aligned that way", and then, on making stake back the share a wallet earns: "proportion of ownership to all other stakers?" This compares three designs on one market.

- **today:** picks by results (R5.17), and every wallet posts one bond.
- **stake buys share:** a route's calls are split across its entries in proportion to their wallets' stake, and wallets stake everything they can.
- **stake backs share:** picks by results, as today. A wallet's bond target is `B · max(1, m·F_a / F̄)`.
  - `F_a` is the wallet's clean fees over the 14-epoch vesting window, and `F̄` is the mean over earning wallets.
  - A wallet's share of the required stake therefore equals its share of the fees, above one bond each.
  - The denominator is built from fees, so other wallets' idle stake can't raise anyone's target.
  - A wallet short of its target has half of each claim withheld into its bond (R6.9). It is never skipped for picks.

**Status:** modelled on assumed inputs. Nothing is measured.

```
~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run.py     # 7 scenarios x 6 seeds, about 10 s
```

## Model (daily; `sim.py`)

- **Routes.** 300 routes, with 20,000 calls a day spread by Zipf (s = 1.1). A fee is $0.01, and the contributor gets 55% of a passed one.
- **Wallets.** 80 at the start, plus 5 a month. Each lists 1–6 entries on random routes.
- **Route quality.** Each wallet's pass rate is drawn from U(0.80, 0.98).
- **Capital.** Lognormal with a median of 100k UNB.
- **Capitalists.** 10% of wallets have large capital (median 20M UNB, owned or borrowed) and weaker routes (U(0.75, 0.88)). Each also copies the default entry of the top 30 routes.
- **Picks by results.** The default takes 95% of a route's calls. 5% goes to entries with fewer than 30 uses. A challenger whose 95% Wilson bound beats the default's rate by 0.02 takes over, and ties go to the earliest listing.
- **Bond.** The bond is 50,000 UNB. UNB is $0.001 for the withholding swap.

## Results (`tables.md`)

| | today | stake buys share | stake backs share |
|---|---|---|---|
| Failed calls, last 90 days | 9.2% | 11.0% | 9.2% |
| Fees to capital-rich wallets with weaker routes | 4.6% | 71.2% | 4.6% |
| Original builders' fees on routes that were copied | 95.6% | 0.8% | 95.6% |
| Fees to the top 10% of wallets | 71.2% | 77.4% | 71.2% |
| Stake held by those wallets | 10.6% | 49.8% | 39.4% |
| UNB locked at day 365 | 6.6M | 372.8M | 10.5M |
| Claims withheld into bonds | 2.3% | 0% | 12.1% |
| Days the top 10% spent short of target | 8 | 0 | 67 |

1. **Buying share moves the market to capital.** Wallets with capital and weaker routes took 71% of fees, against 4.6% when picks follow results. Failed calls rose from 9.2% to 11.0%. Even with no capitalists, splitting by stake raised failures to 10.6%, because calls spread across worse entries.
2. **Buying share lets a funded copier take the builder's traffic.** On routes that were copied, original builders kept 95.6% of fees when ties go to the earliest listing, and 0.8% when stake splits the calls.
3. **Buying share locks far more UNB:** 373M against 7M. That's the real pull of the design: it is a demand for the token, paid for by payers' failed calls and the builders' traffic.
4. **Backing share changes nothing for payers or builders.** Picks are identical to today's. The top 10% of wallets hold 39% of the stake, against 11% today, and UNB locked rises 60%.
5. **The cost is withholding.** 12% of claims were withheld, and the top wallets spent 67 days short of target. At m = 0.5 this falls to 6% and 27 days. With UNB 10× dearer, it rises to 33% and 196 days.

## Limits

- Capital is exogenous, and nobody's capital has a cost. Borrowing costs, and what wallets give up by locking UNB, aren't modelled.
- No site changes or contests, and payers don't learn. The same seeds drive every design, so the differences come from the designs.
- The UNB price is fixed. In "backs", withholding swaps at that price; nothing else reads it.
- Wallets don't split or self-pay. `formal/UnbShare.lean` proves that splitting never lowers the total target. Self-paid fees aren't clean (R6.12), so they don't count toward `F_a`.

## A join wave (spec §58; `run_wave.py`, `tables-wave.md`)

```
~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_wave.py    # 12 scenarios x 6 seeds
```

- **Setup:** the bond follows R6.4. It opens at 250,000 UNB, α = 0.125, it falls at most 12.5% an epoch, and the mean is taken over 30 epochs with a minimum of 20 joins. 300 wallets join over days 180–184, listing from zero stake (R6.8), and the bond peaks at 156,000.
- **Reproducible:** the §57 tables above run with the bond fixed at the floor and reproduce unchanged.

| | price now, mean | lowest since joining, mean | lowest since joining, fee-weighted median | price now, per filled bond | **lowest since joining, per filled bond** | no wave, per filled bond | no wave, mean |
|---|---|---|---|---|---|---|---|
| Change in the reference, day 179 to 190 | −72% | −72% | −37% | +15% | +17% | −4% | −4% |
| Incumbents' claims withheld, 60 days from the wave | 36.7% | 36.0% | 5.5% | 8.1% | **3.1%** | 5.9% | 6.2% |
| Top earner's share of stake, day 365 | 10.5% | 12.1% | 3.0% | 5.1% | 7.0% | 8.8% | 8.9% |
| Claims withheld, whole year | 32.7% | 32.6% | 10.2% | 14.9% | 18.2% | 11.4% | 12.1% |
| UNB locked at day 365 | 26.8M | 23.2M | 15.0M | 18.3M | 17.8M | 16.9M | 17.6M |

1. **The mean lets wallets that haven't posted stake move everyone's target.** 300 newcomers with small fees and empty bonds pull it down 72%, and incumbents had 36% of their claims withheld.
2. **The fee-weighted median protects incumbents but breaks proportionality.** With no wave, the top earner held 2.9% of the stake on 27% of fees (last column of `tables-wave.md`). A wallet with more than half the fees would owe one bond.
3. **Per filled bond (adopted, spec §58.3) does both.** Newcomers count only as they fill their bonds, so incumbents had 3.1% withheld in the wave. With no wave it tracks the mean: the top earner holds 8.8% of the stake against 8.9%.
4. **The lowest price since joining matters too.** With the adopted reference, it cuts incumbents' withholding from 8.1% to 3.1%. The plain lower of join price and price now doesn't protect the first wallets, which joined at the 250,000 opening.
5. **Where it still bites:** newcomers that post real stake at once raise incumbents' targets as under the mean. That is the rule: someone added real stake.

Rules tried and rejected (columns in `tables-wave.md`): a mean over wallets older than one window, or one that falls at most 2% an epoch, left incumbents at 29.0% and 30.5%. A mean over wallets earning at least 25% of it held incumbents to 2.5%, but the top earner fell to 2.0% of the stake. If newcomers post real stake at once, incumbents had 35.0% withheld under per filled bond.

## Claim timing (spec §59; `run_claims.py`, `tables-claims.md`)

```
~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_claims.py    # 6 scenarios x 6 seeds, about 6 s
```

- **Setup:** R6.22 with the lowest price since joining and clean fees per filled bond, no wave. A random half of the wallets claims every 1, 15 or 30 epochs; the rest claim every epoch. The half is the same wallets in every column, so each row compares like with like. Payers never withdraw (R3.28), which is the batcher's best case.
- **Two readings of `φ_a`.** "When vested" counts a claim's fees only once they vest, 14 epochs later (the reading §59 replaces). "When claimed" counts them when the claim is made, before its own withholding (adopted). The default (`count="claimed"`, everyone claiming every epoch) reproduces every table above exactly.

| Fees count | every epoch | every 15 epochs | every 30 epochs |
|---|---|---|---|
| When vested: batching half's claims withheld | 8.1% | 8.3% | **2.2%** |
| When claimed (adopted): batching half's claims withheld | 8.3% | 8.3% | **11.8%** |
| When claimed: the other half's claims withheld | 11.4% | 11.0% | 9.5% |

1. **Counted when vested, batching gets around withholding.** Claiming every 30 epochs cut the batching wallets' withholding by about three quarters. Each big claim was read against a target that didn't yet include it, and by the time it did, no claim was left to withhold from.
2. **Counted when claimed, batching costs more.** A 30-epoch batch counts in full for 14 epochs, so the target at the claim is higher. `formal/UnbShare.lean` proves that one claim of a batch never withholds less than the same fees claimed separately.
3. **15-epoch batching gains nothing under either reading,** because the previous batch is still in the 14-epoch window when the next one arrives.
4. **Side effect:** while a batcher's window is empty, its bond leaves `φ̄`'s denominator, which lowers the other wallets' targets a little (11.4% to 9.5%). That saves the others less than it costs the batcher.

## Exploration on every route (spec §61; `run_explore.py`, `tables-explore.md`)

```
~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_explore.py    # 7 scenarios x 6 seeds
```

- **Modes:**
  - "gaps": exploration only where the default passed nothing the epoch before (the rule §61 replaces);
  - "all": `explore` of every route's picks goes to unverified entries with fewer than `verified_uses` uses (adopted in §61, and what every table above assumed);
  - "none".
- **Better entrant:** an entry listed after day 0 whose pass rate beats its route's default by more than δ when it lists.

| | gaps only | challenge 5% (adopted) | 5%, up to 300 uses |
|---|---|---|---|
| Better entrants that took the default within 60 days | 0% | 33% | 43% |
| Routes whose default is the best entry, day 365 | 67% | 77% | 87% |
| Failed calls, last 90 days | 11.0% | 9.2% | 9.4% |
| Original builders' fees on copied routes | 96.6% | 95.6% | 91.0% |

Gaps-only exploration is the same as none: on a route with a working default, a better entrant never got the evidence to switch.


## Stake that buys share (spec §71; `run_market.py`, `run_coverage.py`)

```
~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_market.py              # 22 scenarios x 6 seeds, about 2 min
~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_coverage.py            # 10 scenarios x 6 seeds, about 3.5 min
CALLS=200000 ~/.local/bin/python3.12 -I sim/stake-share-2026-10-28/run_coverage.py
```

Three designs where stake buys share. In each, a wallet stakes what maximises its contributor fees minus a yearly cost of holding the UNB (`capital_cost`, 10% unless named), re-chosen every 30 epochs. It holds at least the bond, up to its capital.
- **market:** each route's calls are split by wallets' stake. Picks read stake only.
- **cap:** picks by results. A wallet's daily fee cap is `K_0 + h·F·S_a/ΣS`, and over the cap its calls go to the next-best entry with room.
- **gated:** the default, chosen by results, keeps `incumbent_floor` of the calls. The rest is split by stake among entries within `delta` of the default's pass rate.
- **pool (adopted, §71):** picks by results, so no call follows stake. The serving entry gets `incumbent_floor` of each contributor share, and the rest goes to a per-route pool. The pool is paid by the bond each wallet assigns to the route, counting only wallets with an entry there that has `pool_gate` passed lines. Stake per route is a Tullock best response.

**Coverage** (`coverage=True`): 1,000 potential routes, and an uncovered route's calls go to the browser.
- **Builders:** each month, a builder builds the most valuable uncovered route when 180 days of its fees, after what a copy would take, beat `build_cost` (2 USDC).
- **Copiers:** capital-rich wallets copy a default when 180 days of the copy's fees beat `copy_cost` (0.2 USDC).

Every table above reproduces unchanged.

| 20,000 calls a day (`tables-coverage.md`) | R6.22 | market | cap | gated, 70% | **pool, 70%** | pool, 90% |
|---|---|---|---|---|---|---|
| Routes covered (of 1,000) | 895 | 316 | 895 | 654 | **895** | 895 |
| Failed calls | 9.6% | 10.9% | 10.1% | 9.4% | **9.8%** | 9.5% |
| Builders' fees on copied routes | none copied | 0% | none copied | 66% | **60%** | 75% |
| UNB locked | 10.0M | 270.9M | 6.3M | 39.7M | **82.1M** | 29.4M |

| 200,000 calls a day (`tables-coverage-200k.md`) | R6.22 | market | cap | gated, 70% | **pool, 70%** | pool, 90% |
|---|---|---|---|---|---|---|
| Routes covered (of 1,000) | 1,000 | 338 | 1,000 | 1,000 | **1,000** | 1,000 |
| Builders' fees on copied routes | none copied | 0% | none copied | 63% | **63%** | 77% |
| UNB locked | 9.7M | 377.3M | 6.6M | 327.6M | **331.0M** | 274.0M |

1. **R6.22's demand for UNB is flat with usage.**
2. **market:** copies win, so builders stop building.
3. **cap:** the cap is never scarce, so nobody bids for stake.
4. **gated:** UNB demand grows with usage, but at 20,000 calls a day it leaves low-traffic routes unbuilt, and it is a client rule that payers gain nothing by following.
5. **pool, 70%:** R6.22's coverage and route quality, with locked UNB 8× R6.22 at 20,000 calls a day and 34× at 200,000. Settlement can enforce it.

The tables also have gated at 0%, 50% and 90%, and pool at 50%.

Limits: demand doesn't grow with coverage, the build and copy costs are assumed, only capital-rich wallets copy, and 1-point differences in failed calls are seed noise (one extra random draw moved the gated figure by 1.1 points).

## Who may stake: open, vouching and early shares (31 Oct; `run_coverage.py`)

Owner, 31 Oct 2026: "why not just let them have more than needed and they cna compete based on proportion", then "this works because the hash computes must match details and people can vouch or that hash right - so if you used someones route before you can sort of invest in them", then "what if each route gets you more ownership of it the earlier you enter sort of like a token".

- **open pool** (`pool_open`): any wallet may stake on any covered route, with no entry and no gate.
- **vouch pool** (`vouch_lines`): a wallet may stake on a route only once it has paid for it `vouch_lines` times. It does so where a quarter of the pool over 180 days repays those fetches.
- **early shares** (`early_k`): stake added when a route holds `S` mints `K·ln((K+S+x)/(K+S))` shares, the pool pays by shares, and builders stake first on their own routes.
- **builders learn** (`adaptive_builders`): builders expect the pool share builders actually took last month, rather than a quarter.

| | gated pool, 70% | open pool | vouch, 20 lines | vouch, 100 lines | early shares, K 50k |
|---|---|---|---|---|---|
| Routes covered (of 1,000), 20k calls/day | 895 | 710 | 895 | 895 | 649 |
| UNB locked, 20k / 200k calls/day | 82.1M / 331.0M | 97.4M / 383.7M | 96.3M / 383.7M | 82.0M / 383.7M | 85.4M / 383.7M |
| Fees to capital-rich wallets, 20k / 200k | 38.5% / 35.4% | 20.5% / 27.6% | 19.0% / 27.6% | 15.1% / 27.6% | 20.1% / 28.2% |
| Builders' share of pools where outsiders stake, 20k | 8% | 1% | 1% | 1% | 1% |
| Failed calls, 20k | 9.8% | 9.9% | 9.6% | 9.6% | 10.2% |

1. **Vouching keeps the gated pool's coverage and locks more.** Capital-rich wallets no longer copy routes to qualify, so their share of fees halves at 20,000 calls a day. Outsiders skip low-traffic routes, where the fetches wouldn't repay, so builders still build them.
2. **A fully open pool loses coverage at low volume.** Builders expect outsiders to take part of every new route's pool.
3. **Early shares, as a log curve on the amount staked, don't help builders.** Capital-rich wallets stake so much more that a builder's cheap early shares are about 1% of the pool. Only weighting by time, or a ceiling on early shares per wallet, would favour early backers. Neither is modelled yet.
4. At 200,000 calls a day every route repays a staker, so the open variants converge.

**Limits:** what vouchers pay for their fetches is counted as their cost, but not as fees to the route's builder; the real builder gains it. Stake per route is a myopic best response.

### One fetch is the vouch; a builder head start keeps coverage (31 Oct)

Owner: "why pay 20 x? isnt that the fetch". A real user pays for a route's body once per version and then caches it (R3.12), so one paid fetch is the evidence of use. `head_start` gives a route's builder the only stake on it for that many epochs after its first listing; after that, any wallet that has paid for it once may stake.

| | vouch: 1 fetch | 1 fetch, 90-epoch head start | 1 fetch, 180-epoch head start | vouch: 20 fetches |
|---|---|---|---|---|
| Routes covered (of 1,000), 20k calls/day | 710 | 803 | 895 | 895 |
| UNB locked, 20k calls/day | 97.4M | 98.1M | 102.1M | 96.3M |
| Fees to capital-rich wallets, 20k calls/day | 20.5% | 21.3% | 21.4% | 19.0% |
| Failed calls, 20k calls/day | 9.9% | 10.2% | 9.6% | 9.6% |

At 200,000 calls a day all of them cover every route and lock 383.7M.

1. **One fetch costs a cent, so vouching alone is the open pool.** Coverage at low volume falls to 710.
2. **A head start as long as builders plan for (180 epochs here) restores coverage and locks the most.** The result depends on the assumed 180-day horizon: a builder sure of the whole pool over the time it plans for builds the low-traffic routes again.
3. After the head start, capital-rich wallets take about a fifth of fees through pools, as in the open pool.

# Contests on results (28 Oct 2026, spec §56, proposed)

*Records the design as of 28 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Owner, 28 Oct 2026: "i want a reason for people to stake more than the minimum", choosing contests on results. This models them on top of staging's ranking rules (R5.16–R5.21).

**Status:** modelled on assumed inputs. Nothing is measured.

```
~/.local/bin/python3.12 -I sim/contest-2026-10-28/run.py     # 9 scenarios x 8 seeds, about 2 min
```

## Model (daily; `sim.py`)

- **Routes.** 400 routes with 2–4 entries each from different wallets. An entry's pass rate is Beta(18, 2).
- **Site changes.** A route's site changes with chance 1/60 an epoch. Each entry breaks with chance 0.5 and passes 10% until its contributor fixes it. The mean fix time is 2 epochs for the most skilled and 12 for the least.
- **Wallets.** 120 wallets. Skill is 0, 0.5 or 1, and contest stake, beyond the bond, is 50k, 100k, 200k or 400k UNB, crossed.
- **What wallets know.** A wallet's own estimate of a pass rate has noise with sd 0.12 at skill 0 and 0.02 at skill 1. Each wallet mixes its estimate with the public pass rate (sd 0.05) by precision.
- **Default.** The default entry follows R5.17: an entry better by δ for 7 epochs running takes it. Contests never move it.
- **Contests.**
  - Each epoch, each other entry's wallet may challenge the default. It opens a contest if its expected gain per UNB at risk is positive.
  - The default's wallet answers on the same test. Each risks at most 25% of its free contest stake, and `m` is the smaller of the two.
  - Both entries are re-run on 50 calls, on the true rates of that epoch.
  - The challenger wins only if R5.17's test shows it better by δ = 0.02 at 95%. Ties go to the default.
  - The winner takes `0.95·m`, 5% is burned, and the 500 UNB re-run fee is split.

## Results (`tables.md`; base case)

| | |
|---|---|
| Contests a month, per route | 0.21 (offers 1.7) |
| Verdicts that pick the truly better entry | 92% |
| Challenger wins | 2% |
| UNB burned a year | 0.86M |

Net UNB a year (return on contest stake):

| skill \ stake | 50k | 400k |
|---|---|---|
| 0 | −43k (−86%) | −341k (−85%) |
| 0.5 | −13k (−27%) | −207k (−52%) |
| 1 | +176k (+351%) | +216k (+54%) |

What the model shows:

1. **Contests pay skill, not stake.** The most skilled wallets earn about the same at 400k staked as at 50k: +216k against +176k. Each contest is capped by the smaller side's stake, so winnings are limited by how much the people who are wrong put up.
2. **Holding contest stake earns nothing on average.** With equal skill, net returns fall from +27% at 50k to −23% at 400k, and the burn and fees are lost on every contest.
3. **The money comes from the overconfident.** Low-skill wallets lose 85% a year. Most contests are a challenger that overrates its own entry against a default that is better.
4. **Verdicts are mostly right.** 8% of verdicts give the default a contest the challenger should have won (4.6% at 100 calls). This error costs challengers, not defaults, because ties go to the default.
5. **Breakage rarely decides a contest.** A default lost because a site change broke it in 0.1% of contests. Skilled defaults see their own breakage and don't answer.

## Re-runner capture (analytic)

Chance an attacker holding share `a` of the eligible re-runners draws a majority of `k`:

| k \ a | 5% | 10% | 20% | 30% |
|---|---|---|---|---|
| 3 | 0.73% | 2.8% | 10.4% | 21.6% |
| 5 | 0.12% | 0.86% | 5.8% | 16.3% |
| 7 | 0.02% | 0.27% | 3.3% | 12.6% |
| 9 | <0.01% | 0.09% | 2.0% | 9.9% |

Escalation under R5.15 doubles `k` for the side that lost, so a captured verdict has to survive a larger draw.

## Limits

- **Wallets never learn.** In the model, low-skill wallets keep contesting while they lose. Real ones would stop, and contests would dry up toward the no-trade case, where nobody bets against someone who knows as much as they do (Milgrom–Stokey 1982). The rates above are an upper bound.
- **Re-runners are honest and the site is neutral.** A site that treats the two recipes differently during the re-run, or that a contestant controls, isn't modelled.
- **Fees are a flat 500 UNB.** Gas, the cost of calling the site, and who pays the re-runners are open (R5.15).
- Contests settle within the epoch they open.

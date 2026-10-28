# Stake and market share (28 Oct 2026, spec §57, proposed)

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

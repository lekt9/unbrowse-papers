# Payments and UNB

Agents pay for routes in dollars (USDC, a dollar stablecoin), never in UNB. UNB is a fixed-supply token with three jobs: the bond a wallet locks to list routes, the currency bounties pay builders in, and what a share of every fee buys and burns. This page is deliberately plain about what UNB does and does not do.

*Design, not live. Every number here comes from `protocol/params.toml`; where this page and the protocol spec disagree, the spec wins. The one-page summary is [`papers/abstract.md`](../../papers/abstract.md).*

## Who pays, and in what

A call costs what its contributor charges, in USDC. The client suggests about **$0.01** a fetch; each contributor sets its own price. Each fee splits:

* **55%** to the **contributor** who learned the route;
* **30%** to the **website** whose data it is (held in escrow until the site proves its domain);
* **5%** to the **node that served** it (often the contributor itself);
* **5%** to the **platform**;
* **5%** buys UNB and **destroys** it.

Skill calls split 90% to the author, 5% burn, 5% platform. All shares are fixed in the contracts.

Nobody is paid for a failure. A caller with the refund right (a record of at least 20 paid uses on 3 sites over 2 epochs, with at most a quarter marked failed) pays only a small part of a failed use, and that part is bought as UNB and burned. A new caller without that record pays on fetch: every use pays in full, passed or failed, until it has one.

## The bond

A wallet that lists routes has **one refundable bond** in UNB, covering all its keys, nodes and entries. Callers bond nothing.

* **Its price.** The bond opens at **250,000 UNB** and is re-priced at each epoch's close (an epoch is 24 hours): it rises when more wallets join than the 30-epoch average (each proven fraud counts as 10 joins), falls at most 12.5% an epoch, and never goes below the **50,000 UNB** floor. A wallet's **base price** is the lowest close since it joined, so a later wave never raises an earlier wallet's bond.
* **Filling it.** Listing needs nothing up front. Bounty UNB fills the bond first; after that the contract withholds **50%** of each dollar claim, swaps it for UNB into the bond, and stops at the wallet's target. Withheld UNB stays the wallet's.
* **Its target grows with the wallet's share of fees.** A wallet that takes more of the fees can harm more callers, so it owes more: its target is its base price, or its base price times its share of clean fees against the average clean fees per filled bond, whichever is larger. No price enters it, and splitting into many wallets never lowers the total. Stake above the target unbonds 30 epochs after a request.
* **Stake backs share; it doesn't buy it.** Picks, pay and capacity follow results, so a large holding can't buy traffic; the bond is what a wallet must hold to keep the share its results earned. Capacity is $2.00 of paid fees a day plus 0.2 times the wallet's clean fees to date.
* **Backing and lending.** Anyone may supply the UNB for a top-up the wallet signs; it becomes the wallet's, and the contract pays the backer nothing. The rewards reserve may lend bonds only to named partners, under an agreement disclosed first (the indexer sponsorships in the allocation below).
* **What forfeits it.** Only **provable fraud**, such as two conflicting statements signed by one key, and it burns the filled bond plus every claim still vesting. Claims vest for 14 epochs and are never clawed back after that. A weak route forfeits nothing; it just loses picks.
* **It can't be sold.** An identity that changes owner counts as having left: its bond unbonds to the seller after 30 epochs, and the buyer starts with no record.

## Bounties

A caller who needs a route nobody has listed posts a bounty in USDC. On delivery it is swapped for UNB and split **90%** to the builder (filling its bond first), 5% burned, 5% platform. For the first **12 months** Unbrowse posts bounties from the rewards reserve: **50,000 UNB** per accepted route. A second reviewer group joins by month 12.

## Getting started costs nothing

The rewards reserve pays a newcomer's first writes and a few **trial credits** ($0.10 each). You need no capital to list your first route: the bond fills out of what you earn.

## Supply and allocation

**1,000,000,000 UNB**, minted once. Nothing is minted later; burns only remove UNB.

| Holder | Share | When it can move |
|---|---|---|
| Public launch pool | 67% (proposed) | The open market at launch, run by the launchpad; its LP lock isn't set yet |
| Rewards reserve, locked in the utility contract | 10% | Only as indexer sponsorships (partner bonds), bounty rewards and matches, builders' releases and onboarding, within budgets. Builders' UNB never goes into the pool or to Unbrowse |
| Treasury | 5% + 10% | Locked 3 months and 6 months, then unlocked |
| Team, any investors inside | 8% | Locked 3 months, then unlocked |
| Airdrop | none | |

Unbrowse's own UNB is the team and treasury lines, 23%: nothing moves at launch, 130M UNB from month 3 and 230M from month 6. The team intends to buy up to **7%** of supply on the open market at launch, from disclosed wallets; that is insider UNB, not an allocation and not outside demand. A **4% trade tax** (proposed) goes to Unbrowse to fund the company; whether it is the pool's 4% swap fee or on top of it is open. Unbrowse adds its own liquidity pool later.

| Unlocked, millions of UNB | Launch | Month 3 | Month 6 | Month 48 |
|---|---|---|---|---|
| Public launch pool | 670 | 670 | 670 | 670 |
| Team and treasury | 0 | 130 | 230 | 230 |
| **At most** | **670** | **800** | **900** | **900** |

The reserve moves only as it's earned. Its budgets (the first-phase bounty cap, the onboarding cap, the partner-loan cap) were set when it was 20% of supply; at those rates it would run out before month 48, so the new caps are open.

## The honest caveats

* **UNB carries no vote.** Holding it is how a wallet stakes, and each wallet's bond grows with the fees it earns.
* **It can rise and it can fall.** Paid use burns UNB and supply only falls, so UNB can appreciate as use grows. Nothing promises a price: there is no price floor, and a thin early pool moves on small swaps. A fall also cuts what a bond costs a cheater.
* **The burn is a buyback, and we call it one.** It grows only with paid use.
* **The team's launch buy is insider UNB.** Up to 7% of supply, bought from disclosed wallets, is never counted as outside demand.
* **USDC's issuer can freeze it.** Fees are in dollars, so that risk is real.
* **A legal opinion is a gate before the token launches.** The token launches on gates, not a date.

Nothing here is an offer of any token or a promise of any price or return.

Related: [The settlement contracts](../architecture/the-settlement-contracts.md) · [Search and ranking](search-and-ranking.md).

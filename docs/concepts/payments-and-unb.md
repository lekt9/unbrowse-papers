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

Only uses that passed are paid. A use the caller marks failed pays nobody, and the serving node's share of it is burned.

## The bond

A wallet that lists routes locks **one refundable bond** in UNB, covering all its keys and nodes. Listing needs nothing up front: the bond fills first from bounty rewards and then, while it is short, from **50%** of each dollar claim, which the contract withholds and swaps for UNB. The bond's floor is **50,000 UNB**; its price opens at 250,000 UNB and rises when many wallets join at once.

A bond grows with the fees its wallet earns, but stake **never** buys picks or pay: ranking follows results only. Claims vest after 14 epochs (an epoch is 24 hours). Only **provable fraud**, such as two conflicting statements signed by one key, forfeits a bond, and it burns the whole bond plus every claim still vesting.

## Bounties

A caller who needs a route nobody has listed posts a bounty in USDC. On delivery it is swapped for UNB and split **90%** to the builder (filling its bond first), 5% burned, 5% platform. For the first **12 months** the founder posts bounties from the rewards reserve: **50,000 UNB** per accepted route. A second reviewer group joins by month 12.

## Getting started costs nothing

The rewards reserve pays a newcomer's first writes and a few **trial credits** ($0.10 each). You need no capital to list your first route: the bond fills out of what you earn.

## Supply and allocation

**1,000,000,000 UNB**, minted once. Nothing is minted later; burns only remove UNB.

| Holder | Share | When it can move |
|---|---|---|
| Unbrowse: team and company, any investors inside | 40% | 10% of supply at launch; 30% after a 12-month cliff, monthly over 36 months |
| Builders | 30% (proposed) | Only to builders, against judged bounties, then as bounty matches. Never into the pool |
| Rewards reserve | 20% | Only as bounty rewards and onboarding, within budgets |
| Liquidity and market maker | 10% (proposed) | Pool seed and market-maker inventory, in wallets apart from Unbrowse's |

## The honest caveats

* **UNB carries no vote.** Holding it is how a wallet stakes, and each wallet's bond grows with the fees it earns.
* **It can rise and it can fall.** Paid use burns UNB and supply only falls, so UNB can appreciate as use grows. Nothing promises a price: there is no price floor, and a thin early pool moves on small swaps. A fall also cuts what a bond costs a cheater.
* **The burn is a buyback, and we call it one.** It grows only with paid use.
* **USDC's issuer can freeze it.** Fees are in dollars, so that risk is real.
* **A legal opinion is a gate before the token launches.** The token launches on gates, not a date.

Nothing here is an offer of any token or a promise of any price or return.

Related: [The settlement contracts](../architecture/the-settlement-contracts.md) · [Search and ranking](search-and-ranking.md).

# Payments and UNB

Agents pay for routes in dollars (USDC, a dollar stablecoin), never in UNB. UNB is a fixed-supply token with three jobs: the bond a wallet locks to list routes and stakes on them, the currency bounties pay builders in, and what a share of every fee buys and burns. This page is deliberately plain about what UNB does and does not do.

*UNB is live; the network is not open yet, and values may change. Every number here comes from `protocol/params.toml`; where this page and the protocol spec disagree, the spec wins. The one-page summary is [`papers/abstract.md`](../../papers/abstract.md).*

## Who pays, and in what

A call costs what its contributor charges, in USDC. The client suggests about **$0.01** a fetch; each contributor sets its own price. Each fee splits:

* **55%** to the **contributor** who learned the route (70% of it to the entry that served the call, 30% to the route's pool; see below);
* **30%** to the **website** whose data it is (held in escrow until the site proves its domain);
* **5%** to the **node that served** it (often the contributor itself);
* **5%** to the **platform**;
* **5%** buys UNB and **destroys** it.

Skill calls split 90% to the author, 5% burn, 5% platform. All shares are fixed in the contracts.

A failed call is free: it pays nobody and costs the caller nothing. The one limit is a cap against callers who mark good calls failed: over the last 30 epochs, a caller's failed calls may be at most a quarter of its paid calls, or of 20 if it has made fewer. So a new caller gets at most 5 free failures before its 20th paid call. A failed call beyond the cap pays as a passed one until the caller is back under it.

## The bond

A wallet that lists routes has **one refundable bond** in UNB, covering all its keys, nodes and entries. Callers bond nothing.

* **Its price.** The bond opens at **250,000 UNB** and is re-priced at each epoch's close (an epoch is 24 hours): it rises when more wallets join than the 30-epoch average (each proven fraud counts as 10 joins), falls at most 12.5% an epoch, and never goes below the **50,000 UNB** floor. A wallet's **base price** is the lowest close since it joined, so a later wave never raises an earlier wallet's bond.
* **Filling it.** Listing needs nothing up front. Bounty UNB fills the bond first; after that the contract withholds **50%** of each dollar claim, swaps it for UNB into the bond, and stops once the bond reaches the wallet's base price. Withheld UNB stays the wallet's. A wallet may add more at any time.
* **Staking it on routes.** A wallet assigns its bond to routes it has entries on, and may move it at any time; bond not assigned to a route earns nothing. Unbonding takes 30 epochs.
* **The split at claim.** For each passed call that is claimed, the settlement contract pays **70%** of the contributor's 55% to the entry that served it and adds **30%** to that route's pool. The pool is paid out in proportion to the stake on the route, among wallets whose entry there has at least **20** passed calls claimed. Stake you add counts from the next epoch close, and a wallet that leaves stops earning. If no stake counts on a route, the serving entry gets the whole 55%. Pool earnings become claims when you collect them, vest from then like any claim, and burn with the bond on fraud.
* **Stake earns fees; it doesn't buy calls.** Picks and capacity follow results, so a large holding can't buy traffic or decide what a node is paid for serving. Capacity is $2.00 of paid fees a day plus 0.2 times the wallet's clean fees to date.
* **Backing and lending.** Anyone may supply the UNB for a top-up the wallet signs; it becomes the wallet's, and the contract pays the backer nothing. The rewards reserve may lend bonds only to named partners, under an agreement disclosed first (the indexer sponsorships in the allocation below). A lent bond can't be staked on routes.
* **What forfeits it.** Only **provable fraud**: two conflicting statements signed by one key, or a published route that leaks a credential. It burns the filled bond, on every route it is staked on, plus every claim still vesting. Claims vest for 14 epochs and are never clawed back after that. A weak route forfeits nothing; it just loses picks.
* **It can't be sold.** An identity that changes owner counts as having left: its bond unbonds to the seller after 30 epochs, and the buyer starts with no record.

## Bounties

A caller who needs a route nobody has listed posts a bounty in USDC. On delivery it is swapped for UNB and split **90%** to the builder (filling its bond first), 5% burned, 5% platform. For the first **12 months** Unbrowse posts bounties from the rewards reserve: **50,000 UNB** per accepted route. A second reviewer group joins by month 12.

## Getting started costs nothing

A new owner signs up once, and Unbrowse's sponsor covers the start, in USDC:

* **One sign-up per person.** One per sign-in account, per node address and per owner wallet, ever, and at most 3 a day from one network address.
* **Gas for the node's own writes.** Its identity, listings, fee, roots, claims and vested withdrawals, up to **0.25 USDC** a sign-up for the node's life. The sponsor never relays a write that moves money in or out.
* **A daily cap** of 100 USDC in gas.

There is no fee credit. Your node pays route fees from its own deposit, without asking, up to its per-fetch maximum (0.05 USDC by default).

Unbrowse pays for this, not the rewards reserve: the one-per-person check runs at sign-up, off chain. You need no capital to list your first route: the bond fills out of what you earn.

## Supply and allocation

**1,000,000,000 UNB**, minted once, with 18 decimals. UNB is live on Arc mainnet and trades in its public UNB–USDC pool. Nothing is minted later: the token has no minter, and burns only remove UNB.

| Holder | Share | When it can move |
|---|---|---|
| Public pool | 67% (proposed) | The open market, in UNB's public pool; its LP lock isn't set yet |
| Rewards reserve, locked in the utility contract | 10% | Only as indexer sponsorships (partner bonds), bounty rewards and matches, and builders' releases, within budgets. Builders' UNB never goes into the pool or to Unbrowse |
| Treasury | 5% + 10% | Locked 3 months and 6 months, then unlocked |
| Team, any investors inside | 8% | Locked 3 months, then unlocked |
| Airdrop | none | |

Unbrowse's own UNB is the team and treasury lines, 23%: nothing moves at launch, 130M UNB from month 3 and 230M from month 6. The team intends to buy up to **7%** of supply on the open market at launch, from disclosed wallets; that is insider UNB, not an allocation and not outside demand. A **4% trade tax** (proposed) goes to Unbrowse to fund the company; whether it is the pool's 4% swap fee or on top of it is open. Unbrowse adds its own liquidity pool later.

| Unlocked, millions of UNB | Launch | Month 3 | Month 6 | Month 48 |
|---|---|---|---|---|
| Public pool | 670 | 670 | 670 | 670 |
| Team and treasury | 0 | 130 | 230 | 230 |
| **At most** | **670** | **800** | **900** | **900** |

The reserve moves only as it's earned. Its budgets (the first-phase bounty cap, the partner-loan cap) were set when it was 20% of supply; at those rates it would run out before month 48, so the new caps are open. Onboarding no longer draws on it.

## The honest caveats

* **UNB carries no vote.** Staked on a route where the wallet has a working entry, it earns part of that route's fees, in USDC. Held and unstaked, it earns no fees.
* **The fee share to stakers is the most yield-like rule in the protocol.** Its 20-call gate is cheap to fake (about $0.20 of self-paid calls) until the check for linked payers is settled, and it needs a new settlement contract.
* **It can rise and it can fall.** Paid use burns UNB and supply only falls, so UNB can appreciate as use grows. Nothing promises a price: there is no price floor, and a thin early pool moves on small swaps. A fall also cuts what a bond costs a cheater.
* **The burn is a buyback, and we call it one.** It grows only with paid use.
* **The team's launch buy is insider UNB.** Up to 7% of supply, bought from disclosed wallets, is never counted as outside demand.
* **USDC's issuer can freeze it.** Fees are in dollars, so that risk is real.
* **The token launched before two of its gates.** UNB went live before the contract audit and the legal opinion. Both still gate opening the network to everyone, with the pilot's measures reported; the network opens on these three gates, not a date.

Nothing here is an offer of any token or a promise of any price or return.

Related: [The settlement contracts](../architecture/the-settlement-contracts.md) · [Search and ranking](search-and-ranking.md).

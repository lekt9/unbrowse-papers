# Payments and UNB

UNB is the settlement layer underneath Unbrowse. Agents spend it, contributors earn it, and listing a route locks a refundable pledge. This page is deliberately plain about what UNB does and does not do.

## The split

Every route call divides its fee:

* **55%** to the **contributor** who learned the route — plus the skill author's **5%** when no skill was used, so up to **60%**;
* **30%** to the **website** whose data it is;
* **5%** to the **skill author**, when a skill surfaced the route (otherwise the contributor keeps it);
* **10%** to the **nodes** that held and served it.

(These are the Phase 1 numbers, from the economy spec: contributor shares vest — a quarter at once, the rest over 90 days — and can be clawed back if a dispute goes against them.)

There is **no protocol cut**. Unbrowse the company earns only as a participant — it runs nodes, provides liquidity (a market maker that only quotes depth, never generates volume), and holds a treasury released at paid-volume milestones.

## You don't have to touch a token

Builders fund with a **card or USDC**; the node buys the UNB it needs automatically, and prices show as dollar estimates. UNB is the plumbing. Because prices are set in UNB, a call's dollar cost can drift until contributors reprice — so the docs never promise stable dollar prices.

## Pledges, not deposits

Listing a route locks a **refundable pledge** that scales with what the route earns — about one month of its earnings, never less than **$1** (bought for you). Holding a route for others works the same way, with a **$0.10** floor.

You need **no capital** to start. A new node is lent a small **starter pledge ($10)**, enough for the $1 floors of its first entries; it can't be sold and is taken back after 14 idle days. While a route is under its requirement, half of each payment it earns goes into its own pledge — still yours, still refundable — until it's covered. You also get a few **trial credits** for calls; calls paid with credits pay no contributor or site, so farming them earns nothing.

## What a pledge is for

A pledge is mainly a **lock**: it takes UNB out of circulation in proportion to paid use. It is **not** extra security — only **provable fraud** forfeits a pledge (and only the pledge on the entry involved), and forfeited UNB is **burned**, out of supply for good. More stake does not rank you higher and does not make callers safer. We state this to head off the drift that "betting on the token secures the network" — it does not; reputation and pledges on real listings do.

## The honest caveats

* **Holding UNB alone earns nothing and secures nothing.** It is one token with two roles — nodes earn and spend it; holders hold it — and the roles must be explained apart.
* **Nothing guarantees a price.** Use creates demand (agents need UNB to pay; pledges grow with earnings), but there is no price floor, no buyback, and the price can fall. "Every time this happens you get more money" is a return promise and is never said.
* **Burns shrink supply, they don't drive a price.** If the price rises, calls cost more in dollars until contributors reprice.

Related: [The settlement contracts](../architecture/the-settlement-contracts.md) · [Search and ranking](search-and-ranking.md).

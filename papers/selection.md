# Keeping the Map True: Rank, Checks and Serving

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 10 November 2026 · *Design, not live. UNB is live; the network is not open. The route-coin design described here is chosen and not yet adopted. Every rule is a node of the Unbrowse design graph, cited by id; numbers come from `protocol/params.toml`, and the graph wins where this paper differs. A companion to "On Indexing the Entire Internet's APIs for Agents".*

> **UNB in brief.** Agents pay for routes in dollars (USDC), never in UNB, at prices each lister sets. UNB is live on Arc with a fixed supply of {{supply.total}}, minted once; nothing mints later. Each route entry has its own coin, traded against UNB on a curve, so the stake that backs a route and the rank it earns are priced in UNB. A paid fetch swaps the route's part of the fee into UNB, buys that entry's coin for the payer and stakes it, and {{fees.burn}} of every fee buys UNB and burns it. Bounties for routes nobody has built are posted in UNB. Unbrowse's team ({{allocation.team}}) and treasury ({{allocation.treasury_1}} and {{allocation.treasury_2}}) are locked {{vesting.lock_short}} and {{vesting.lock_long}}, and there is no airdrop. UNB carries no vote, earns nothing for being held, and can lose value; nothing here promises a price.

## Abstract

A shared map of websites' internal APIs is only useful while its routes still work, and sites change without notice. This paper covers how an Unbrowse client chooses among competing bodies for one route, and how that choice follows the map's truth without raters, judges or timers. Each body has its own coin. A route's rank is the geometric mean of two values: the collateral value of stake held by wallets whose own latest paid call on the body passed, and the coin's market cap. Every paid fetch buys and stakes the coin for its payer, so a route's users are its checkers: when their calls fail, their stake leaves its rank, and a fixed body, with its own coin, gains rank with each fetch until it overtakes. Bodies are named by their hash, so anyone may serve them and nobody can alter them. We give the rules, the attacks, the costs the design accepts and what stays open.

## 1. Introduction

A route is a known request to a site's internal API. An entry is one body for that route, named by the hash of its bytes (`R2.4`), and several entries can compete for one route. A route that breaks may keep answering `200` with empty or wrong data, so a client needs a way to tell bodies that work from bodies that used to.

Earlier designs answered with pass rates, ratings, repair bounties and fraud courts. Each one asked someone to report or judge, and each was removed. The current design leaves the judging to the people who already pay for the route. Lewis: "it should just be handled by ranking of security which includes the health with the price backed by verifiers" (`rank.counted-stake`).

Section 2 says what evidence exists, Sections 3 to 6 build the rank from it, Sections 7 to 9 cover breaks, serving and credentials, Section 10 the attacks, Section 11 the costs the design accepts, and Section 12 what is open.

## 2. What the chain can see

A payer pays an entry once, on a cache miss, and calls it free after that (`assume.pay-once`, `R3.12`). The chain sees that one paid line. It never sees repeat calls of a cached body. A failed line within the free-failure cap pays nobody, so the chain sees a route's health mostly as its paid passed lines stopping (`assume.failed-lines-free`). Pass rate comes from each client's own receipts, never from a contract sum (`assume.pass-rate-off-chain`).

That leaves three signals a client can read: who checked an entry and when, how much of its coin is staked and for how long, and what the coin trades at. A paid fetch is also a vote with money: in the current design it buys the entry's coin for its payer and stakes it (`coin.fetch-buys`, `coin.fetch-stakes`).

## 3. Checks

The caller's client checks each call mechanically and signs pass or fail into the line: status, host, a strict match against the response schema, at least one result field present, and a structural hash of the response for signed-in calls (`R3.17`). The mechanical check decides payment. There are no ratings (`R3.21`). A client may ask its own model whether a response is real content that answers the intent (`R3.18`).

A wallet has **checked** an entry once it paid the listed price for a passed line another identity served, or its own live listing served a passed line another identity paid (`coin.check`). A line an identity pays its own entry is never a check, for any wallet (`assume.self-pay-never-counts`). The check is recorded once and never lapses: no timer forces a staker to re-check, and staleness shows through failed paid fetches and through holders selling (`decide.coins-keep-91`, `assume.check-once`). Only a checked wallet's staked coins earn (`coin.check`).

## 4. Counted stake

A coin counts toward an entry's rank only if three things hold (`rank.counted-stake`): it is staked; its wallet has checked the entry; and that wallet's own latest paid call on the entry passed. When the call fails, its stake stops counting until one passes again. The rule needs nobody to report a failure: the failing payer's own client marks its own line.

The coins a fetch buys are staked for the payer in the same call, with the exit delay its client names (`coin.fetch-stakes`). The payer has just seen the route work, so its stake counts at once. A client that leaves the bought coins unstaked only gives up its own owner's earnings and say in rank.

Since a payer runs a kept body free, the latest-call rule sees a failure only on a paid fetch: a first fetch, or a refetch after the cached copy failed. Whether to keep the rule is open (`open.latest-call-rule`).

## 5. Valuing stake

Counted stake is valued in UNB, never counted in coins (`rank.collateral`). Three rules set its value.

- **The lower price.** Each stake is valued at the lower of its coins' time-weighted price over {{rank.price_window}} and what selling them now would return from the curve (`rank.twap-cap`), so a short price spike adds nothing.
- **The last out.** Sale value is computed as if every unstaked coin had first been sold back to the curve (`rank.last-out`). Capital that buys and doesn't stake adds no collateral to anyone.
- **The exit delay.** A staker names its own exit delay when it stakes, the contract holds its coins that long after it asks to unstake, and its stake counts in proportion to the delay from the moment it is staked (`rank.exit-delay`). There is no stake age. The default is {{route_coin.unstake_delay}}; how the delay scales is open (`open.exit-delay-scale`).

Write `Q` for the sum of these values over an entry's counted stake. `Q` is linear in stake, so splitting one stake across many identities scores no more than holding it in one (`rank.score`).

## 6. The rank and the pick

An entry's rank is `S = √(Q · M)` (`rank.score`), where `M` is its coin's market cap: the coin's fixed supply of {{route_coin.supply:n}} times its time-weighted price over the rank's window. The window's length is open; the parameter reads {{rank.price_window}} and the model uses a day (`open.rank-window`). Using the fixed supply makes `M` move only with price: circulating supply times the curve's marginal price would be the same at every point of the curve.

Nothing else enters: no identity weight, no payout factor, no clock (`decide.rank-cap-no-clock`, `decide.users-stake-no-weight`). Lewis on the clock: "we dont need to recheck the verifiers job implicitly is to do that". Each factor answers one question. `M` says whether the market still prefers the route; `Q` says whether the people standing behind it still find that it works.

A client picks among an intent's entries in proportion to rank, keeping an exploration share of {{ranking.exploration_share}} for entries with too few paid calls to measure (`rank.pick`, `R3.4`). The weighted pass rate (`R5.16`) is still reported, and it no longer picks. A client follows this rule because it gives its own owner the route its verifiers back and find working. An old client that picks by pass rate stays safe: it only picks differently for its own owner. If a call fails, the client tries the next entry, then the next, and drives a browser only when none works (`R3.19`).

## 7. Breaks and fixes

There is no repairing a route (`route.replace`). A route that stops passing loses its users' stake from `Q` as their own paid calls fail, and its holders, paid nothing on failed lines, have reason to sell, which lowers `M` (`decide.rank-collateral`). Lewis: "broken route loses its rank because collateral for staking drops as with market cap".

Someone then lists a better body. A missing node walks the page and relearns the route, and on easy sites lists the new body itself (`assume.relearn`). The new body is a new entry with its own coin, launched by its lister's buy or a bounty's (`coin.launch`). Each fetch of it buys and stakes its coin, and each of those stakes counts, since the payers' calls pass. The fix climbs with every fetch and overtakes. Lewis wanted it that way: "we do need coin to follow the hash so that the self repairing bit works by natural selection" (`decide.fetch-buys`).

In the model a broken route lost 22% of its rank as four users' calls failed, with nobody selling, and a fix launched with a tenth of the broken route's lister stake overtook it at its sixth fetch (Appendix A). With fetched coins left unstaked, the fix stalled: the users' stake is what carries it.

## 8. Serving and liveness

Any node that fetched and paid for a body may seed it (`R7.18`), and a node that keeps a route serves its listing by default (`R7.34`), so a route's hosts are its recent users (`assume.hosts-recent-users`). Every client checks each body it is served against the hash in the signed listing; a mismatch is a failed try of that provider, is never paid and is never used (`R7.19`). A provider that answers nothing or serves a mismatch is dropped on a doubling schedule (`R7.20`).

A seeder therefore can't change what it serves, and needs no bond. Lewis: "why do they need to bond to serve? they can just copy and serve for fun to strengthen the network" (`decide.no-server-bond`). Seeding carries no rule: a node seeds what it keeps, whether or not it holds the coin (`decide.seeding-natural`). Servers are paid {{fees.server}} of a fee; a node that serves a route it stakes in earns through its stake (`decide.one-part-to-stake`).

An entry that serves nothing goes off the ranking for one epoch, then two, four and so on, up to {{liveness.penalty_cap}} (`R7.12`). Silence can't be proved, so going dark never forfeits anything (`R7.13`). Redundancy comes from competing entries and from relearning (`R7.17`).

## 9. Credentials and hosts

A credential never reaches a recipe (`credential.never`). A secret is an input each caller fills from its own vault, and the node refuses a recipe holding a value for one. Before listing, the node reads the exact bytes it would publish and refuses any value that reads as a credential and that the walk saw no public source for. Session values come from each caller's own jar. Every fetcher scans what it is served and never runs, keeps, seeds or pays for a flagged recipe. Lewis: "a credential sohuld never be leaked" (`decide.no-credential-leak`). Each check protects the node running it, which is why a peer follows it.

A client calls only hosts bound to the route's site: the same registrable domain, hosts the site declares, or hosts its own pages call (`R2.27`). It refuses a call that needs a sign-in to any host not bound for signed-in calls (`R2.28`).

## 10. Attacks

There are no fraud proofs, no juror votes and no forfeits (`fraud.none`). Each attack below is either priced by the rules or accepted.

| Attack | What it costs or yields | Status |
|---|---|---|
| Wash: pay your own entry | never a check (`assume.self-pay-never-counts`); a washer gets back only its coins' part of the route's share and loses the website and burn shares (`coin.fetch-pays`) | priced |
| Split stake across identities | `Q` is linear, so splitting scores no more (`rank.score`) | priced |
| Pump: buy without staking | adds no collateral (`rank.last-out`), lifts `M` only while held; in the model +88% held a day, gone a day after the sale, for 61 in fees | priced |
| Short price spike | valued at the lower of average and sale value (`rank.twap-cap`) | priced |
| Front-run a bounty's launch | a limit order doesn't fill above its price (`coin.bounty-limit`) | priced for posters who set a limit |
| Front-run a bounty on a trading coin | a large buy like any other; the poster sees the price before confirming (`attack.bounty-front-run`) | accepted |
| Near copy, one changed byte | starts with no stake or market cap; outranks only on real stake and use (`attack.near-copy-coin`) | accepted |
| Insider sells ahead of a break | selling moves price and rank faster than a report would (`attack.insider-exit`) | accepted |
| Copy with far more capital | see Section 11 (`attack.capital-copy`) | accepted |
| Fake failures to sink a rival | a payer's failed call removes only its own stake from the count (`rank.counted-stake`) | priced |

A rival's wash in a small network had no effect in the model once the identity weight went (`decide.users-stake-no-weight`): without the weight, a wash buys exactly the coins its lines buy.

## 11. Costs the design accepts

Three costs follow from ranking by locked capital, and we state them plainly.

**Rank can be bought by locking capital.** With no identity weight, `Q` is what is staked, by whoever stakes it, once one of its wallets has fetched the entry. In the model a holder staking ten times a lister's stake on a rival route outranked it about six to one. When that route broke, the callers it drew lost nothing, since failed calls are free, the holder earned nothing, and it sold its stake for slightly less than it paid. Rank is all the capital buys.

**A far larger copy of a working route can out-earn backing the original.** A copy starts a curve from the bottom, while buying much of the original climbs its curve. In the model, against a lister with 300 staked, backing the original paid more up to about three times that stake. At ten times, copying already earned more over 48 days, and far above it copying left the first lister about an eighth of its income (Appendix A). Callers are served either way. Lewis accepted it as competition (`decide.capital-copy-accepted`), because a copy and a fix are the same act: a new body with its own coin. A rule against one would be a rule against the other.

**A silent holder keeps a broken route ranked.** A holder that neither calls nor sells keeps its stake counting, and its share of the market cap stays. Only the users' share drains as their calls fail. Holders paid nothing on a dead route have reason to sell, and nothing forces them to.

## 12. What stays open

Whether to keep the latest-call rule (`open.latest-call-rule`); how exit delay scales rank (`open.exit-delay-scale`); the rank window's length (`open.rank-window`); the curve's depth, which sets how cheap early rank is (`open.curve-depth`); whether graduation stays (`open.graduation`); what the default entry and its switch test are for, now that rank picks (`open.coin-switch-test`); what catches a bad signed-in route that nobody else can rerun (`open.signed-in-route`); whether a payer that marks a fetch failed and keeps the body is bounded enough (`open.fail-keep-body`); whether a proof should end a listing (`open.coin-fraud`); and whether the constitution's ban on stake in picks gives way to route coins (`open.steefpls-review`). A scoped endorsement, where stake names a route version after the endorser's own use, is being tested as a candidate and is not part of the design (`decide.scoped-endorsement-trial`).

---

## Appendix A. Modelled results

Source: the Quint spec `coins.qnt`, module `coins_current`, core draft PR #540, README sections "The design of 10 November", "The fix overtakes the broken route" and "The pick, and buying rank on a working copy" (`quint.coins-rc`). In the model the exploration share goes to entries with no rank yet, and a stake counts at `delay / (delay + one day)` over a one-day rank window; the protocol leaves both scales open. Amounts are coarse integers, UNB trades against USDC in a constant-product pool that opens at one USDC unit per UNB unit, the fee split is the current one, and rank is in thousandths of a UNB unit. The pick is an action in the random runs, in proportion to rank with an exploration share, and the 20 invariants hold over 2,000 random runs of 20 steps, two to stated bounds (a stake lowers rank, and a sale lifts it, by no more than rounding or, for a sale in the pool, the fee coins it leaves there). Read directions, not sizes.

**Rank under use and failure.**

| Scenario | Result |
|---|---|
| Three more wallets fetch a route | each fetch lifts rank 9 to 11% (811,638 to 1,072,224) |
| A quiet working route | rank unchanged a day and three days later |
| A route breaks, its four users' calls fail, nobody sells | −22% (1,072,224 to 832,945) |
| A fix launched with 30 is fetched by the same four users | 0, then 370,079, 492,579, 598,695 and 696,260, against the broken route's 832,945; two more fetches cross it |
| The same with fetched coins left unstaked | the broken route loses 8%; the fix stalls at 206,710 after one fetch and 219,345 after four |
| The same stake with an exit of an hour, a day, a week | 394,994, 811,638, 1,018,403 |
| 100 wash lines against buying and staking the same coins | the wash ranks 8% lower; it spends 10,000 USDC units for coins worth 5,965, the buy 6,500 UNB units for coins worth 6,369 |
| A lister launches ahead of a 3,000 bounty | with no limit it nets 2,337; with a limit of twice the opening price nothing fills and it loses 14 |
| A rival's 900 wash lines in a network of ten | no effect; with the identity weight on, −95% |
| A washer with 11% of the supply staked pays 10,000 | 755 back as a staker and coins worth 5,308; it loses 3,937 |
| A holder stakes ten times the lister's stake on a rival | outranks it about six to one; when its route breaks it earns nothing and its 3,000 sells for 2,986 |
| 100 paid lines into a UNB pool of 100,000 | UNB's price rises 13%; a dearer UNB buys fewer coins per fetch |

**The fix overtakes.** The broken route is backed by its lister's 300 and four users. With no identity weight a fifth user's fetch counts as the first user's second does, so four wallets stand for any number.

| Fetches of the fix | 0 | 4 | 5 | 6 | 7 | 8 | 16 |
|---|---|---|---|---|---|---|---|
| Fix's rank as a share of the broken route's | 0% | 84% | 95% | 105% | 116% | 126% | 206% |

The count moves with how much the stayers hold against the size of a fetch.

**Copying against backing.** Ten paid lines a day for 16 days, split by rank in expected value; a lister with 300 staked; worth gained over doing nothing, in USDC units (idle UNB gains 1,249 as use lifts UNB's price).

| Attacker's capital | Copying | Backing | Lister, attacker copying | Lister, attacker backing | Copy's lines of 160 |
|---|---|---|---|---|---|
| none | | | 2,447 | 2,447 | 0 |
| 30 | 386 | 664 | 1,779 | 2,455 | 49 |
| 300 | 1,336 | 2,213 | 1,528 | 2,490 | 66 |
| 1,000 | 3,537 | 4,539 | 1,083 | 2,591 | 95 |
| 10,000 | 7,998 | 4,422 | 315 | 6,619 | 141 |

At ten times the lister's stake copying already earns more: over 48 days, 18,087 against 15,914 for backing.

**What the model leaves out.** The scenarios above read the pick as its expected value; capacity, deposits, vouchers and Merkle proofs are left out, and every failed line is free.

## Appendix B. Proofs

| Theorem | Statement |
|---|---|
| `UnbVerify.self_paid_never_counts` | A line an identity pays its own entry is never a check or a serve |
| `UnbVerify.serving_counts_as_check` | Serving another identity's paid line counts as a check |
| `UnbVerify.unchecked_earns_nothing` | A wallet that never checked earns nothing |
| `UnbLaunch.free_failure_costs_nothing` | Within the cap a failed line costs its payer nothing |

These Lean theorems in `formal/` (graph `lean.UnbVerify.*`, `lean.UnbLaunch.*`) were written for the earlier route pool. They state rules `coin.check` keeps. No theorem yet covers the rank or the coin contracts.

## Appendix C. Why the design has no raters

Paid raters, a pass-rate pick, repair bounties and a fraud court were all tried and removed: ratings by spec §78 (`R3.21`), the pass-rate pick by route coins (`rank.pick`), repairs by `route.replace`, and fraud proofs by `fraud.none`. Each needed someone to report or judge, and each paid that someone from the route. The rank in Section 6 reads only what payers already do: pay, pass or fail their own calls, stake and sell. The graph keeps each removed rule as a superseded node.

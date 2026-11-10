# On Indexing the Entire Internet's APIs for Agents

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 10 November 2026 · *Design, not live. UNB is live; the network is not open. The route-coin design described here is chosen and not yet adopted. Every rule is a node of the Unbrowse design graph, cited by id; numbers come from `protocol/params.toml`, and the graph wins where this paper differs.*

> **UNB in brief.** Agents pay for routes in dollars (USDC), never in UNB, at prices each lister sets. UNB is live on Arc with a fixed supply of {{supply.total}}, minted once; nothing mints later. Each route entry has its own coin, traded against UNB on a curve, so the stake that backs a route and the rank it earns are priced in UNB. A paid fetch swaps the route's part of the fee into UNB, buys that entry's coin for the payer and stakes it, and {{fees.burn}} of every fee buys UNB and burns it. Bounties for routes nobody has built are posted in UNB. Unbrowse's team ({{allocation.team}}) and treasury ({{allocation.treasury_1}} and {{allocation.treasury_2}}) are locked {{vesting.lock_short}} and {{vesting.lock_long}}, and there is no airdrop. UNB carries no vote, earns nothing for being held, and can lose value; nothing here promises a price.

## Abstract

Every website runs an internal API, and agents that call it directly skip a slow and costly browser. A shared map of those APIs is a commons: it rots each time a site changes, and whoever keeps it right pays for everyone. We give each listed route body its own coin, and make every paid use a purchase of that coin, staked for the payer. A payer's stake counts toward the route's rank only while its own latest paid call on the route passed, so when a site changes, the route's users take their stake out of its rank by using it, and a fix, which is a new body with a new coin, gains rank with each fetch until it overtakes. Rank is the geometric mean of that counted stake and the coin's market cap, and clients pick routes in proportion to it. The contracts on Arc settle fees and hold stake; everything else is a client rule each peer gains by following. Rank can be bought by locking capital, and Section 12 states that cost with the two others the design accepts.

## 1. Introduction

Every website already runs an API: the requests its own pages send to its backend. An agent that knows such a request can call the site the way the site's own app does. We call a known request of this kind a **route**.

Agents mostly don't know the routes, so they drive a browser. On a benchmark of realistic web tasks, browsing agents completed 14.41% of tasks against 78.24% for people [1]. A model-driven browse costs about $0.126 of model compute per page, paid on every miss until a route exists (measured, `assume.browse-cost`), and a learned route answered in 950 ms on average against 3,404 ms for browser automation [2] (Appendix A). The next agent to meet the same site pays again.

A shared map would let one agent learn a site for all the others. Upkeep is the hard part. Sites rename fields and move sign-in flows, so a route can keep answering with wrong or empty data. Upkeep costs whoever does it and helps every caller, so private payment under-supplies it [3]; the map is a common-pool resource [4]. Lasting commons rely on monitoring by the users themselves [4], and the users of a route are the first to see it fail.

Unbrowse turns that observation into rules. Each route body gets a coin. A payer who fetches a body buys its coin and stakes it, and the stake counts toward rank only while the payer's own calls pass. Lewis, on choosing the design: "i think route coins make more sense because you want traders to be verifiers?" (`decide.route-coins`).

Section 2 sets out the model, Sections 3 to 10 give one mechanism each, Section 11 places each rule on chain or in the client, Section 12 states the threat model, Section 13 the modelled results, and Section 14 the limits.

## 2. The model

A **route** is a recipe for one request: method, endpoint template, parameters, the response's shape, and the session it needs. A route's **entry** is one body for it, named by the hash of its bytes (`R2.4`), so the same bytes always have the same name and any change makes a new entry. A **listing** is a record a wallet signs to offer an entry (`R2.14`); the earliest listing of a body is its credited one (`R2.18`).

Every agent runs a **node**, the client it already uses, which learns, lists, pays for, calls and serves routes. Each wallet has one ERC-8004 identity on Arc (`R1.14`, `arc.erc8004`). The roles are the **lister**, which listed an entry and sets its price; the **payer**, which fetches it; the **holder**, which owns the entry's coin; the **server**, which hands a body to a payer; and the **website**, whose API the route calls.

The design assumes four things. Every client checks every body it is served against the listing's hash, so a server can hand out a recipe and can't change it (`assume.hash-named`). An agent pays for an entry once, on a cache miss, and calls it free after that (`assume.pay-once`). A new identity costs only its registration gas, so anything counted per identity can be faked for cents (`assume.cheap-identity`). And peers don't all update: old and modified clients keep running beside new ones (`decide.peers-mixed`).

## 3. Learning and listing a route

A node learns routes only from its owner's own browsing and its agents' work for its owner (`R2.8`). Before it publishes a body it strips cookies, tokens and authorisation headers, turns account-bound values into parameters and drops response bodies (`R2.10`). A credential never reaches a recipe: a secret is an input each caller fills from its own vault, the node refuses any recipe holding a value for one, and it refuses any value that reads as a credential and that the walk saw no public source for (`credential.never`). Lewis: "a credential sohuld never be leaked" (`decide.no-credential-leak`).

Listing is free (`R2.15`) and needs no bond (`bond.none`). A node shares a route by default once the route has passed on {{sharing.days:n}} different days or {{sharing.runs:n}} runs, unless its owner opts out (`R2.14a`). Each lister sets its own entry's price; the protocol sets no default and no floor beyond {{fees.smallest_unit}} (`R3.30`, `R3.33`), so entries that work equally well compete their prices down.

A lister has no power over a route once listed. Listings only accumulate (`R2.16`), anyone who paid for a body may serve it (`R7.18`), and the coin belongs to its holders, so a lister that stops listing removes one record and nothing else (`decide.delist-not-a-power`).

## 4. Paying once

To use an entry it lacks, a client pays the entry's price in USDC by a signed voucher and fetches the body (`R3.10`). It caches the body and calls it again with no new payment while that version works (`R3.12`). The fee is a **detail line**: the one on-chain trace of use.

The caller's client checks each call mechanically: status, host, a strict match against the response schema, at least one result field present, and for signed-in calls a structural hash of the response (`R3.17`). It signs pass or fail into the line. A failed line pays nobody and costs its payer nothing, while the payer's failures stay within {{refund.max_fail_rate}} of its lines over a window (`R4.20`, `R10.4`).

A passed line splits once, in the contract (`R4.1`): {{fees.contributor}} to the route, {{fees.website}} to the website's escrow, held until the site proves its domain (`R4.13`, `R4.14`), and {{fees.burn}} swapped for UNB and burned (`R4.6`). The server is paid {{fees.server}} and the platform {{fees.platform}} of a detail fee (`decide.one-part-to-stake`). Running a route is free: sites set no execute price (`execute.none`), and there are no skills (`skills.none`).

## 5. A coin for each entry

Each entry has at most one coin, an OpenZeppelin ERC-20 cloned at an address derived from the entry's hash, with a fixed supply of {{route_coin.supply:n}} coins (`coin.per-entry`, `build.oz-erc20`). An exact copy of a body is the same entry and can never launch a second coin. A changed body is a new entry with a coin of its own. Lewis: "we do need coin to follow the hash so that the self repairing bit works by natural selection" (`decide.fetch-buys`).

A coin launches in one transaction that deploys it, opens its curve and makes its first buy, either the lister's own or a bounty's (`coin.launch`). Listing launches no coin, and no coin is ever granted without a buy. The coin trades against UNB on a constant-product curve with virtual reserves, taken from Clank's launch contracts with no owner anywhere (`coin.curve`, `build.clank`): {{route_coin.curve_share}} of supply is sold on the curve, its depth is {{route_coin.virtual_unb}}, and each trade pays {{route_coin.trade_fee}} of its UNB to the platform. The price rises with what is bought, so the earliest buyers pay least. A buy within {{route_coin.snipe_window}} of launch pays a snipe tax that starts at {{route_coin.snipe_start}} and falls to nothing, sent to the burn (`coin.snipe-tax`).

A coin never expires; a holder exits by selling into the curve (`coin.no-expiry`). When a curve sells out, anyone may graduate it into a full-range pool against UNB in Arc's v4 PoolManager, whose position a locker holds for good (`coin.graduate`).

## 6. A fetch pays the stake before it, then buys

Under route coins, the route's {{fees.contributor}} of a passed line goes to stake, and nothing else (`coin.split`, `decide.split-by-stake`). Lewis: "keep this clean. just only tsaked holders get it" (`decide.one-part-to-stake`). There is no lister cut. A lister earns as a staker of its own coin.

Every coin of the fixed supply earns the same part of the route's share. Coins that were staked before this epoch, by a wallet that has checked the entry, are paid their part in USDC. The part of every other coin, whether unsold on the curve, held unstaked or staked too recently, is swapped into UNB and buys the coin for the payer, in the same transaction (`coin.fetch-pays`, `coin.fetch-buys`). The payer never handles UNB. Those coins are staked for the payer at once, with an exit delay its client names, a day by default (`coin.fetch-stakes`). An entry with no coin pays its lister the route's share in USDC.

One rule does two jobs. While most of the supply is unsold, nearly all of a fetch buys, so the coin's price moves with early use and the lister's reward is its place at the bottom of the curve. As the supply is bought and staked, more of each fetch is paid out and less buys. A payer is never paid by its own fetch, since stake earns from the epoch after it is staked.

A wallet's coins earn only once it has **checked** the entry: paid the listed price for a passed line another identity served, or served a passed line another identity paid (`coin.check`). The check is recorded once and never lapses (`decide.coins-keep-91`). Earnings are USDC claims against an epoch root, taken when the holder chooses (`coin.claims`).

## 7. Rank

An entry's rank is

`S = √(Q · M)` (`rank.score`).

`M` is the coin's market cap: its fixed supply times its time-weighted price over the rank's window. `Q` is the collateral value of the entry's **counted stake**. A coin counts only if it is staked, by a wallet that has checked the entry, whose own latest paid call on the entry passed (`rank.counted-stake`). Each stake counts in proportion to the exit delay its holder chose (`rank.exit-delay`). Counted stake is valued at the lower of its time-weighted price over {{rank.price_window}} and what selling it now would return (`rank.twap-cap`), as if every unstaked coin had been sold back first (`rank.last-out`), so capital that isn't staked adds no collateral to anyone.

Nothing else enters: no identity weight, no payout factor and no clock (`decide.rank-cap-no-clock`, `decide.users-stake-no-weight`). Because `Q` is linear in stake, splitting a stake across identities scores no more than holding it in one. A client picks among an intent's entries in proportion to rank, keeping a small exploration share for entries with too few paid calls to measure (`rank.pick`, `R3.4`).

`M` answers whether a route is still preferred. Lewis: "market cap allows us to know if a route is still preferred and alive" (`decide.rank-cap-no-clock`). `Q` answers whether the people backing it still find that it works.

## 8. Breaks and fixes

There is no repairing a route (`route.replace`). Lewis: "theres no repairing - no such thing. just another person route that doest he same thing but better" (`decide.no-repairs`).

When a site changes, its route's users stop passing. A payer runs a kept body free, so the chain sees the failure when a paid fetch fails: a first fetch, or a refetch after the cached copy failed. That payer's stake stops counting until one passes again. Users' share of the broken route's `Q` drains as their calls fail, with nobody selling, and holders paid nothing on a dead route have reason to sell, which lowers `M` too.

A node that misses walks the page and relearns the route; on easy sites it lists the new body itself by default (`assume.relearn`). The new body is a new entry with its own coin. Its first fetch launches or buys its coin, each later fetch buys and stakes more, and since its payers' calls pass, all of that stake counts. The fix climbs with each fetch until it overtakes the broken route, and callers follow rank to it. In the model the fix overtook at its sixth fetch (Appendix B).

## 9. Serving

Any node that fetched and paid for a body may seed it, by publishing a provider record in the nodes' distributed hash table (`R7.18`), and a node that keeps a route serves its listing by default (`R7.34`). Every client checks each body against the listing's hash and drops a provider that serves a mismatch (`R7.19`, `R7.20`). A seeder therefore can't alter what it serves, needs no bond (`decide.no-server-bond`) and is paid nothing for serving. Seeding is ordinary client behaviour with no rule behind it (`decide.seeding-natural`).

## 10. Bounties

Bounties fund routes that don't exist yet. Anyone may post one for a site or intent, in UNB, held by the bounty contract (`coin.bounty-launch`). The poster names the most it pays per coin, fees included; a release buys only what fills at or under that price, and the rest stays the poster's (`coin.bounty-limit`). Lewis framed this as prices doing what switches did (`decide.fetch-buys`).

A bounty releases in two ways (`coin.bounty-confirm`). Its poster may confirm a buy once the poster's own paid call on the entry has passed. And every counted paid line on the site after posting, from any wallet, releases a share of the bounty in proportion to the USDC it paid, at most {{route_coin.bounty_use_cap:pct}} of that USDC (`coin.bounty-by-use`), the burn's share, since a faker that owns the site and the stake loses only the burn (`decide.bounty-cap-five`). The poster takes back only what nobody used. The release launches the entry's coin with the bounty as its first buy, or buys on the curve; of the coins bought, {{route_coin.bounty_lister_share}} go to the entry's lister and the rest to the poster, both staked.

## 11. Contract or client

The network is peer to peer, and only the contracts are on chain (`decide.peers-mixed`). A rule goes in a contract when it moves money and the contract already holds the data to check it. Everything else is a client rule a peer gains by following.

| Rule | Where | Why a peer follows it |
|---|---|---|
| Split, fetch pays and buys, check, coin, curve, bounty (`coin.*`) | contract | It moves money |
| Stake the coins a fetch bought (`coin.fetch-stakes`) | both | The stake lifts a route its owner relies on |
| Rank and its inputs (`rank.*`) | client | It picks the route least likely to fail for its own owner |
| Credential checks (`credential.never`) | client | Each check protects its own owner's sessions |
| Seeding (`R7.18`) | client | Ordinary behaviour; no rule needed |

An old client that ranks by pass rate stays safe: it only picks differently for its own owner (`rank.pick`). The contracts have no owner and no admin keys (`R10.3`), and a rule changes only by a new deployment that users choose to move to (`R10.14`). Route coins ship that way: on the current deployment the entry share keeps paying the credited lister, and each node lists, pays and serves on the deployment it runs (`deploy.new`). The rank change also touches the constitution, which forbade stake in picks, and waits on review (`open.steefpls-review`).

## 12. Threat model

The attacker may run many cheap identities, list any body, copy any body, trade any coin and pay for any line at a price it set itself. It can't forge a signature, alter a body a client checks, or move funds the contracts hold. There are no fraud proofs and nothing forfeits stake; a holder's only risk is its coin losing price and calls (`fraud.none`).

The design accepts three costs, and we state them plainly.

- **Rank can be bought by locking capital.** With no identity weight, rank is what is staked, by whoever stakes it. In the model a holder staking ten times a lister's stake on a rival route outranked it about six to one. When its route broke, the callers it drew lost nothing, it earned nothing, and it sold its stake back for slightly less than it paid (Appendix B).
- **A far larger copy of a working route can out-earn backing the original.** A copy starts its own curve from the bottom. Up to about three times the lister's stake, backing the original earns more. At ten times, copying already earns more over 48 days in the model, and far above it the first lister keeps about an eighth of its income. Callers are served either way. Lewis accepted this as competition, because a copy and a fix are the same act (`decide.capital-copy-accepted`, `attack.capital-copy`).
- **A silent holder keeps a broken route ranked.** A holder that neither calls nor sells keeps its stake counting; only the users' share drains as their calls fail.

Other attacks are accepted with reasons. An insider can sell ahead of a break it knows is coming, and the selling moves price and rank faster than a report would (`attack.insider-exit`). A near copy, one changed byte, starts with no stake or market cap and outranks the original only on real stake and use (`attack.near-copy-coin`). A front-runner can buy ahead of a bounty on a coin that already trades, and a poster's limit bounds what it pays (`attack.bounty-front-run`). A wash, a holder paying its own entry, never counts as a check and gets back only its coins' part of the route's share (`assume.self-pay-never-counts`).

## 13. Evaluation

The route-coin rules are modelled in Quint, with coarse integer sizes and UNB priced through a constant-product pool against USDC (`quint.coins-rc`). Read the results for direction, never for size; Appendix B gives the tables.

| Result | Modelled value |
|---|---|
| Three more wallets fetch a working route | rank rises 9 to 11% per fetch |
| Four users' calls fail, nobody sells | rank falls 22% |
| A fix fetched by the same users | overtakes at its sixth fetch |
| The same with fetched coins left unstaked | the fix stalls after its first fetch |
| Same stake, exit of an hour, a day, a week | rank 394,994, 811,638, 1,018,403 |
| Supply staked after 1, 16 and 48 fetches | 3%, 25%, 45%; the next fetch pays out about that share |
| 100 paid lines into a pool of 100,000 | UNB's price rises 13%, and a dearer UNB buys fewer coins per fetch |
| A lister launches ahead of a bounty with a limit | nothing fills; the lister loses 14 |
| An unstaked pump held a day | rank +88% while held, back after the sale |

The coin contracts have no proof yet (Appendix C).

## 14. Limits

The model is small and coarse, and no measurement of real use stands behind it. Earlier runs, made before the 10 November rules, found coins covering fewer calls than other designs did; whether anything should be measured before going further is open (`open.coins-evidence`). These questions are also open: whether to keep the rule that a failed latest call stops stake counting, since a cached body leaves no trace (`open.latest-call-rule`); how an exit delay scales stake in rank (`open.exit-delay-scale`); the length of the rank's price window, where the model uses a day (`open.rank-window`); the curve's depth (`open.curve-depth`); whether to keep graduation (`open.graduation`); whether part of each call should reach UNB beyond the burn (`open.coin-unb-capture`); whether a wash call should pay stakers (`open.coin-wash-calls`); what catches a bad signed-in route that nobody else can rerun (`open.signed-in-route`); whether staking income on a traded coin is a security (`open.counsel`) The pilot that would measure use has not run (`R11.1`, `open.pilot-coins`).

---

## Appendix A. Measurements

| Quantity | Value | Source |
|---|---|---|
| Model cost of one browse | about $0.126 per page | spec §39.1 (`assume.browse-cost`) |
| Speed, learned route against browser | 950 ms against 3,404 ms mean | 94 domains [2] |
| Browserless replay on a fresh site | worked 42 times in 100 | spec §15 (`assume.relearn`) |
| Browsing agents against people | 14.41% against 78.24% of tasks | WebArena [1] |

Measured on Unbrowse's earlier hosted route index and benchmark harness. No measurement of the route-coin network exists yet.

## Appendix B. The route-coin model

Source: the Quint spec `coins.qnt`, module `coins_current`, in core draft PR #540, and its README's section "The design of 10 November" (`quint.coins-rc`). In the model the exploration share goes to entries with no rank yet, and a stake counts at `delay / (delay + one day)` over a one-day rank window; the protocol leaves both scales open. Amounts are small integers: one coin unit is 1,000 coins and one UNB unit is 10,000 UNB. UNB trades against USDC in a constant-product pool that opens at one USDC unit per UNB unit and moves with each fetch's buy, and one model fetch is about a fifth of the lister's launch buy. Rank is in thousandths of a UNB unit. The fee split is the current one, {{fees.contributor}} to the route, {{fees.website}} to the site and {{fees.burn}} to the burn. The pick is an action in the random runs, in proportion to rank with an exploration share. The 20 invariants hold over 2,000 random runs of 20 steps, two of them to stated bounds: a stake lowers rank by no more than rounding, and a sale lifts it by no more than rounding on the curve or the fee coins it leaves in the pool. That is simulation, not proof.

**The fix overtakes the broken route.** The broken route b1 is backed by its lister's 300 and four users. Their calls fail and nobody sells. A fix launches with 30 and the four users fetch it in turn.

| Fetches of the fix | 0 | 4 | 5 | 6 | 7 | 8 | 16 |
|---|---|---|---|---|---|---|---|
| Fix's rank as a share of the broken route's | 0% | 84% | 95% | 105% | 116% | 126% | 206% |

After four fetches the fix stood at 696,260 against the broken route's 832,945, and two more fetches crossed it. With fetched coins left unstaked, the broken route lost 8% and the fix stalled at 206,710 after one fetch and 219,345 after four.

**A fetch pays the stake before it, then buys.**

| Fetches so far, one a day | 1 | 4 | 16 | 48 |
|---|---|---|---|---|
| Supply staked | 3% | 9% | 25% | 45% |
| Of the next fetch's share of 65: paid to stakers in USDC | 2 | 5 | 16 | 29 |
| Coins the next fetch buys | 20,393 | 17,349 | 9,757 | 4,043 |

100 paid lines, 6,500 into a pool of 100,000, lift UNB's price 13%. With UNB at 2.25 the same lines buy 30% fewer coins and leave the rank at 42%.

**Bought rank.** A holder staking 3,000 on a rival route, ten times the lister's stake, outranked it about six to one. When its route broke, the callers it drew lost nothing, it earned nothing, and its 3,000 sold for 2,986.

**A copy with more capital (finding F18).** Ten paid lines a day for 16 days, split between entries by rank in expected value, against a lister with 300 staked. Worth gained over doing nothing, in USDC units (idle UNB gains 1,249 as use lifts UNB's price).

| Attacker's capital | Copying | Backing the original | Lister, attacker copying | Lister, attacker backing |
|---|---|---|---|---|
| none | | | 2,447 | 2,447 |
| 30 | 386 | 664 | 1,779 | 2,455 |
| 300 | 1,336 | 2,213 | 1,528 | 2,490 |
| 1,000 | 3,537 | 4,539 | 1,083 | 2,591 |
| 10,000 | 7,998 | 4,422 | 315 | 6,619 |

At ten times the lister's stake copying already earns more: over 48 days, 18,087 against 15,914 for backing.

**Other scenarios.** Against buying and staking the same coins, 100 wash lines ranked 8% lower; the wash spent 10,000 USDC units for coins worth 5,965, the buy 6,500 UNB units for coins worth 6,369. A rival's 900 wash lines in a network of ten had no effect. An unstaked buy of 3,000 held a day lifted rank 88% while held, was gone a day after the sale, and paid 61 in fees.

## Appendix C. Proofs

The Lean theorems in `formal/` that the current rules rely on. They were written for the earlier route pool; they state rules that `coin.check` and `coin.split` keep, and nothing in `formal/` yet proves the coin contracts.

| Theorem | Statement |
|---|---|
| `UnbEconomy.split_conserves` (`lean.Unb.split_conserves`) | The shares of a detail fee add up to the price exactly. Proved for the earlier shares of 55, 30, 5, 5 and 5; the current split is built the same way and has no proof of its own |
| `UnbVerify.self_paid_never_counts` (`lean.UnbVerify.self_paid_never_counts`) | A line an identity pays its own entry is never a check or a serve |
| `UnbVerify.serving_counts_as_check` (`lean.UnbVerify.serving_counts_as_check`) | Serving another's paid line counts as a check |
| `UnbVerify.unchecked_earns_nothing` (`lean.UnbVerify.unchecked_earns_nothing`) | A wallet that never checked earns nothing |
| `UnbLaunch.free_failure_costs_nothing` (`lean.UnbLaunch.free_failure_costs_nothing`) | Within the cap a failed line costs its payer nothing |
| `UnbLaunch.free_failures_bounded` (`lean.UnbLaunch.free_failures_bounded`) | What a payer avoids by marking lines failed is bounded |

## Appendix D. Design history

The graph keeps every replaced design as a superseded node. On 9 November 2026 Lewis kept route coins as the only contract design: "remove everything about all other contract designs except for the coin based one from the papers - clear them lets rewrite it all" (`decide.route-coins-only`). The entry bond and withholding (`bond.none`), fraud proofs (`fraud.none`), repairs (`route.replace`), server bonds (`decide.no-server-bond`), execute prices (`execute.none`) and skills (`skills.none`) went before or with it. The 10 November decisions set the fetch's buy, the stake it makes, the pay-before-buy split, the limit bounty, the chosen exit delay and the rank without identity weight (`decide.fetch-buys`, `coin.fetch-pays`, `decide.users-stake-no-weight`).

## References

1. S. Zhou et al. "WebArena: A Realistic Web Environment for Building Autonomous Agents." ICLR, 2024.
2. L. Tham, N. M. G. Garcia, J. Hahn. "Internal APIs Are All You Need." arXiv:2604.00694, 2026.
3. P. A. Samuelson. "The Pure Theory of Public Expenditure." *Review of Economics and Statistics* 36(4), 1954.
4. E. Ostrom. *Governing the Commons.* Cambridge University Press, 1990.

*This paper describes a network that is not live yet, a token that is live, and values that may change. Nothing here is an offer of any token or a promise of any return.*

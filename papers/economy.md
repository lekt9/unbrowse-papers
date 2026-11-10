# Paying for the Map: The UNB Economy

**Lewis Tham** · Unbrowse · lewis@unbrowse.ai · 10 November 2026 · *Design, not live. UNB is live; the network is not open. The route-coin design described here is chosen and not yet adopted. Every rule is a node of the Unbrowse design graph, cited by id; numbers come from `protocol/params.toml`, and the graph wins where this paper differs. A companion to "On Indexing the Entire Internet's APIs for Agents".*

> **UNB in brief.** Agents pay for routes in dollars (USDC), never in UNB, at prices each lister sets. UNB is live on Arc with a fixed supply of {{supply.total}}, minted once; nothing mints later. Each route entry has its own coin, traded against UNB on a curve, so the stake that backs a route and the rank it earns are priced in UNB. A paid fetch swaps the route's part of the fee into UNB, buys that entry's coin for the payer and stakes it, and {{fees.burn}} of every fee buys UNB and burns it. Bounties for routes nobody has built are posted in UNB. Unbrowse's team ({{allocation.team}}) and treasury ({{allocation.treasury_1}} and {{allocation.treasury_2}}) are locked {{vesting.lock_short}} and {{vesting.lock_long}}, and there is no airdrop. UNB carries no vote, earns nothing for being held, and can lose value; nothing here promises a price.

## Abstract

Unbrowse is a shared map of websites' internal APIs, which agents call directly instead of driving a browser. This paper covers its money. Agents pay once per route body, in USDC, at a price the body's lister set; the fee splits in the contract between the route, the website and a burn. The route's part goes to the stake behind it. Each body has its own coin, sold on a curve against UNB, and a fetch first pays the coins already staked and checked, then spends the rest buying the coin for its payer and staking it. Bounties for missing routes are limit orders in UNB, released by use. UNB's supply is fixed, nothing mints, and the burn and the fetch's buy are the mechanisms that touch it. We set out who pays, what UNB does, who holds it, where fees go, and what can go wrong.

## 1. Introduction

A route is a known request to a site's internal API, and an entry is one body for it, named by the hash of its bytes (`R2.4`). A route is cheap to call and costly to keep right, since sites change. The economy has one job: pay the people who back routes that work, and stop paying them when the routes stop working.

The design puts that pay in the hands of the route's own users. A payer who fetches a body buys a share of it, as a coin, and that coin earns only while staked by a wallet that saw the route work. Lewis: "stake that route coin to make usdc per transaction" (`coin.stake`). The companion selection paper covers how stake turns into rank and how a broken route loses it.

Sections 2 to 5 cover who pays and how a fee splits, Sections 6 to 10 what UNB and the coins do, Sections 11 to 13 the supply and who holds it, Sections 14 and 15 where value flows, and Sections 16 and 17 the risks and open questions.

## 2. Who pays, and in what

Agents pay in USDC, Arc's native dollar, which also pays Arc's gas (`arc.usdc`). They never pay in UNB. A payer signs a voucher for an entry's price and fetches the body; its client then caches the body and calls it with no new payment while that version works (`R3.10`, `R3.12`). On-chain fees therefore count adopters, one line per payer per body, and the volume of calls never reaches the chain (`assume.pay-once`, `assume.demand-is-adoption`).

Each lister prices its own entry. The protocol sets no default and no floor beyond USDC's smallest unit, {{fees.smallest_unit}} (`R3.30`), and the client suggests no price (`R3.33`). A price schedule may depend on the payer's public record (`R3.31`). Entries that work equally well compete on price, so a lister that overcharges loses picks to one that charges less.

A node pays its fees from its own deposit, funded by what it earns or by its owner with a card or USDC on Arc (`R1.29`). Running a route costs nothing beyond that one fee: sites set no execute price (`execute.none`), and there are no skills to pay for (`skills.none`).

## 3. The split of a fee

A passed detail line of price `p` splits in the contract (`R4.1`):

| Share | Goes to |
|---|---|
| {{fees.contributor}} | the route: its staked, checked coins, or the lister while the entry has no coin (`coin.split`) |
| {{fees.website}} | the website's escrow (`R4.13`) |
| {{fees.burn}} | swapped for UNB and burned (`R4.6`) |
| {{fees.server}} | the node that served it |
| {{fees.platform}} | the platform |

The parts add up to the price exactly; rounding goes to the burn (`R4.2`). The split is fixed in immutable contracts (`R4.4`). The live deployment still pays the earlier split, with shares to the server and the platform, until this design is adopted and peers move to its new deployment (`deploy.new`).

Under route coins the route is the one paid party besides the website and the burn (`decide.one-part-to-stake`). Lewis: "remove this. contirbutor gets those instead ... keep this clean. just only tsaked holders get it". Serving is unpaid work any holder of a body may do, and a node that serves a route it stakes in is paid through its stake. The platform takes nothing from use.

## 4. The website escrow

Every passed line adds the website's share to its domain's escrow, whether or not the site has heard of Unbrowse (`R4.13`, `R10.5`). A site owner claims it by an on-chain DNSSEC proof of a TXT record naming its wallet; after {{escrow.wait}} the escrow is released and later shares go to it directly (`R4.14`). A domain without DNSSEC can prove control through HTTP witnesses (`R4.15`), whose backing under route coins is still open (`open.witness-backing`). What happens to escrow never claimed is open (`R4.16`).

## 5. Failed calls are free

A failed line pays nobody and costs its payer nothing while its failures stay within {{refund.max_fail_rate}} of its lines over a window, with a floor of {{refund.min_lines:n}} lines so a fresh payer can fail a few times for free (`R4.20`). Beyond the cap a failed line pays as a passed one (`R4.22`). What a payer can avoid by marking lines failed is bounded (`lean.UnbLaunch.free_failures_bounded`). A payer can mark a fetch failed and keep the body; whether that bound is enough is open (`open.fail-keep-body`).

Free failures matter to the rank: a failed line on a broken route pays its stakers nothing, so holders of a dead route are paid nothing to stay.

## 6. What UNB does

UNB is the base asset of the route market.

- **Route coins trade against it.** Every entry's coin has a curve or pool against UNB (`coin.curve`, `coin.graduate`), so the stake that ranks a route is priced in UNB.
- **A fetch buys it.** The part of a fee that buys a coin is swapped from USDC into UNB first, through UNB's existing pool (`coin.fetch-buys`, `arc.unb`).
- **Bounties are posted in it.** A bounty for a missing route is UNB held by the bounty contract (`coin.bounty-launch`).
- **The burn destroys it.** {{fees.burn}} of every fee buys UNB and burns it, and so do the snipe tax on early coin buys and the deposits an HTTP domain round burns (`R4.6`, `coin.snipe-tax`, `R4.15`, `R9.29`).

UNB carries no vote (`R10.14`), and holding it pays nothing (`R4.6`). Agents never need it: a payer's client swaps for it inside the fetch, and the payer never handles UNB.

## 7. Route coins

Each entry has at most one coin, a standard ERC-20 cloned at an address derived from the entry's hash, with a fixed supply of {{route_coin.supply:n}} (`coin.per-entry`, `build.oz-erc20`). An exact copy is the same entry and can't launch a second coin.

A coin launches with a first buy, the lister's own or a bounty's, in one transaction the launcher pays gas for (`coin.launch`). Listing launches nothing, and no coin is granted without a buy. Whether a lister's node makes a default launch buy is open (`open.coin-dev-buy-default`).

The curve is constant-product with virtual reserves, from Clank's launch contracts with no owner (`coin.curve`, `build.clank`). {{route_coin.curve_share}} of supply is sold on it and the rest is held back for graduation; its virtual UNB reserve is {{route_coin.virtual_unb}}, which sets how fast the price rises (`open.curve-depth` asks whether it should be shallower). Each buy and sell pays {{route_coin.trade_fee}} of its UNB to the platform. Lewis wanted early backing cheaper: "it should be when its earlier its chepaer for just htat route so people are incentivised to buy earlier" (`decide.early-cheaper`). A buy within {{route_coin.snipe_window}} of launch pays a snipe tax falling from {{route_coin.snipe_start}} to nothing, sent to the burn, so bots in the first minutes don't take the bottom of the curve (`coin.snipe-tax`).

A coin never expires: "make it not expire like a typical coin" (`coin.no-expiry`). When a curve sells out, anyone may graduate it into a full-range pool against UNB in Arc's v4 PoolManager, locked for good; the pool's trading fees go to the coin's staked, checked holders (`coin.graduate`).

## 8. A fetch pays the stake before it, then buys

The route's share of a fetch does two things in one rule (`coin.fetch-pays`). Every coin of the fixed supply earns the same part of it. Coins staked before this epoch by a wallet that has checked the entry are paid their part in USDC. The part of every other coin, unsold, unstaked or staked too recently, is swapped into UNB and buys the coin for the payer (`coin.fetch-buys`), and those coins are staked for the payer at once (`coin.fetch-stakes`).

Write `r` for the route's share of a line and `σ` for the fraction of the supply that is staked and earning. The stakers are paid `σ·r` in USDC and `(1 − σ)·r` buys. On a new route almost nothing is staked, so almost all of a fetch buys and the coin's price climbs with each new user; the lister, who bought first, sits at the bottom of the curve. As users accumulate, `σ` grows, each fetch pays out more and buys less, and each later user gets fewer coins for the same fee. In the model about 3% of the share was paid out with 3% of the supply staked, and 45% with 45% (Appendix B). Each buy also moves UNB's own price: in the model 100 paid lines lifted UNB 13%, and a dearer UNB buys fewer coins per fetch.

A payer isn't paid by its own fetch, since stake earns from the epoch after it is staked. There is no lister cut. Lewis: the split is "based on the staked tokens and how much they own ... variable not based on whether they listed it" (`decide.split-by-stake`). Changing the fee split this way waits on review before it is adopted (`coin.fetch-pays`).

## 9. Staking, checks and exit

A holder stakes coins to earn; staked coins earn from the next epoch close and unstaked coins earn nothing (`coin.stake`). Staked coins earn only once their wallet has checked the entry, by paying the listed price for a passed line another identity served or by serving a passed line another identity paid (`coin.check`). A line an identity pays its own entry is never a check (`assume.self-pay-never-counts`). The check costs nothing beyond ordinary use and never lapses (`decide.coins-keep-91`).

A staker names its exit delay when it stakes; the contract holds its coins that long after it asks to unstake, and a longer delay counts for more in rank (`rank.exit-delay`). A client names {{route_coin.unstake_delay}} by default. How delay scales rank is open (`open.exit-delay-scale`).

Earnings are USDC claims taken against each epoch's root whenever the holder chooses, so the contract never loops over holders (`coin.claims`). There is no bond, nothing is withheld from a claim (`bond.none`), and nothing can forfeit stake (`fraud.none`). A holder's risk is its coin losing price and its route losing calls.

## 10. Bounties

Bounties fund routes that don't exist. They come from nodes that need a missing route, and callers on existing routes pay nothing into them (`decide.miss-pledges`). Anyone may post one for a site or intent, in UNB (`coin.bounty-launch`).

A bounty is a limit order: its poster names the most it pays per coin, fees and tax included, and a release buys only what fills at or under that price (`coin.bounty-limit`). It releases two ways (`coin.bounty-confirm`). The poster may confirm a buy once its own paid call on the entry has passed. And every counted paid line on the site after posting, from any wallet, releases a share in proportion to the USDC it paid, at most {{route_coin.bounty_use_cap:pct}} of that USDC (`coin.bounty-by-use`). The cap is the burn's share because it must not exceed what a faker can never get back: a faker that owns the site and the stake loses only the burn (`decide.bounty-cap-five`). The poster takes back what nobody used. A release launches the entry's coin with the bounty as its first buy, or buys on the curve at market at once (`coin.bounty-no-slicing`). Of the coins it buys, {{route_coin.bounty_lister_share}} go to the lister and the rest to the poster, both staked.

Lewis, on why a lister needs nothing upfront: "bounties will share 50% of the bounty with the dev and 50% with itself so they dont need upfront costs - only if the bounty approves it" (`coin.bounty-launch`).

## 11. Supply

UNB's total supply is {{supply.total}}, minted once at genesis on Arc mainnet, with {{supply.decimals:n}} decimals (`R9.1`, `R9.2`). Nothing mints after genesis: {{supply.minted_after_launch}} (`R10.2`). Burns only remove UNB, so the unburned supply can only shrink (`R9.30`).

## 12. Allocation and locks

Genesis allocated the whole supply, and nothing is allocated later (`R9.3`).

| Holder | Share | Terms |
|---|---|---|
| Public launch pool | {{allocation.public_pool}} | The open market, in UNB's existing public pool on Arc (`R9.4`, `R9.27`) |
| Rewards reserve | {{allocation.reserve}} | Locked in the utility contract; releases UNB only for the listing roots it posts (`R9.14`) |
| Treasury, first tranche | {{allocation.treasury_1}} | Locked {{vesting.lock_short}} |
| Treasury, second tranche | {{allocation.treasury_2}} | Locked {{vesting.lock_long}} |
| Team, investors inside it | {{allocation.team}} | Locked {{vesting.lock_short}} |
| Airdrop | {{allocation.airdrop}} | None |

A locked line moves nothing before its month and may move all of itself from it (`R9.12`). The reserve pays no bounty, reward or match, never stakes, and its job beside listing roots is open (`R9.14`, `R10.9`).

## 13. What Unbrowse holds

The team intends to buy up to {{allocation.team_launch_buy_max}} of supply on the open market at launch, from disclosed wallets; that is team-held UNB and never counts as outside demand (`R9.4a`). Unbrowse posts bounties as an ordinary holder, from its own UNB, on the same terms as anyone (`R8.12`). Its bounties leave half their coins staked in its name, so it can become a large holder of early routes' coins; how that is disclosed is open (`open.treasury-staker`), as is whether the team line funds bounties (`open.team-line-bounties`). The founder is the network's main trust point until the handover is well under way, and that must be disclosed (`R11.13`).

## 14. Where fees go

| Flow | From | To |
|---|---|---|
| Route share, {{fees.contributor}} | each passed line | staked, checked coins in USDC, and coin buys for the payer (`coin.fetch-pays`) |
| Website share, {{fees.website}} | each passed line | the domain's escrow (`R4.13`) |
| Burn, {{fees.burn}} | each passed line | UNB bought and burned, batched once an epoch (`R4.6`) |
| Snipe tax | early coin buys | the burn (`coin.snipe-tax`) |
| Coin trade fee, {{route_coin.trade_fee}} | each coin buy and sell | the platform (`coin.curve`) |
| Graduated pool fees | trades of a graduated coin | its staked, checked holders (`coin.graduate`) |
| UNB trade tax, {{pool.trade_tax}} | every UNB trade | Unbrowse, to fund the company (`R9.28a`) |

The UNB trade tax is the pool's own fee of {{pool.fee}}, so a swap pays it once (`R9.28a`). The burn is a buyback funded from fees and is disclosed as one; it isn't a price support (`R4.7`, `R9.30`).

## 15. Where UNB demand comes from

Four mechanisms touch UNB. A fetch's buy swaps USDC into UNB and leaves it in a coin's curve. A bounty locks UNB until it releases into a coin. The burn removes UNB for good. And holders who want stake that counts in rank need a route's coin, priced in UNB. Each depends on paid use: if agents stop paying for routes, all four stop. Whether part of each call should reach UNB beyond the burn is open, since the route's whole share now goes to coin stakers (`open.coin-unb-capture`).

## 16. Economic risks

- **UNB and every coin can fall.** Nothing promises a price, and a route that stops working loses calls and holders.
- **Rank can be bought by locking capital.** With no identity weight, rank is what is staked; a holder with ten times a lister's stake outranked it about six to one in the model and earned nothing for it when its route broke (selection paper).
- **A far larger copy can out-earn backing the original.** In the model backing a working route earned more than copying it up to about three times the lister's stake; at ten times, copying already earned more over 48 days (18,087 against 15,914), and far above it the first lister kept about an eighth of its income (`attack.capital-copy`). Lewis accepted it as competition (`decide.capital-copy-accepted`).
- **A silent holder keeps a broken route ranked**, since only failed calls and sales take stake out.
- **Insiders can sell ahead of a break** they know of (`attack.insider-exit`).
- **A limit protects only a poster who sets one**, and release by use releases at most {{route_coin.bounty_use_cap:pct}} of what lines paid.
- **The evidence is a coarse model.** Earlier runs found coins covered fewer calls than other designs and coin investors losing money in most draws (`open.coins-evidence`); those runs predate the 10 November rules.
- **Legal and audit.** Whether staking income on a traded coin is a security is for counsel (`open.counsel`). The token launched before the contract audit and legal opinion that gate the opening, which must be disclosed as a risk (`R11.8`).

## 17. Open questions

Beyond those above: whether claims still vest (`open.claims-vest`); whether a node posts a bounty by default when it misses a site (`open.coin-miss-bounty`); how a bounty matches an entry (`open.coin-bounty-site`); whether wash calls should pay stakers (`open.coin-wash-calls`); whether a node buys and stakes a route's coin on its own after it works (`open.use-to-own`); whether the pilot runs route coins (`open.pilot-coins`); and whether steefpls accepts the change to the constitution and the fee split (`open.steefpls-review`).

---

## Appendix A. A fetch, worked through

Take an entry whose coin has launched, a line of price `p` that passed, and a fraction `σ` of the coin's supply staked by checked wallets before this epoch.

1. The contract splits `p`: {{fees.website}} to the website's escrow, {{fees.burn}} to the burn buffer, and `r` = {{fees.contributor}} of `p` to the route (`R4.1`).
2. `σ·r` is credited to the staked, checked coins pro rata through a running sum, as USDC claims (`coin.fetch-pays`, `coin.claims`).
3. `(1 − σ)·r` is swapped from USDC into UNB through UNB's pool, paying the pool's fee, and buys the entry's coin on its curve or in its pool (`coin.fetch-buys`, `R9.28`).
4. The coins bought are staked for the payer with its client's exit delay (`coin.fetch-stakes`). The payer has just checked the entry, so they count in rank at once and earn from the next epoch.
5. The payer caches the body and calls it free after this (`R3.12`).

If the entry has no coin, steps 2 to 4 are replaced by paying `r` to the lister in USDC.

## Appendix B. Modelled results

Source: the Quint spec `coins.qnt`, module `coins_current`, core draft PR #540, README section "A fetch pays the stake before it, then buys" (`quint.coins-rc`). Coarse integer sizes; UNB trades against USDC in a constant-product pool that opens at one USDC unit per UNB unit and moves with each buy. The split is the current one. The 20 invariants hold over 2,000 random runs of 20 steps, which is simulation, not proof. Read directions, not sizes.

| Fetches so far, one a day | 1 | 4 | 16 | 48 |
|---|---|---|---|---|
| Supply staked | 3% | 9% | 25% | 45% |
| Of the next fetch's share of 65: paid to stakers in USDC | 2 | 5 | 16 | 29 |
| Coins the next fetch buys | 20,393 | 17,349 | 9,757 | 4,043 |

| Scenario | Modelled result |
|---|---|
| A ten-line fetch with the lister staked | the lister's stake is paid 63 of 650 and the payer nothing; the next fetch pays that payer 90, and 165 in all |
| A broken route, ten failed lines | no staker is paid and the caller pays nothing |
| A washer with 11% of the supply staked pays 10,000 | it gets 755 back as a staker and coins worth 5,308, and loses 3,937: the site's and the burn's shares and the price it moved |
| 100 paid lines, 6,500 into a UNB pool of 100,000 | UNB's price rises 13%; with UNB at 2.25 the same lines buy 30% fewer coins and leave the rank at 42% |
| A lister launches ahead of a 3,000 bounty | with no limit it nets 2,337; with a limit of twice the opening price nothing fills and it loses 14 |
| Three more wallets fetch a route | rank rises 9 to 11% per fetch, and the lister's coins go from 303 to 337 in value |

## Appendix C. Proofs

`UnbEconomy.split_conserves`: a fee's shares add to its price exactly, proved for the earlier shares of 55, 30, 5, 5 and 5 (`lean.Unb.split_conserves`); the current split is built the same way, with the burn taking the remainder, and has no proof of its own. `UnbLaunch.free_failure_costs_nothing` and `UnbLaunch.free_failures_bounded`: a failed line within the cap costs nothing, and what a payer avoids is bounded. `UnbVerify.self_paid_never_counts` and `UnbVerify.unchecked_earns_nothing`: self-payment is never a check, and an unchecked wallet earns nothing. These were written for the earlier route pool; the coin contracts have no proof yet.

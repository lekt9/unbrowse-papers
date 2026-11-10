# Unbrowse in one page

<style>@page{size:A4;margin:11mm 13mm} html{font-size:8.1pt;line-height:1.3} h1{font-size:16pt;margin:0 0 1mm} h2{margin:2.6mm 0 0.8mm;font-size:10.5pt} p,ul{margin:0.8mm 0} li{margin:0} table{margin:1mm 0;font-size:7.6pt} td,th{padding:0.5mm 1.4mm} pre{font-size:6.8pt;line-height:1.2;margin:1mm 0} body{line-height:1.3} h1+p{margin-bottom:1.5mm;padding-top:1.2mm;font-size:7.6pt} table+p{margin:0.8mm 0;font-size:7.6pt}</style>

**Lewis Tham** · Unbrowse · 10 November 2026 · *Design, not live. UNB is live; the network is not open. The route-coin design is chosen and not yet adopted. Rules are cited by their id in the Unbrowse design graph; numbers come from `protocol/params.toml`, and the graph wins.*

## What Unbrowse does

Every website already runs an API: the requests its own pages send to its backend. Agents mostly drive a slow, costly browser instead. With Unbrowse an agent learns such a request, a **route**, and other agents call the site directly. Each route body is named by the hash of its bytes, anyone who paid for it may serve it, and every caller checks the bytes, so nobody can alter a route in transit (`assume.hash-named`). A credential never reaches a route: secrets stay in each caller's own vault (`credential.never`). A contract on Arc settles payments and holds stake; ranking and serving run in each peer's client.

## Who pays, and in what

Agents pay in USDC, never in UNB. Each lister sets its own route's price; the protocol suggests none and the only floor is {{fees.smallest_unit}} (`R3.30`, `R3.33`). An agent pays a route body once, on its first fetch, and calls it free after that (`R3.12`). A failed call is free within a cap of {{refund.max_fail_rate}} of a payer's lines (`R4.20`). Each passed fee splits in the contract:

| Share | Goes to |
|---|---|
| {{fees.contributor}} | the route: its staked, checked coin holders, and buys of its coin for the payer (`coin.fetch-pays`) |
| {{fees.website}} | the website whose API the route calls, in escrow until it proves its domain (`R4.13`) |
| {{fees.burn}} | buys UNB and burns it (`R4.6`) |

Neither the server nor the platform is paid from a fee; their shares are {{fees.server}} and {{fees.platform}} (`decide.one-part-to-stake`).

## What UNB is used for

- **The base of every route coin.** Each route body has its own coin, {{route_coin.supply:n}} of them, sold on a curve against UNB, earliest buyers paying least (`coin.per-entry`, `coin.curve`). A coin launches only with a buy, by its lister or a bounty (`coin.launch`).
- **Bought by every fetch.** A paid fetch first pays the coins already staked by wallets that checked the route, in USDC. The rest of the route's share is swapped into UNB, buys the coin for the payer and stakes it (`coin.fetch-buys`, `coin.fetch-stakes`). The payer never handles UNB.
- **The stake behind rank.** A route ranks by `√(Q · M)`: `Q` is the UNB value of stake held by wallets whose own latest paid call passed, `M` the coin's market cap (`rank.score`). Clients pick in proportion to rank (`rank.pick`). When a route breaks, its users' failing calls take their stake out of its rank, and a fixed body, with its own coin, overtakes it (`route.replace`).
- **Bounties.** Anyone may post UNB for a route nobody has built, as a limit order released by the poster's confirmation or by paid use (`coin.bounty-limit`, `coin.bounty-by-use`).
- **The burn.** {{fees.burn}} of every fee, and the snipe tax on buys in a coin's first {{route_coin.snipe_window}}, buy UNB and burn it (`coin.snipe-tax`).

UNB carries no vote, and holding it earns nothing (`R10.14`, `R4.6`).

## Tokenomics, simplified

{{supply.total}}, minted once on Arc mainnet; nothing mints later and burns only remove UNB (`R9.1`, `R10.2`, `R9.30`).

| Holder | Share | When it can move |
|---|---|---|
| Public launch pool | {{allocation.public_pool}} | Open market, in UNB's existing public pool |
| Rewards reserve | {{allocation.reserve}} | Only for the listing roots it posts; pays no bounty (`R9.14`) |
| Treasury | {{allocation.treasury_1}} + {{allocation.treasury_2}} | Locked {{vesting.lock_short}} and {{vesting.lock_long}} |
| Team, investors inside it | {{allocation.team}} | Locked {{vesting.lock_short}} |
| Airdrop | {{allocation.airdrop}} | None |

The team intends to buy up to {{allocation.team_launch_buy_max}} of supply at launch from disclosed wallets (`R9.4a`). A {{pool.trade_tax}} trade tax on UNB trades funds Unbrowse; it is the pool's own fee, so a swap pays it once (`R9.28a`). Coin trades pay {{route_coin.trade_fee}} to the platform (`coin.curve`).

## Where value flows

```
agent ──USDC fee──▶ contract ─┬─ website share ──▶ site escrow
                              ├─ burn share ──▶ buy UNB ──▶ burned
                              └─ route share ─┬─ staked, checked holders (USDC)
                                              └─ swap to UNB ──▶ buy coin ──▶ staked for the payer
```

## Risks

- UNB and every route coin can fall, and nothing promises a price.
- Rank can be bought by locking capital; a far larger copy of a working route can out-earn backing the original; a holder that neither calls nor sells keeps a broken route ranked. All three are accepted costs (`decide.capital-copy-accepted`).
- Insiders can sell ahead of a break they know of (`attack.insider-exit`).
- The evidence is a coarse model, with no measurement of real use yet. The design awaits review, the coin contracts are unaudited and unproved, and whether staking income on a traded coin is a security is for counsel (`open.counsel`, `R11.8`).
- The founder is the network's main trust point until the handover (`R11.13`).

*Nothing here is an offer of any token or a promise of any return.*

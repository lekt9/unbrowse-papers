# Unbrowse in one page

<style>@page{size:A4;margin:11mm 13mm} html{font-size:8.1pt;line-height:1.3} h1{font-size:16pt;margin:0 0 1mm} h2{margin:2.6mm 0 0.8mm;font-size:10.5pt} p,ul{margin:0.8mm 0} li{margin:0} table{margin:1mm 0;font-size:7.6pt} td,th{padding:0.5mm 1.4mm} pre{font-size:6.8pt;line-height:1.2;margin:1mm 0} body{line-height:1.3} h1+p{margin-bottom:1.5mm;padding-top:1.2mm;font-size:7.6pt} table+p{margin:0.8mm 0;font-size:7.6pt}</style>

**Lewis Tham** · Unbrowse · 29 October 2026 · *Design, not live. Numbers come from `protocol/params.toml`; the protocol specification wins. Status: constant is fixed in the contracts, launch may be tuned, proposed is set before launch.*

## What Unbrowse does

Every website already runs an API: the requests its own pages send to its backend. Agents mostly drive a slow, costly browser instead. With Unbrowse one agent learns such a request, a **route**, lists it, and every other agent calls the site directly. The map lives on its users' machines, peer to peer; a contract on a public blockchain records who listed, served and paid. Logins and response data stay on the caller's device.

## Who pays, and in what

Agents pay per use in USDC, a dollar stablecoin, never in UNB; the client suggests about $0.01 a fetch. Each fee splits 55% to the contributor that learned the route, 30% to the website (escrowed until it proves the domain), 5% to the node that served it, 5% to the platform, and 5% buys UNB and destroys it. Skill calls split 90% author, 5% burn, 5% platform. All shares are fixed in the contracts.

## What UNB is used for

- **Bond.** A wallet that lists routes locks one refundable bond (floor 50,000 UNB). Bounty rewards fill it first, then 50% of each dollar claim, swapped into UNB. Provable fraud burns it.
- **Bounties.** A caller posts USDC for a missing route; on delivery it is swapped for UNB and 90% goes to the builder. In the first 12 months the founder posts bounties from the reserve: 50,000 UNB per accepted route.
- **Onboarding and the burn.** The reserve pays newcomers' first writes and trial credits. 5% of every fee and bounty buys UNB and destroys it.

UNB carries no vote and no share of fees. Holding it earns nothing.

## Tokenomics, simplified

1,000,000,000 UNB, minted once; nothing is minted later, and burns only remove UNB.

| Holder | Share | When it can move | Status |
|---|---|---|---|
| Unbrowse: team and company, any investors inside | 40% | 10% of supply at launch; 30% after a 12 months cliff, monthly over 36 months | launch; launch part proposed |
| Builders | 25% | Only to builders: 1 UNB per UNB of judged reserve reward, then bounty matches. Never into the pool | proposed |
| Rewards reserve | 20% | Only as bounty rewards and onboarding, within budgets | constant |
| Liquidity and market maker | 10% | Pool seed (position locked, term TBD) and market-maker inventory, in wallets apart from Unbrowse's | proposed |
| FDRY holder migration | 5% | To FDRY holders from a snapshot; terms TBD | proposed |

Unlocked supply, millions of UNB, derived from the shares above (builders and reserve move only as earned and are left out):

| Months after launch | 0 | 6 | 12 | 24 | 48 |
|---|---|---|---|---|---|
| Unbrowse | 100 | 100 | 100 | 200 | 400 |
| Liquidity and market maker | 100 | 100 | 100 | 100 | 100 |
| FDRY migration, at most | 50 | 50 | 50 | 50 | 50 |
| **Total, at most** | **250** | **250** | **250** | **350** | **550** |

```
 Agent --USDC--> Settlement --> contributor 55%, website 30%, node 5%, platform 5%   (USDC)
                     |
                     +--5% USDC--> UNB/USDC pool --> UNB bought --> destroyed
 Bounty USDC --> pool --> UNB --> builder 90% (fills its bond first), burn 5%, platform 5%
 Reserve 20% --> first-year bounties, onboarding        Builders 25% --> builders, with judged bounties
 Unbrowse 40% --> 10% at launch, then monthly after the cliff     Liquidity 10% --> pool seed, market maker
```

**Why a token.** Dollars carry use, where a price must hold still. UNB gives builders a share of the map, prices identities from a supply the network holds, funds bounties before revenue, and can't be forked with the code.

## Top risks

**Founder trust:** at launch the founder judges bounties alone; a second reviewer group joins by month 12. **Demand may not come:** the burn, bounties and the handover grow only with paid use. **UNB can fall,** and a thin early pool moves on small swaps; a fall cuts what a bond costs a cheater. **Legal and the dollar:** a legal opinion is a gate before the token; USDC's issuer can freeze it.

Nothing here is an offer of any token or a promise of any price or return. **TBD:** the reading of Unbrowse's launch unlock; the builders, liquidity and FDRY sizes and FDRY terms; the pool seed's lock; UNB's decimals; the daily match budget; judged bounties after year one. The token launches on gates, not a date: 50 outside paying wallets in a month, audited contracts, the legal opinion, the pilot's measurements.

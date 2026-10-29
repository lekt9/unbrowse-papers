# Unbrowse in one page

<style>html{font-size:8.8pt} h1{font-size:19pt} h2{margin:4mm 0 1.4mm;font-size:11.5pt} h1+p{margin-bottom:4mm} pre{font-size:7pt;line-height:1.25}</style>

**Lewis Tham** · Unbrowse · 29 October 2026 · *Design, not live. Numbers are filled from `protocol/params.toml`. Status: constant is fixed in the contracts, launch may be tuned by the pilot, proposed is fixed before launch. The protocol specification wins.*

## What Unbrowse does

Every website already runs an API: the requests its own pages send to its own backend. Agents mostly don't know them, so they drive a slow, costly browser. With Unbrowse one agent learns such a request, a **route**, lists it, and every other agent then calls the site directly. The map lives on its users' machines, peer to peer; a contract on a public blockchain records who listed, served and paid. Logins and response data stay on the caller's device.

## Who pays, and in what

Agents pay per use in dollars (USDC, a dollar stablecoin), never in UNB. The route's contributor sets the price; the client suggests about $0.01 a fetch. Each fee splits:

| Contributor, who learned the route | Website the route calls, escrowed until it proves the domain | Node that served the recipe | Burn: buys UNB and destroys it | Platform, the developers of the open code |
|---|---|---|---|---|
| 55% | 30% | 5% | 5% | 5% |

All five shares are constant: fixed in the contracts. Skill calls and a site's own action prices split 90% author or site, 5% burn, 5% platform.

## What UNB is used for

- **Bond.** A wallet that lists routes locks one refundable bond: opening price 250,000 UNB, floor 50,000 UNB. Nothing is paid up front; bounty rewards fill it, then 50% of each dollar claim, swapped into UNB. Provable fraud burns it.
- **Bounties.** A caller posts USDC for a missing route. On delivery the contract swaps it for UNB and pays 90% to the builder (proposed), so builders own part of the map.
- **First-year bounties.** Before buyers exist, the founder posts bounties from the reserve for 12 months: 50,000 UNB per accepted route, at most 137,000 UNB a day.
- **Onboarding.** The reserve pays newcomers' first writes and trial credits, at most 50,000 UNB a day and 20,000,000 UNB in all.
- **The burn.** 5% of every fee and of every bounty payout buys UNB and destroys it.

UNB carries no vote and no share of fees. Holding it earns nothing; pay depends on work, never on stake.

## Tokenomics, simplified

**Supply.** 1,000,000,000 UNB, minted once at launch. Minted after launch: 0. Burns only remove UNB, so supply only falls.

| Holder | Share | When it can move | Status |
|---|---|---|---|
| Founder: pool seed | 10% | Seeds the public UNB/USDC pool. The position is locked; the term is TBD. | launch |
| Founder: earmarked for builders | 41% | Only to builders, as bounty rewards: 1 UNB per UNB of reserve bounty reward paid for a judged route. Never into the pool. | launch |
| Rewards reserve | 20% | Only within the bounty and onboarding budgets above, never past its allocation. | constant |
| Treasury and investors, team included | 29% | Nothing for 12 months, then linear over 36 months. The team and investor split is TBD. | launch |

The founder's own stake inside its 51% is 0%; its personal stake is in the treasury's team share. There is no emission: only the treasury, and the pool seed once its term is set, unlock on a schedule.

**Why a token at all.** Dollars carry use, where a price must hold still. UNB does what a dollar can't: it gives builders a share of the map, prices identities from a supply the network holds, funds bounties before revenue, and can't be forked with the code.

```
  Agent pays USDC per use
          |
          v
  Settlement contract --55%--> contributor       (USDC)
          |           --30%--> website escrow    (USDC)
          |           --5%---> serving node      (USDC)
          |           --5%---> platform          (USDC)
          | 5%
          v
  UNB/USDC pool --> UNB bought --> destroyed

  Bounty USDC --> pool --> UNB --90%--> builder --> fills its bond first
                               --5%---> destroyed
                               --5%---> platform
  Reserve (20%)   --> first-year bounties, onboarding
  Earmark (41%)   --> builders, only with judged reserve bounties
  Claims while a bond is short --50%--> pool --> UNB in the bond
  Provable fraud --> bond and unvested claims destroyed
```

## Top risks

1. **Founder trust.** At launch the founder judges bounties alone, holds the earmark and provides the pool. Others review by month 12.
2. **Demand may not come.** The burn, bounties and the handover grow only with paid use.
3. **UNB can fall.** Fees stay in dollars, but a fall cuts what a bond costs a cheater.
4. **A thin pool.** Early swaps move the price; net UNB flow at pilot volumes is not modelled.
5. **Wrong data that looks right.** Checks catch it on public routes; nobody else can re-run a signed-in one.
6. **Legal and the dollar.** A legal opinion on the founder's distribution and the burn is a gate before the token. USDC's issuer can freeze it.

Nothing here is an offer of any token or a promise of any price or return.

**TBD:** the pool seed's lock term; the treasury's team and investor split; UNB's decimals; re-sizing the bond; the daily match budget; the minimum bounty and deadline range; judged bounties after year one; onboarding at 50,000 UNB or 20,000 UNB a day; the escrow's wait and unclaimed escrow; the pilot's length. The token launches on gates, not a date: 50 outside paying wallets in a month, audited contracts, the legal opinion, the pilot's measurements.

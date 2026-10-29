# Unbrowse in one page

<style>html{font-size:8.8pt} h1{font-size:19pt} h2{margin:4mm 0 1.4mm;font-size:11.5pt} h1+p{margin-bottom:4mm} pre{font-size:7pt;line-height:1.25}</style>

**Lewis Tham** · Unbrowse · 29 October 2026 · *Design, not live. Numbers are filled from `protocol/params.toml`. Status: constant is fixed in the contracts, launch may be tuned by the pilot, proposed is fixed before launch. The protocol specification wins.*

## What Unbrowse does

Every website already runs an API: the requests its own pages send to its own backend. Agents mostly don't know them, so they drive a slow, costly browser. With Unbrowse one agent learns such a request, a **route**, lists it, and every other agent then calls the site directly. The map lives on its users' machines, peer to peer; a contract on a public blockchain records who listed, served and paid. Logins and response data stay on the caller's device.

## Who pays, and in what

Agents pay per use in dollars (USDC, a dollar stablecoin), never in UNB. The route's contributor sets the price; the client suggests about {{fees.suggested_detail}} a fetch. Each fee splits:

| Contributor, who learned the route | Website the route calls, escrowed until it proves the domain | Node that served the recipe | Burn: buys UNB and destroys it | Platform, the developers of the open code |
|---|---|---|---|---|
| {{fees.contributor}} | {{fees.website}} | {{fees.server}} | {{fees.burn}} | {{fees.platform}} |

All five shares are {{fees.contributor:status}}: fixed in the contracts. Skill calls and a site's own action prices split {{fees.skill_author}} author or site, {{fees.skill_burn}} burn, {{fees.skill_platform}} platform.

## What UNB is used for

- **Bond.** A wallet that lists routes locks one refundable bond: opening price {{bond.open}}, floor {{bond.floor}}. Nothing is paid up front; bounty rewards fill it, then {{bond.withheld_share}} of each dollar claim, swapped into UNB. Provable fraud burns it.
- **Bounties.** A caller posts USDC for a missing route. On delivery the contract swaps it for UNB and pays {{bounty.builder}} to the builder ({{bounty.builder:status}}), so builders own part of the map.
- **First-year bounties.** Before buyers exist, the founder posts bounties from the reserve for {{bounty.phase1}}: {{bounty.phase1_reward}} per accepted route, at most {{bounty.phase1_daily}} a day.
- **Onboarding.** The reserve pays newcomers' first writes and trial credits, at most {{onboarding.daily}} a day and {{onboarding.lifetime_cap}} in all.
- **The burn.** {{fees.burn}} of every fee and of every bounty payout buys UNB and destroys it.

UNB carries no vote and no share of fees. Holding it earns nothing; pay depends on work, never on stake.

## Tokenomics, simplified

**Supply.** {{supply.total}}, minted once at launch. Minted after launch: {{supply.minted_after_launch:n}}. Burns only remove UNB, so supply only falls.

| Holder | Share | When it can move | Status |
|---|---|---|---|
| Founder: pool seed | {{allocation.pool_seed}} | Seeds the public UNB/USDC pool. The position is locked; the term is TBD. | {{allocation.pool_seed:status}} |
| Founder: earmarked for builders | {{allocation.earmarked}} | Only to builders, as bounty rewards: {{allocation.earmark_release:n}} UNB per UNB of reserve bounty reward paid for a judged route. Never into the pool. | {{allocation.earmarked:status}} |
| Rewards reserve | {{allocation.reserve}} | Only within the bounty and onboarding budgets above, never past its allocation. | {{allocation.reserve:status}} |
| Treasury and investors, team included | {{allocation.treasury}} | Nothing for {{treasury.cliff}}, then linear over {{treasury.linear}}. The team and investor split is TBD. | {{allocation.treasury:status}} |

The founder's own stake inside its {{allocation.founder}} is {{allocation.founder_own}}; its personal stake is in the treasury's team share. There is no emission: only the treasury, and the pool seed once its term is set, unlock on a schedule.

**Why a token at all.** Dollars carry use, where a price must hold still. UNB does what a dollar can't: it gives builders a share of the map, prices identities from a supply the network holds, funds bounties before revenue, and can't be forked with the code.

```
  Agent pays USDC per use
          |
          v
  Settlement contract --{{fees.contributor}}--> contributor       (USDC)
          |           --{{fees.website}}--> website escrow    (USDC)
          |           --{{fees.server}}---> serving node      (USDC)
          |           --{{fees.platform}}---> platform          (USDC)
          | {{fees.burn}}
          v
  UNB/USDC pool --> UNB bought --> destroyed

  Bounty USDC --> pool --> UNB --{{bounty.builder}}--> builder --> fills its bond first
                               --{{bounty.burn}}---> destroyed
                               --{{bounty.platform}}---> platform
  Reserve ({{allocation.reserve}})   --> first-year bounties, onboarding
  Earmark ({{allocation.earmarked}})   --> builders, only with judged reserve bounties
  Claims while a bond is short --{{bond.withheld_share}}--> pool --> UNB in the bond
  Provable fraud --> bond and unvested claims destroyed
```

## Top risks

1. **Founder trust.** At launch the founder judges bounties alone, holds the earmark and provides the pool. Others review by month {{bounty.second_reviewers_by:n}}.
2. **Demand may not come.** The burn, bounties and the handover grow only with paid use.
3. **UNB can fall.** Fees stay in dollars, but a fall cuts what a bond costs a cheater.
4. **A thin pool.** Early swaps move the price; net UNB flow at pilot volumes is not modelled.
5. **Wrong data that looks right.** Checks catch it on public routes; nobody else can re-run a signed-in one.
6. **Legal and the dollar.** A legal opinion on the founder's distribution and the burn is a gate before the token. USDC's issuer can freeze it.

Nothing here is an offer of any token or a promise of any price or return.

**TBD:** the pool seed's lock term; the treasury's team and investor split; UNB's decimals; re-sizing the bond; the daily match budget; the minimum bounty and deadline range; judged bounties after year one; onboarding at {{onboarding.daily}} or {{onboarding.daily_alternative}} a day; the escrow's wait and unclaimed escrow; the pilot's length. The token launches on gates, not a date: {{launch.gate_payers:n}} outside paying wallets in a month, audited contracts, the legal opinion, the pilot's measurements.

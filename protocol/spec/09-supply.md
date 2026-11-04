## 9. Supply, allocation and distribution

This chapter fixes how much UNB exists, who holds it at genesis, and the only ways it leaves each allocation: the public launch pool, locks and the burn. Amounts here are in UNB unless a rule says USDC (R0.6).

| Term | Meaning |
|---|---|
| Genesis | The single mint of UNB at token launch. It has happened, on Arc mainnet (spec §70.1 item 1). |
| Pool | UNB's public UNB–USDC pool, named in the Settlement contract (R9.27). |
| Public launch pool | The allocation placed on the open market at genesis. |
| Unbrowse | The development company and its team, through disclosed wallets (the founder's and the treasury's). Any investors hold through the team line. |
| Indexer | Any wallet other than Unbrowse's, the reserve's and the pool. |
| Rewards reserve | The minting and rewards allocation, locked in the utility contract. It pays no bounty (spec §80) and posts no listing roots (spec §92); what it does, or its removal, is OPEN (owner). It never stakes or funds another wallet's stake: sponsoring indexers is the market's (R6.23, spec §89). |

### 9.1 Supply

**R9.1** Total supply is {{supply.total}}, minted once at genesis on Arc mainnet. Genesis has happened (spec §70.1 item 1); the token contract has no minter. UNB minted after genesis: {{supply.minted_after_launch}}. The token's address is not given here for now. *(contract)* (spec §42.1, §49.1a, §70.1 item 1; whitepaper §12; `UnbLaunch.lrun_total`)

**R9.2** UNB's decimals are {{supply.decimals:n}}, as the live token has them. Payments are in USDC, so decimals matter only for bonds, bounty stakes, burns and trades. (spec §70.1 item 1; whitepaper Annex B)

### 9.2 Allocation at genesis

**R9.3** Genesis allocates the whole supply, and nothing else is allocated later: *(contract)* (spec §68.2; `UnbLaunch.allocation_sums`)

| Holder | Share of supply | Terms |
|---|---|---|
| Rewards reserve (minting and rewards) | {{allocation.reserve}} | Locked in the utility contract; R9.14 to R9.16 |
| Treasury, first tranche | {{allocation.treasury_1}} | Locked {{vesting.lock_short}} (R9.12) |
| Treasury, second tranche | {{allocation.treasury_2}} | Locked {{vesting.lock_long}} (R9.12) |
| Team (investors inside) | {{allocation.team}} | Locked {{vesting.lock_short}} (R9.12) |
| Airdrop | {{allocation.airdrop}} | None |
| Public launch pool | {{allocation.public_pool}} | The open market (R9.4). PROPOSED |

**R9.4** The public launch pool went to the open market at genesis and trades in UNB's {{pool.seeding}} (R9.27). Its LP lock is {{pool.seed_lock}}, OPEN (owner). Unbrowse adds its own liquidity pool later; when and how large is {{pool.own_lp}}, OPEN (owner). Unbrowse does not sell from the public launch pool. There is no airdrop. (spec §49.1a, §68.2 items 4-5, §70.1 item 7)

**R9.4a** The team intends to buy up to {{allocation.team_launch_buy_max}} of supply on the open market at launch. Those buys are not an allocation: they are team-held, from disclosed wallets, disclosed under R11.6, and MUST NOT be presented as outside demand. They count as insider UNB wherever insiders are bounded. (spec §68.2 item 7)

### 9.3 Unbrowse's lines

**R9.12** The team and treasury lines unlock by locks: a line locked `L` months moves nothing before month `L` and may move all of itself from month `L`, counted from genesis. The team ({{allocation.team}}) and the treasury's first tranche ({{allocation.treasury_1}}) are locked {{vesting.lock_short}}; the second tranche ({{allocation.treasury_2}}) is locked {{vesting.lock_long}}. Nothing unlocks at genesis. Paid volume, price and usage are not inputs. Investor UNB comes out of the team line and unlocks no faster. *(contract)* (spec §68.2; `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.launch_schedule_values`, `UnbLaunch.insiders_unlocked_values`, `Unb.vest_ignores_volume`)

### 9.4 Rewards reserve

**R9.14** The reserve releases no UNB while its job is undecided. Posting listing roots was its last job, and no claim needs a root now (R2.18, spec §92 item D12). It pays no bounty, reward or match: bounties are stakes that holders post from their own UNB (R8.1, spec §80). What it does, or its removal, is OPEN (owner; for steefpls, spec §92 item D12). It MUST NOT match contributor, skill or website earnings, MUST NOT stake or fund another wallet's stake (R6.23, spec §89), and MUST NOT airdrop liquid UNB. *(contract)* (spec §42.1, §48.1, §70.1 item 6, §73.1 item 5, §80, §92 item D12; whitepaper §12)

**R9.15** Everything the reserve pays out, over any sequence of operations, is at most its allocation, {{allocation.reserve}} of supply. *(contract)* (whitepaper A22, A26; `UnbLaunch.reserve_outflow_le_allocation`)

**R9.16** The reserve has no time limit. It ends when it is spent. It pays no onboarding. Real UNB is never handed out free, in the pilot or after it (R11.4). (spec §42.1, §70.1 items 1 and 6; whitepaper Annex E)

### 9.5 The pool

**R9.27** The pool is UNB's existing public UNB–USDC pool on Arc, named in the Settlement contract at deployment. A deploy names that pool and seeds none of its own. Every swap the protocol makes goes through it: stake top-ups bought by a node, the withheld share of claims and the burn share. Bounties are held and paid in UNB and swap nothing (R8.1). Payments for calls never touch it. *(contract)* (spec §41.1, §70.1 item 7; whitepaper §12)

**R9.28** The public pool charges {{pool.fee}} on every swap, paid to its liquidity providers. That is the pool's own term, not a protocol rule: the protocol names the pool (R9.27) and sets none of its fees. Whether the company instead takes a flat share of UNB volume (D-fee3) is OPEN (owner) (Annex C). (spec §33.1, §35.1, §40.3, §72.2)

**R9.28a** A trade tax of {{pool.trade_tax}} on UNB trades is PROPOSED. It goes to {{pool.trade_tax_to}}, to fund the company. Whether it is the fee of R9.28 or on top of it is OPEN (owner). (spec §68.2 item 6)

*Informative.* Buying `k` lots of `N` UNB at once from a pool holding `x` UNB and `y` USDC costs more than `y·kN/(x − kN)`, however the purchase is split, while nobody else trades in between (`UnbLaunch.accepted_ge_bound`, `UnbLaunch.sybil_bonds_cost`, `UnbLaunch.split_buys_cost`). Under the bond price that spec §85 retired, this priced many bonds bought at once. Since spec §85 no rule requires a bond of any size, so it bounds only what stake bought in bulk costs; a fake identity is answered by R6.37.

### 9.6 The burn

**R9.29** UNB is burned from: the burn share of every detail fee ({{fees.burn}}) and of every skill call and execute price ({{fees.skill_burn}}), swapped from USDC; the burn share of every bounty release (R8.9); every bond forfeited for fraud, less the reporter's share (R6.16); and the UNB bought with unvested claims forfeited for fraud (R6.16). Burned UNB is destroyed and paid to nobody. *(contract)* (spec §41.1, §42.1, §73.1 item 6, §80, §92 items D3 and D6; `UnbLaunch.lrun_burned`)

**R9.30** Since nothing mints and burns only grow, the unburned supply can only shrink. The burn share of fees is a buyback funded from fees and MUST be disclosed as one; it is not a price support. (spec §41.1; whitepaper §12; `Unb.wash_never_free`)

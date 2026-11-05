## 9. Supply, allocation and distribution

This chapter fixes how much UNB exists, who holds it at genesis, and the only ways it leaves each allocation: the public launch pool, locks, the listing roots the reserve posts, and the burn. Amounts here are in UNB unless a rule says USDC (R0.6).

| Term | Meaning |
|---|---|
| Genesis | The single mint of UNB at token launch. It has happened, on Arc mainnet (spec §70.1 item 1). |
| Pool | UNB's public UNB–USDC pool, named in the Settlement contract (R9.27). |
| Public launch pool | The allocation placed on the open market at genesis. |
| Unbrowse | The development company and its team, through disclosed wallets (the founder's and the treasury's). Any investors hold through the team line. |
| Builders part | Retired by spec §80: the indexer-seeding part of the reserve, released against judged bounties and as matches. Bounties are stakes any holder posts (R8.1), so nothing is released for them. |
| Indexer | Any wallet other than Unbrowse's, the reserve's and the pool. |
| Rewards reserve | The minting and rewards allocation, locked in the utility contract. It pays no bounty (spec §80) and posts listing roots (R2.20); its remaining job, or its removal, is OPEN (owner). It never stakes or funds another wallet's stake: sponsoring indexers is the market's (R6.23, spec §89). |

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

**R9.4** The public launch pool went to the open market at genesis and trades in UNB's {{pool.seeding}} (R9.27). Its LP lock is {{pool.seed_lock}}, OPEN (owner). Unbrowse adds its own liquidity pool later; when and how large is {{pool.own_lp}}, OPEN (owner). Unbrowse does not sell from the public launch pool. Genesis allocates no airdrop; the FDRY airdrop comes from the team's launch buy (R9.4a). (spec §49.1a, §68.2 items 4-5, §70.1 item 7, §95 item 3)

**R9.4a** The team intends to buy up to {{allocation.team_launch_buy_max}} of supply on the open market at launch. Those buys are not an allocation: they are team-held, from disclosed wallets, disclosed under R11.6, and MUST NOT be presented as outside demand. They count as insider UNB wherever insiders are bounded until they leave the team's wallets. The team airdrops {{allocation.fdry_airdrop}} of supply from them to FDRY holders on the terms of the claim contract (`unbrowse-ai/unbrowse-claim`): {{allocation.fdry_tge}} at launch, the rest over {{allocation.fdry_steps:n}} monthly steps each {{allocation.fdry_step_ratio:n}}× the last, unclaimed steps burned when a wallet's UNB balance falls below what it has received, and leftovers burned at the deadline. (spec §68.2 item 7, §95 item 3)

### 9.3 The builders part (retired)

**R9.5** Retired (owner, 2 November 2026; spec §80): the reserve's builders part, which moved only to indexers as bounty releases and matches. There are no reserve bounties or matches to release it against. `UnbLaunch.builders_only_to_indexers`, `UnbLaunch.builders_never_to_pool` and `UnbLaunch.pool_never_from_earmarked` are history.

**R9.6** Removed (spec §65). It set the founder's own stake at zero inside a founder allocation that was all earmarked for indexers; Unbrowse now owns its team and treasury lines (R9.12).

**R9.7** Removed (spec §65). The team's stake is the team line (spec §68); how it divides between team, company and investors is a cap-table matter, not a protocol rule.

**R9.8** Retired (owner, 2 November 2026; spec §80): builders releases per UNB of reserve bounty reward. `UnbLaunch.demandRelease` is history.

**R9.9** Retired (owner, 2 November 2026; spec §80): it excluded buyer-funded parts from releases and left open whether judged bounties continued after the first phase. Upfront sponsorship of indexers from the reserve (indexer seeding) is OPEN (owner): the owner said bounties replace it.

### 9.4 Genesis seats

**R9.10** Removed (spec §51). No genesis seats are bonded.

**R9.11** Removed (spec §51). It handed genesis seats to indexers one for one; the handover is now measured by the founder's share of listed routes (R11.14).

### 9.5 Unbrowse's lines

**R9.12** The team and treasury lines unlock by locks: a line locked `L` months moves nothing before month `L` and may move all of itself from month `L`, counted from genesis. The team ({{allocation.team}}) and the treasury's first tranche ({{allocation.treasury_1}}) are locked {{vesting.lock_short}}; the second tranche ({{allocation.treasury_2}}) is locked {{vesting.lock_long}}. Nothing unlocks at genesis. Paid volume, price and usage are not inputs. Investor UNB comes out of the team line and unlocks no faster. *(contract)* (spec §68.2; `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.launch_schedule_values`, `UnbLaunch.insiders_unlocked_values`, `Unb.vest_ignores_volume`)

**R9.12b** Unbrowse sells none of its UNB: not the team line, the treasury or the rewards reserve, before or after their locks. The treasury and the reserve are held. From its lock's end the team line pays bounties that Unbrowse posts under §80 as an ordinary holder, sized in dollars, at most {{allocation.team_bounty_pace}} of what is left of the line a month (PROPOSED), and Unbrowse's node checks the routes it posts them on. The wallets are disclosed (R11.6). (spec §95 items 1-2)

**R9.12a** Removed (spec §68). It capped Unbrowse's genesis unlock; nothing unlocks at genesis now.

**R9.13** Removed (spec §66).

### 9.6 Rewards reserve

**R9.14** The reserve releases UNB only for the listing roots it posts (R2.20). It pays no bounty, reward or match: bounties are stakes that holders post from their own UNB (R8.1, spec §80). Its remaining job beside listing roots (partner bonds were retired by spec §73), or its removal, is OPEN (owner). It MUST NOT match contributor, skill or website earnings, MUST NOT stake or fund another wallet's stake (R6.23; delegation was retired by spec §89), and MUST NOT airdrop liquid UNB. *(contract)* (spec §42.1, §48.1, §70.1 item 6, §73.1 item 5, §80; whitepaper §12)

**R9.15** Everything the reserve pays out, over any sequence of operations, is at most its allocation, {{allocation.reserve}} of supply. *(contract)* (whitepaper A22, A26; `UnbLaunch.reserve_outflow_le_allocation`, `UnbLaunch.reserve_rewards_le_reserve`)

**R9.16** The reserve has no time limit. It ends when it is spent. It pays no onboarding, and there is none to pay (R9.17). Real UNB is never handed out free, in the pilot or after it (R11.4). (spec §42.1, §70.1 items 1 and 6; whitepaper Annex E)

### 9.7 Onboarding (retired)

**R9.17** Retired by spec §76 (1 November 2026): Unbrowse's onboarding sponsor. There is no sponsor and no faucet: every write is paid by the wallet that makes it, in USDC on Arc (R1.7 was removed by spec §79).

**R9.18** Retired by spec §76 (1 November 2026): the sponsor's sign-up limits and daily gas cap.

**R9.19** Removed (owner, 31 October 2026; spec §70.1 item 6). It granted the reserve's onboarding budgets in order.

**R9.20** Retired by spec §76 (1 November 2026): the sponsor's payment of a new node's first writes. A wallet that only earns needs a few cents of USDC once, for its identity registration (R1.14); listing needs no gas (R2.15).

**R9.21** Removed (owner, 30 October 2026; spec §72). It granted each sign-up fee credit in Settlement; the sponsor grants no credit.

**R9.22** Removed (owner, 30 October 2026; spec §72). It made a call paid from fee credit pay nobody.

**R9.23** Removed (owner, 31 October 2026; spec §70.1 item 6). It set an eligibility deposit for trial credits; the one-per-person sign-up replaces it. A contributor that only lists and earns needs no deposit.

### 9.8 Partner bonds (retired)

**R9.24** Retired by spec §73 (31 October 2026): the reserve lent entry bonds to named partners. The market sponsors indexers and carries the risk, through private arrangements behind a wallet's own top-ups (R6.23; delegation, which first replaced it, was retired by spec §89), and the reserve never stakes for anyone (R9.14). No bond is lent.

**R9.25** Retired by spec §73 (31 October 2026): the recall of an idle partner bond.

**R9.26** Retired by spec §73 (31 October 2026): the cap on partner bonds out. `UnbLaunch.loans_within_cap` and `UnbLaunch.unguarded_reward_breaks_cap` are kept as history.

### 9.9 The pool

**R9.27** The pool is UNB's existing public UNB–USDC pool on Arc, named in the Settlement contract at deployment. A deploy names that pool and seeds none of its own. Every swap the protocol makes goes through it: stake top-ups bought by a node, the withheld share of claims and the burn share. Bounties are held and paid in UNB and swap nothing (R8.8). Payments for calls never touch it. *(contract)* (spec §41.1, §70.1 item 7; whitepaper §12)

**R9.28** The public pool charges {{pool.fee}} on every swap, paid to its liquidity providers. That is the pool's own term, not a protocol rule: the protocol names the pool (R9.27) and sets none of its fees. Whether the company instead takes a flat share of UNB volume (D-fee3) is OPEN (owner) (Annex C). (spec §33.1, §35.1, §40.3, §72.2)

**R9.28a** A trade tax of {{pool.trade_tax}} on UNB trades is PROPOSED. It goes to {{pool.trade_tax_to}}, to fund the company. Whether it is the fee of R9.28 or on top of it is OPEN (owner). (spec §68.2 item 6)

*Informative.* Buying `k` lots of `N` UNB at once from a pool holding `x` UNB and `y` USDC costs more than `y·kN/(x − kN)`, however the purchase is split, while nobody else trades in between (`UnbLaunch.accepted_ge_bound`, `UnbLaunch.sybil_bonds_cost`, `UnbLaunch.split_buys_cost`). Under the retired bond price (R6.4) this priced many bonds bought at once. Since spec §85 no rule requires a bond of any size, so it bounds only what stake bought in bulk costs; a fake identity is answered by R6.37.

### 9.10 The burn

**R9.29** UNB is burned from: the burn share of every detail fee ({{fees.burn}}) and of every skill call and execute price ({{fees.skill_burn}}), swapped from USDC; the burn share of every bounty release (R8.9); a bounty stake whose poster let a report's window pass (R8.28); every bond forfeited for fraud, less the reporter's share of the fraudster's own bond (R6.16); the stake that backed a fraudulent entry, once the vote lets the burn stand (R6.31, R6.34); the UNB bought with unvested claims forfeited for fraud and with a marked wallet's pool earnings (R6.33); and every lost escalation bond (R5.15). Burned UNB is destroyed and paid to nobody. *(contract)* (spec §41.1, §42.1, §47.1, §73.1 items 6 to 8, §73.5, §80; `UnbLaunch.lrun_burned`)

**R9.30** Since nothing mints and burns only grow, the unburned supply can only shrink. The burn share of fees is a buyback funded from fees and MUST be disclosed as one; it is not a price support. (spec §41.1; whitepaper §12; `Unb.wash_never_free`)

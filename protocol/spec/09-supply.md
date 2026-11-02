## 9. Supply, allocation and distribution

This chapter fixes how much UNB exists, who holds it at genesis, and the only ways it leaves each allocation: launch sponsorship, the public launch pool, locks and the burn. Amounts here are in UNB unless a rule says USDC (R0.6).

| Term | Meaning |
|---|---|
| Genesis | The single mint of UNB at token launch. It has happened, on Arc mainnet (spec §70.1 item 1). |
| Pool | UNB's public UNB–USDC pool, named in the Settlement contract (R9.27). |
| Public launch pool | The allocation placed on the open market at genesis. |
| Unbrowse | The development company and its team, through disclosed wallets (the founder's and the treasury's). Any investors hold through the team line. |
| Builders part | The indexer-seeding part of the reserve: UNB that may reach only indexers, as launch sponsorship (R8.27). Nobody owns it. |
| Indexer | Any wallet other than Unbrowse's, the reserve's and the pool. |
| Rewards reserve | The minting and rewards allocation, locked in the utility contract: the bounties Unbrowse runs and the builders part. It never delegates: sponsoring indexers is the market's, by delegation (R6.30). |

### 9.1 Supply

**R9.1** Total supply is {{supply.total}}, minted once at genesis on Arc mainnet. Genesis has happened (spec §70.1 item 1); the token contract has no minter. UNB minted after genesis: {{supply.minted_after_launch}}. The token's address is not given here for now. *(contract)* (spec §42.1, §49.1a, §70.1 item 1; whitepaper §12; `UnbLaunch.lrun_total`)

**R9.2** UNB's decimals are {{supply.decimals:n}}, as the live token has them. Payments are in USDC, so decimals matter only for bonds, bounty payouts, burns and trades. (spec §70.1 item 1; whitepaper Annex B)

### 9.2 Allocation at genesis

**R9.3** Genesis allocates the whole supply, and nothing else is allocated later: *(contract)* (spec §68.2; `UnbLaunch.allocation_sums`)

| Holder | Share of supply | Terms |
|---|---|---|
| Rewards reserve (minting and rewards) | {{allocation.reserve}} | Locked in the utility contract; R9.5 to R9.9 for its builders part, R9.14 to R9.16 |
| Treasury, first tranche | {{allocation.treasury_1}} | Locked {{vesting.lock_short}} (R9.12) |
| Treasury, second tranche | {{allocation.treasury_2}} | Locked {{vesting.lock_long}} (R9.12) |
| Team (investors inside) | {{allocation.team}} | Locked {{vesting.lock_short}} (R9.12) |
| Airdrop | {{allocation.airdrop}} | None |
| Public launch pool | {{allocation.public_pool}} | The open market (R9.4). PROPOSED |

**R9.4** The public launch pool went to the open market at genesis and trades in UNB's {{pool.seeding}} (R9.27). Its LP lock is {{pool.seed_lock}}, OPEN (owner). Unbrowse adds its own liquidity pool later; when and how large is {{pool.own_lp}}, OPEN (owner). Unbrowse does not sell from the public launch pool. There is no airdrop. (spec §49.1a, §68.2 items 4-5, §70.1 item 7)

**R9.4a** The team intends to buy up to {{allocation.team_launch_buy_max}} of supply on the open market at launch. Those buys are not an allocation: they are team-held, from disclosed wallets, disclosed under R11.6, and MUST NOT be presented as outside demand. They count as insider UNB wherever insiders are bounded. (spec §68.2 item 7)

### 9.3 The builders part

**R9.5** The builders part is held apart inside the reserve; how much of the reserve it is is OPEN (spec §68.4). Builders UNB moves only to indexers, as launch sponsorship (R9.8). No call moves builders UNB to the pool, to Unbrowse or to any other wallet, and no operation moves UNB into it. *(contract)* (spec §49.1, §51.1 item 5, §68.2 item 1; `UnbLaunch.builders_only_to_indexers`, `UnbLaunch.builders_never_to_pool`, `UnbLaunch.pool_never_from_earmarked`)

**R9.6** Removed (spec §65). It set the founder's own stake at zero inside a founder allocation that was all earmarked for indexers; Unbrowse now owns its team and treasury lines (R9.12).

**R9.7** Removed (spec §65). The team's stake is the team line (spec §68); how it divides between team, company and investors is a cap-table matter, not a protocol rule.

**R9.8** Builders UNB is released to indexers only as launch sponsorship, never on a clock and never by a judge: the sponsorship of R8.27 is paid from the builders part while it lasts, then from the rest of the reserve, and sponsorship due to an Unbrowse wallet is paid from the rest of the reserve. The utility contract pays it with the claim of the passed line it rides on; nobody calls it by hand. Before spec §80 builders UNB was released against founder-judged reserve bounties (`allocation.builders_release`); that rule is retired with them. *(contract)* (spec §49.1, §55.1 item 3, §80 item 2; `UnbLaunch.demandRelease` as history)

**R9.9** Retired by spec §80 (2 November 2026): the exclusion of buyer-funded parts from R9.8, and the open question whether judged bounties continue after the first phase (`allocation.builders_after_phase1`). Nothing is judged, commitments are funded by agents and never draw on the builders part, and the builders part moves only as sponsorship during the phase (R8.13). What happens to builders UNB left when the phase ends is OPEN (spec §80.2 item 5).

*Informative.* Launch sponsorship draws at most {{bounty.phase1_daily}} an epoch for {{bounty.phase1}}, about half the {{allocation.reserve}} line over the phase; demand and the per-capability cap decide how much of that is drawn (`sim/capability-bounties-2026-11-02/`, modelled). The cap was set for the old, larger reserve and is OPEN (spec §68.3).

### 9.4 Genesis seats

**R9.10** Removed (spec §51). No genesis seats are bonded.

**R9.11** Removed (spec §51). It handed genesis seats to indexers one for one; the handover is now measured by the founder's share of listed routes (R11.14).

### 9.5 Unbrowse's lines

**R9.12** The team and treasury lines unlock by locks: a line locked `L` months moves nothing before month `L` and may move all of itself from month `L`, counted from genesis. The team ({{allocation.team}}) and the treasury's first tranche ({{allocation.treasury_1}}) are locked {{vesting.lock_short}}; the second tranche ({{allocation.treasury_2}}) is locked {{vesting.lock_long}}. Nothing unlocks at genesis. Paid volume, price and usage are not inputs. Investor UNB comes out of the team line and unlocks no faster. *(contract)* (spec §68.2; `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.launch_schedule_values`, `UnbLaunch.insiders_unlocked_values`, `Unb.vest_ignores_volume`)

**R9.12a** Removed (spec §68). It capped Unbrowse's genesis unlock; nothing unlocks at genesis now.

**R9.13** Removed (spec §66).

### 9.6 Rewards reserve

**R9.14** The reserve releases UNB only for: launch sponsorship, within its caps and phase (R8.13, R8.15, R8.27); and the listing roots it posts (R2.20). It MUST NOT match contributor, skill or website earnings, MUST NOT delegate (R6.30), and MUST NOT airdrop liquid UNB. *(contract)* (spec §42.1, §48.1, §49.1, §70.1 item 6, §73.1 item 5; whitepaper §12)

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

**R9.24** Retired by spec §73 (31 October 2026): the reserve lent entry bonds to named partners. Delegation replaces it (R6.30): the market sponsors indexers and carries the risk, and the reserve never delegates (R9.14). No bond is lent.

**R9.25** Retired by spec §73 (31 October 2026): the recall of an idle partner bond.

**R9.26** Retired by spec §73 (31 October 2026): the cap on partner bonds out. `UnbLaunch.loans_within_cap` and `UnbLaunch.unguarded_reward_breaks_cap` are kept as history.

### 9.9 The pool

**R9.27** The pool is UNB's existing public UNB–USDC pool on Arc, named in the Settlement contract at deployment. A deploy names that pool and seeds none of its own. Every swap the protocol makes goes through it: bond buys, the withheld share of claims, the burn share and bounty payouts. Payments for calls never touch it. *(contract)* (spec §41.1, §70.1 item 7; whitepaper §12)

**R9.28** The public pool charges {{pool.fee}} on every swap, paid to its liquidity providers. That is the pool's own term, not a protocol rule: the protocol names the pool (R9.27) and sets none of its fees. Whether the company instead takes a flat share of UNB volume (D-fee3) is OPEN (owner) (Annex C). (spec §33.1, §35.1, §40.3, §72.2)

**R9.28a** A trade tax of {{pool.trade_tax}} on UNB trades is PROPOSED. It goes to {{pool.trade_tax_to}}, to fund the company. Whether it is the fee of R9.28 or on top of it is OPEN (owner). (spec §68.2 item 6)

*Informative.* Buying `k` bonds of `N` UNB at once from a pool holding `x` UNB and `y` USDC costs more than `y·kN/(x − kN)`, however the purchase is split, while nobody else trades in between (`UnbLaunch.accepted_ge_bound`, `UnbLaunch.sybil_bonds_cost`, `UnbLaunch.split_buys_cost`).

### 9.10 The burn

**R9.29** UNB is burned from: the burn share of every detail fee ({{fees.burn}}) and of every skill call and execute price ({{fees.skill_burn}}), swapped from USDC; the burn share of every released commitment (R8.9); every bond forfeited for fraud, less the reporter's share of the fraudster's own bond (R6.16); the stake that backed a fraudulent entry, once the vote lets the burn stand (R6.31, R6.34); the UNB bought with unvested claims forfeited for fraud and with a marked wallet's pool earnings (R6.33); and every lost escalation bond (R5.15). Burned UNB is destroyed and paid to nobody. *(contract)* (spec §41.1, §42.1, §47.1, §49.1, §73.1 items 6 to 8, §73.5; `UnbLaunch.lrun_burned`)

**R9.30** Since nothing mints and burns only grow, the unburned supply can only shrink. The burn share of fees is a buyback funded from fees and MUST be disclosed as one; it is not a price support. (spec §41.1; whitepaper §12; `Unb.wash_never_free`)

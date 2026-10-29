## 9. Supply, allocation and distribution

This chapter fixes how much UNB exists, who holds it at genesis, and the only ways it leaves each allocation: bounty rewards and releases, onboarding, partner bonds, the pool seed, vesting and the burn. Amounts here are in UNB unless a rule says USDC (R0.6).

| Term | Meaning |
|---|---|
| Genesis | The single mint of UNB at token launch. |
| Pool | The UNB–USDC pool named in the Settlement contract (R9.27). |
| Pool seed | UNB from the liquidity allocation placed in the pool at genesis. |
| Unbrowse | The development company and its team, through one disclosed wallet (the founder's). Any investors hold through Unbrowse's allocation. |
| Builders allocation | UNB that may reach only indexers, against judged bounties and as bounty matches. Nobody owns it. |
| Indexer | Any wallet other than Unbrowse's, the reserve's, the builders allocation's and the pool. |
| Rewards reserve | The allocation that pays bounty rewards and onboarding. |

### 9.1 Supply

**R9.1** Total supply is {{supply.total}}, minted once at genesis on Arc. UNB minted after genesis: {{supply.minted_after_launch}}. No contract has a mint function after genesis. *(contract)* (spec §42.1, §49.1a; whitepaper §12; `UnbLaunch.lrun_total`)

**R9.2** UNB's decimals are {{supply.decimals}}, OPEN (owner). Payments are in USDC, so decimals matter only for bonds, bounty payouts, burns and trades. (whitepaper Annex B)

### 9.2 Allocation at genesis

**R9.3** Genesis allocates the whole supply, and nothing else is allocated later: *(contract)* (spec §65.2; `UnbLaunch.allocation_sums`)

| Holder | Share of supply | Terms |
|---|---|---|
| Unbrowse (team and company; investors inside) | {{allocation.unbrowse}} | {{allocation.unbrowse_tge}} at genesis; {{allocation.unbrowse_vested}} vests by time (R9.12) |
| Rewards reserve | {{allocation.reserve}} | R9.14 to R9.26 |
| Builders | {{allocation.builders}} | Only to indexers (R9.5 to R9.9). PROPOSED size |
| Liquidity and market maker | {{allocation.liquidity}} | Pool seed and market-maker inventory (R9.4). PROPOSED size |
| FDRY holder migration | {{allocation.fdry}} | From a snapshot; terms OPEN (R9.13). PROPOSED size |

**R9.4** The pool seed comes from the liquidity allocation and is placed in the pool at genesis. Its LP position is locked for {{pool.seed_lock}}; the length is OPEN (owner). The rest of the liquidity allocation is the market maker's two-sided inventory, held in wallets apart from Unbrowse's under a disclosed agreement; the market maker provides liquidity only and never generates volume. Unbrowse does not sell from the liquidity allocation. (spec §49.1a, §65.2 item 4)

### 9.3 The builders allocation

**R9.5** Builders UNB moves only to indexers, as bounty releases and matches. No call moves builders UNB to the pool, to Unbrowse or to any other wallet, and no operation moves UNB into it. *(contract)* (spec §49.1, §51.1 item 5, §65.2 item 4; `UnbLaunch.builders_only_to_indexers`, `UnbLaunch.builders_never_to_pool`, `UnbLaunch.pool_never_from_earmarked`)

**R9.6** Removed (spec §65). It set the founder's own stake at zero inside a founder allocation that was all earmarked for indexers; Unbrowse now owns its allocation (R9.12).

**R9.7** Removed (spec §65). The team's stake is Unbrowse's allocation; how it divides between team, company and investors is a cap-table matter, not a protocol rule.

**R9.8** Builders UNB is released to indexers only against judged work, never on a clock: {{allocation.builders_release:n}} UNB for each UNB of reserve bounty reward paid for a route accepted under review (R8.14, R8.21 to R8.24). Buyer-funded parts release none under this rule; on them the builders allocation pays only the match (R8.17), within `m ≤ b` (R8.18). The Distribution contract makes each release with the payout it rides on, recorded under R8.23; nobody calls it by hand. *(contract)* (spec §49.1, §55.1 item 3; `UnbLaunch.demandRelease`, `Unb.bounty_bought_match_never_profits`)

**R9.9** Counting buyer-funded parts for R9.8 would let a builder that funds its own part get back more than it paid (spec §55.2), so they do not count. After the first phase the builders allocation moves only as matches. Whether judged bounties funded from it continue after the first phase, judged with the second reviewer group (R8.24), is OPEN (owner) (`allocation.builders_after_phase1`: {{allocation.builders_after_phase1}}). (spec §49.1, §55.3; `Unb.bounty_match_over_burn_profits`)

*Informative.* In the launch simulation, judged bounties released a small part of the old earmark by the end of the first phase and little after it (spec §55.2, §65.2, modelled); the release rate does not depend on the allocation's size while any is left.

### 9.4 Genesis seats

**R9.10** Removed (spec §51). No genesis seats are bonded.

**R9.11** Removed (spec §51). It handed genesis seats to indexers one for one; the handover is now measured by the founder's share of listed routes (R11.14).

### 9.5 Unbrowse's allocation and the FDRY migration

**R9.12** Unbrowse's allocation unlocks as `U(t) = G + V(t)`, where `G` is {{allocation.unbrowse_tge}} of supply, unlocked at genesis, and `V(t) = 0` for `t < c`, `V(t) = min(T, ⌊T·(t − c)/d⌋)` for `t ≥ c`, with `T` = {{allocation.unbrowse_vested}} of supply, cliff `c` of {{vesting.cliff}} and duration `d` of {{vesting.linear}}, counted in months from genesis. Unbrowse MUST NOT move more than `U(t)` by month `t`. Paid volume, price and usage are not inputs. Investor UNB comes out of this allocation and unlocks no faster. *(contract)* (spec §38.4, §65.2; whitepaper A24; `UnbLaunch.unbrowse_released_le_schedule`, `UnbLaunch.unbrowse_schedule_values`, `Unb.treasuryVested`, `Unb.vest_zero_before_cliff`, `Unb.vest_le_total`, `Unb.vest_monotone`, `Unb.vest_full_at_end`, `Unb.vest_ignores_volume`)

**R9.12a** `G` MUST NOT exceed {{allocation.tge_liquid_max}} of supply, so before the cliff Unbrowse has at most that share of supply to move. *(contract)* (spec §65.2 item 3; `UnbLaunch.tge_liquid_le_tenth`)

**R9.13** The FDRY holder migration pays FDRY holders from a snapshot. Whether as a direct allocation or as bonus UNB through a separate swap, its vesting and the snapshot date are OPEN (owner). The old FDRY token is not touched. Unclaimed migration UNB is not Unbrowse's. (spec §65.2 item 4, §65.5)

### 9.6 Rewards reserve

**R9.14** The reserve releases UNB only for: reserve bounty rewards (R8.14); the bounty match once the builders allocation is spent (R8.17); onboarding (R9.17 to R9.23); partner bonds lent (R9.24); and the listing roots it posts (R2.20). It MUST NOT match contributor, skill or website earnings, and MUST NOT airdrop liquid UNB. *(contract)* (spec §42.1, §48.1, §49.1; whitepaper §12)

**R9.15** Everything the reserve pays out, over any sequence of operations, is at most its allocation, {{allocation.reserve}} of supply. *(contract)* (whitepaper A22, A26; `UnbLaunch.reserve_outflow_le_allocation`, `UnbLaunch.reserve_outflow_le_fifth`, `UnbLaunch.reserve_rewards_le_reserve`)

**R9.16** The reserve has no time limit. It ends when it is spent. Real UNB is never handed out free in the pilot; the pilot uses a test token (R11.4). (spec §42.1; whitepaper Annex E)

### 9.7 Onboarding

**R9.17** Onboarding is paid from the reserve under budgets in UNB per epoch: at most {{onboarding.daily}} in all, of which at most {{onboarding.writes_daily}} for sponsored first writes and at most {{onboarding.credits_daily}} for trial credits. The help itself is paid in USDC: the reserve sells UNB through the pool, never more than the epoch's budget, and its sales are disclosed. No price feed is read; when UNB falls, a budget buys less help. *(contract)* (spec §41.1, §48.1, §50.1; whitepaper A19; `UnbLaunch.onboard_day_le_budget`)

**R9.18** Onboarding over the network's life MUST NOT exceed {{onboarding.lifetime_cap}}, or what the reserve holds. The alternative budget of {{onboarding.daily_alternative}} per epoch under the same cap is OPEN (owner) (Annex C). *(contract)* (spec §50.1; `UnbLaunch.onboard_within_cap`)

**R9.19** Within a budget `B`, identities are granted in order, `g_i = min(r_i, B − Σ_{j<i} g_j)`, where `r_i` is what the i-th identity asks for. However many ask, `Σ g_i ≤ B`; the rest wait for the next epoch's budget. *(contract)* (whitepaper A19; `Unb.issue_le_budget`)

**R9.20** A new identity's first {{onboarding.sponsored_writes:n}} writes (registering its node, setting its on-chain metadata, its first deposit) are gas-sponsored through the wallet's paymaster, within the sponsored-writes budget. Later writes are paid by the writer, through a relayer (R1.7). *(client)* (spec §26, §50.1; whitepaper §12)

**R9.21** A registered ERC-8004 identity that has posted the eligibility deposit MAY receive trial credit of {{onboarding.credit}} in USDC, or {{onboarding.credit_times:n}} times that with an optional proof of personhood, within the trial-credits budget. Credit is non-transferable and pays only route calls. *(contract)* (spec §26, §41.1; whitepaper A19)

**R9.22** A call paid from trial credit pays nobody: no contributor, website, server, burn or platform share. The contributor serves it unpaid and MAY decline it. This restates R3.35. *(contract)* (spec §33.4; whitepaper A19; `Unb.credit_pays_nobody`, `Unb.credit_farming_gains_nothing`, `Unb.funding_conserves`)

**R9.23** The eligibility deposit for trial credits is {{onboarding.eligibility_deposit}}. It stays the node's own and is kept as its call deposit. A contributor that only lists and earns needs no deposit. *(contract)* (spec §26, §38.5; whitepaper §12)

### 9.8 Partner bonds

**R9.24** The reserve MAY lend entry bonds only to named partners, under an agreement disclosed before lending starts, with the partner liable for any forfeit. A lent bond stays the reserve's UNB: the agent cannot sell, transfer or withdraw it. No other bond is lent; starter bonds are not part of the protocol. *(contract)* (spec §33.3, §49.2)

**R9.25** Anyone MAY recall a partner bond once its agent has claimed nothing for {{partner.idle_recall}}. *(contract)* (spec §33.3; whitepaper §17)

**R9.26** Partner bonds out at any time MUST NOT exceed {{partner.loan_cap}} of the reserve's allocation at genesis, measured against that allocation and not the remaining balance, so bounty rewards are never blocked while loans sit at the cap. *(contract)* (spec §49.2; `UnbLaunch.loans_within_cap`, `UnbLaunch.unguarded_reward_breaks_cap`)

### 9.9 The pool

**R9.27** The pool is the routed default UNB–USDC AMM pool on Arc named in the Settlement contract. Every swap the protocol makes goes through it: bond buys, the withheld share of claims, the burn share, bounty payouts and the reserve's onboarding sales. Payments for calls never touch it. *(contract)* (spec §41.1; whitepaper §12)

**R9.28** The pool charges {{pool.fee}} on every swap, paid to liquidity providers in proportion to the liquidity they supply, falling to {{pool.fee_later}} once the network has {{pool.fee_later_agents:n}} daily active agents. How daily active agents are counted, and by whom, is not specified. Whether the company instead takes a flat share of UNB volume (D-fee3) is OPEN (owner) (Annex C). (spec §33.1, §35.1, §40.3)

*Informative.* Buying `k` bonds of `N` UNB at once from a pool holding `x` UNB and `y` USDC costs more than `y·kN/(x − kN)`, however the purchase is split, while nobody else trades in between (`UnbLaunch.accepted_ge_bound`, `UnbLaunch.sybil_bonds_cost`, `UnbLaunch.split_buys_cost`).

### 9.10 The burn

**R9.29** UNB is burned from: the burn share of every detail fee ({{fees.burn}}) and of every skill call and execute price ({{fees.skill_burn}}), swapped from USDC; the burn share of every bounty payout (R8.9); every bond forfeited for fraud; the UNB bought with unvested claims forfeited for fraud; every rejected submission's deposit (R8.21); and every lost escalation bond (R5.15). Burned UNB is destroyed and paid to nobody. *(contract)* (spec §41.1, §42.1, §47.1, §49.1; `UnbLaunch.lrun_burned`)

**R9.30** Since nothing mints and burns only grow, the unburned supply can only shrink. The burn share of fees is a buyback funded from fees and MUST be disclosed as one; it is not a price support. (spec §41.1; whitepaper §12; `Unb.wash_never_free`)

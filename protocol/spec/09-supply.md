## 9. Supply

### 9.1 The token

**R9.1** *(contract)* Total supply is {{supply.total}}, minted once at genesis on Arc mainnet. Genesis has happened; the token contract has no minter. UNB minted after genesis: {{supply.minted_after_launch}}. The token's address is not given here for now.

**R9.2** UNB's decimals are {{supply.decimals:n}}, as the live token has them. Payments are in USDC, so decimals matter only for bounties, burns and trades, coin trades included.

### 9.2 Allocation and locks

**R9.3** *(contract)* Genesis allocates the whole supply, and nothing else is allocated later:

| Holder | Share of supply | Terms |
|---|---|---|
| Rewards reserve (minting and rewards) | {{allocation.reserve}} | Locked in the utility contract; R9.14 to R9.16 |
| Treasury, first tranche | {{allocation.treasury_1}} | Locked {{vesting.lock_short}} (R9.12) |
| Treasury, second tranche | {{allocation.treasury_2}} | Locked {{vesting.lock_long}} (R9.12) |
| Team (investors inside) | {{allocation.team}} | Locked {{vesting.lock_short}} (R9.12) |
| Airdrop | {{allocation.airdrop}} | None |
| Public launch pool | {{allocation.public_pool}} | The open market (R9.4); {{allocation.public_pool:status}} |

**R9.4** The public launch pool went to the open market at genesis and trades in UNB's {{pool.seeding}} (R9.27). Its LP lock is {{pool.seed_lock}}, open (Lewis). Unbrowse adds its own liquidity pool later; when and how large is {{pool.own_lp}}, open (Lewis). Unbrowse does not sell from the public launch pool. There is no airdrop.

**R9.4a** The team intends to buy up to {{allocation.team_launch_buy_max}} of supply on the open market at launch. Those buys are not an allocation: they are team-held, from disclosed wallets, disclosed under R11.6, and MUST NOT be presented as outside demand. They count as insider UNB wherever insiders are bounded.

**R9.12** *(contract)* The team and treasury lines unlock by locks: a line locked `L` months moves nothing before month `L` and may move all of itself from month `L`, counted from genesis. The team ({{allocation.team}}) and the treasury's first tranche ({{allocation.treasury_1}}) are locked {{vesting.lock_short}}; the second tranche ({{allocation.treasury_2}}) is locked {{vesting.lock_long}}. Nothing unlocks at genesis. Paid volume, price and usage are not inputs. Investor UNB comes out of the team line and unlocks no faster.

### 9.3 The reserve

**R9.14** *(contract)* The reserve releases UNB only for the listing roots it posts (R2.20). It pays no bounty, reward or match: bounties are posted by holders from their own UNB (`coin.bounty-launch`). Its remaining job beside listing roots, or its removal, is open (Lewis). It MUST NOT match contributor or website earnings, MUST NOT stake or fund another wallet's stake, and MUST NOT airdrop liquid UNB.

**R9.15** *(contract)* Everything the reserve pays out, over any sequence of operations, is at most its allocation, {{allocation.reserve}} of supply.

**R9.16** The reserve has no time limit. It ends when it is spent. It pays no onboarding. Real UNB is never handed out free, in the pilot or after it (R11.4).

### 9.4 The pool and the trade tax

**R9.27** *(contract)* The pool is UNB's existing public UNB–USDC pool on Arc, named in the Settlement contract at deployment. A deploy names that pool and seeds none of its own. Every USDC swap the protocol makes goes through it: the burn share (R4.6) and the route's part that a fetch spends on its payer's coin (`coin.fetch-buys`).

*Note:* R9.27 named stake top-ups and the withheld share (superseded by `bond.none`) and said payments for calls never touch the pool, which `coin.fetch-buys` contradicts.

**R9.28** The public pool charges {{pool.fee}} on every swap. That is the pool's own term, not a protocol rule: the protocol names the pool (R9.27) and sets none of its fees. The fee is the trade tax of R9.28a; the company takes no flat share of UNB volume beside it.

**R9.28a** A trade tax of {{pool.trade_tax}} on UNB trades goes to {{pool.trade_tax_to}}, to fund the company. It is the pool's own fee of R9.28, not a charge on top of it, so a swap pays it once. How the fee reaches Unbrowse is part of the pool's terms (`pool.own_lp`, `pool.seed_lock`, both open).

### 9.5 The burn

**R9.29** *(contract)* UNB is burned from: the burn share of every detail fee ({{fees.burn}}), swapped from USDC (R4.6); the snipe tax on a coin's early buys (`coin.snipe-tax`); and the deposits and answer deposits an HTTP domain round burns (R4.15). Burned UNB is destroyed and paid to nobody.

*Note:* R9.29's other sources (skill and execute burns, bounty burns, forfeited bonds, backing, unvested claims and escalation bonds) are superseded (`skills.none`, `execute.none`, `coin.bounty-launch`, `bond.none`, `fraud.none`).

**R9.30** Since nothing mints and burns only grow, the unburned supply can only shrink. The burn share of fees is a buyback funded from fees and MUST be disclosed as one; it is not a price support.

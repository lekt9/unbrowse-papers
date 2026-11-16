## 9. Token supply, genesis allocation and burns

*Informative:* UNB has a permanently fixed supply minted once at genesis with zero post-launch inflation. Callers never need UNB to use routes; instead, UNB serves as the reserve numeraire for route-coin curves, the asset locked in bounties, and the supply permanently reduced by fee burns.

### 9.1 Fixed genesis supply

**R9.1** *(contract)* Total UNB supply is {{supply.total}}, minted once at genesis on Arc mainnet into an immutable token contract with zero mint capability. Post-genesis issuance is {{supply.minted_after_launch}} (the mainnet contract address is published separately at opening).

**R9.2** UNB uses {{supply.decimals:n}} decimals on Arc mainnet. Because route prices settle in six-decimal USDC, UNB decimals apply solely to route-coin curves, bounties, pool swaps and burns.

### 9.2 Allocation and cliff locks

**R9.3** *(contract)* Genesis allocated the entire supply once, with zero subsequent allocations:

| Holder | Share of supply | Unlock terms |
|---|---|---|
| Public launch pool | {{allocation.public_pool}} | Open market liquidity (R9.4); share status: {{allocation.public_pool:status}} |
| Rewards reserve | {{allocation.reserve}} | Locked in utility contract; hourly listing roots only (R9.14–R9.16) |
| Treasury (first tranche) | {{allocation.treasury_1}} | Cliff-locked {{vesting.lock_short}} from genesis (R9.12) |
| Treasury (second tranche) | {{allocation.treasury_2}} | Cliff-locked {{vesting.lock_long}} from genesis (R9.12) |
| Team (including any investors) | {{allocation.team}} | Cliff-locked {{vesting.lock_short}} from genesis (R9.12) |
| Airdrop | {{allocation.airdrop}} | None |

**R9.4** The public launch pool entered open-market trading at genesis inside UNB's {{pool.seeding}} (R9.27), with no Unbrowse treasury sales drawn from it and no discretionary airdrop. Launchpad LP lock duration ({{pool.seed_lock}}) and timing/sizing of any supplemental company-seeded LP ({{pool.own_lp}}) remain open.

**R9.4a** The team intends to purchase up to {{allocation.team_launch_buy_max}} of supply on the open market at launch from publicly disclosed wallets (R11.6); those tokens are classified strictly as insider holdings, never reported as external market demand.

**R9.12** *(contract)* Team and treasury allocations unlock strictly by elapsed time cliffs (`L` months from genesis, releasing zero prior to month `L` and unlocking in full at month `L`): {{vesting.lock_short}} for team ({{allocation.team}}) and first treasury tranche ({{allocation.treasury_1}}), and {{vesting.lock_long}} for second treasury tranche ({{allocation.treasury_2}}). Paid call volume, token price and network usage never accelerate unlocks, and any investor tokens come out of the team line on identical locks.

### 9.3 Rewards reserve constraints

**R9.14** *(contract)* The rewards reserve, a small ownerless contract built after the route-coin deployment (R1.9, `decide.match-plan-answers`), disburses UNB only to repay the gas of posting listing roots (R2.20), never more than its balance. It MUST NOT fund bounties (`coin.bounty-launch`), match contributor or website fees, stake on routes, subsidise third-party stakes, or distribute liquid airdrops. Whether what it never spends is eventually burned is open.

**R9.15** *(contract)* Cumulative reserve outflows across all operations can never exceed its {{allocation.reserve}} genesis allocation (`UnbLaunch.reserve_outflow_le_allocation`).

**R9.16** The reserve carries no expiration schedule, pays zero onboarding grants, and never distributes free UNB during or after the pilot (R11.4). The USDC sign-up grant (R1.39) is not paid from the reserve.

### 9.4 Public UNB pool and swap fee

**R9.27** *(contract)* Settlement references UNB's live public UNB-USDC liquidity pool on Arc at deployment without seeding a competing pool. Both epoch fee burns (R4.6) and caller coin purchases inside `coin.fetch-buys` route their USDC-to-UNB swaps through this pool.

*Note:* R9.27's earlier references to bond top-ups and payout withholding are superseded (`bond.none`, `coin.fetch-buys`).

**R9.28** UNB's public pool charges a {{pool.fee}} swap fee as part of the pool's own parameters rather than an extra Settlement surcharge; this pool fee constitutes the R9.28a trade tax.

**R9.28a** Every UNB swap in the public pool pays that {{pool.trade_tax}} trade tax once to {{pool.trade_tax_to}} to fund ongoing company engineering and operations (`pool.own_lp` and `pool.seed_lock` remain open).

### 9.5 Permanent burn sinks

**R9.29** *(contract)* UNB is permanently destroyed from two sources: the {{fees.burn}} burn share of every settled detail fee swapped via `burnBatch` (R4.6) and early-launch route-coin snipe taxes (`coin.snipe-tax`).

*Note:* Earlier burn sources from skills, execute tolls, bounty silence burns and slashed bonds retired under `skills.none`, `execute.none`, `coin.bounty-launch`, `bond.none` and `fraud.none`.

**R9.30** With zero post-genesis minting and strictly non-negative burns, unburned UNB supply can only decrease over time (`Unb.circulating_never_grows`). Fee-funded burns MUST be disclosed transparently as automated buybacks rather than promised price floors.

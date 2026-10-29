## 10. What no version may change

This chapter is the constitution: a permanent list, which no deployment of Unbrowse may change, and the redeploy-only parameters, which change only with a new deployment. It also states what the protocol does not have: owners, votes and price feeds.

### 10.1 The permanent list

**R10.1** A deployment that breaks any item of R10.2 to R10.10 is a fork under another name. The reference client MUST NOT move to it. *(client)* (spec §38.4; whitepaper §7)

**R10.2** No UNB is minted after genesis ({{supply.minted_after_launch}}). *(contract)* (whitepaper §7; R9.1)

**R10.3** The contracts have no owner and no admin keys. No function lets any party, Unbrowse included, change a split, the site-escrow rules or a contract after deployment. *(contract)* (whitepaper §7, §17)

**R10.4** A payer with the refund right pays in full only for uses that passed. A failed line costs it only the serving share, and nobody is paid for a failure. *(contract)* (whitepaper §7; spec §47.2, §51.1 item 2; `UnbLaunch.failed_line_pays_nobody`)

**R10.5** The website whose API a route calls has a share of every detail fee, held in escrow until it claims. *(contract)* (whitepaper §7)

**R10.6** Stake never decides what a node is paid or which entry is picked. *(contract)* *(client)* (whitepaper §7; spec §30.2, §33.2; `Unb.payout_ignores_stake`)

**R10.7** Unbrowse's allocation unlocks by time only: {{allocation.unbrowse_tge}} of supply at genesis, at most {{allocation.tge_liquid_max}}, and the rest after a cliff of {{vesting.cliff}} and then {{vesting.linear}} linear, never by paid volume. *(contract)* (whitepaper §7; spec §38.4, §65.2; `Unb.vest_ignores_volume`, `UnbLaunch.unbrowse_released_le_schedule`, `UnbLaunch.tge_liquid_le_tenth`)

**R10.8** The builders allocation ({{allocation.builders}} of supply) moves only to indexers, never to the pool or to Unbrowse. *(contract)* (whitepaper §7; spec §50.1, §65.2; `UnbLaunch.builders_never_to_pool`)

**R10.9** The rewards reserve never matches earnings. Bounty rewards and the bounty match are not earnings (R8.20). *(contract)* (whitepaper §7; spec §42.1)

**R10.10** A bond is forfeited only for provable fraud, and what is forfeited is burned. *(contract)* (whitepaper §7; spec §33.2)

### 10.2 Redeploy-only parameters

**R10.11** These are constants of the immutable contracts and change only with a new deployment that users choose to move to: the fee splits (`fees.*`); the withdrawal delay (`time.withdrawal_delay`); the bond's opening price, floor and price rule, all in UNB (`bond.*`); the capacity rule (`capacity.*`); the withheld share (`bond.withheld_share`); the vesting and unbonding periods (`claims.*`); the refund right's thresholds (`refund.*` except the client gate); the relayer margin (R1.7); the onboarding budgets per epoch and their lifetime cap (`onboarding.daily`, `onboarding.writes_daily`, `onboarding.credits_daily`, `onboarding.lifetime_cap`); the reserve's bounty budget and phases (`bounty.phase1`, `bounty.phase1_reward`, `bounty.phase1_daily`); and the bounty split, match rate and match budget (`bounty.builder`, `bounty.burn`, `bounty.platform`, `bounty.match_max`, `bounty.match_daily`). *(contract)* (whitepaper §7, §17)

**R10.12** A redeploy-only parameter whose status is *launch* or *proposed* MAY be tuned in the pilot and is fixed when the mainnet contracts deploy. One whose status is *open* MUST be set before then. (R0.3; whitepaper Annex B)

**R10.13** Everything else, prices included, is set by the market or by each client. (whitepaper §7)

### 10.3 What the protocol does not have

**R10.14** Rules change only by a new deployment that users choose to move to. There is no council, no vote and no party that decides disagreements. UNB carries no vote. (whitepaper §7, §17)

**R10.15** The node and contracts are open source and may be forked by anyone. Unbrowse writes the code and is not a party to the protocol. (whitepaper §7, §14, §17)

**R10.16** Stake neither ranks nor votes. Listing needs no bond, and no role needs the bond posted in full (R6.11). A bond's size buys no rank, no pick, no capacity and no vote. The bond target grows with the clean fees a wallet has earned (R6.22); stake never buys the fees. *(contract)* *(client)* (spec §30.2, §33.2, §51.1 item 4, §57)

**R10.17** No rule reads a price feed. No oracle or time-weighted price enters any contract or client rule. Bonds, bounty payouts and onboarding budgets are counted in UNB; payments, deposits and claims in USDC; no rule converts between them (R0.6). *(contract)* *(client)* (spec §41.1, §48.1)

### 10.4 Policies outside the protocol

*Informative.* The items below are policies of the project, not rules of the protocol. No contract enforces them.

*Informative.* Lending markets. The project will not list UNB on lending markets, seed them, or provide liquidity there. This is published as policy and disclosed as unenforceable: anyone can list a token. The case modelled for it was renting key-share seats cheaply with borrowed UNB (spec §49.3); there are no seats since spec §51, and borrowed UNB would still make bonds cheap to rent. (spec §50.1)

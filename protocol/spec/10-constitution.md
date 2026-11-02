## 10. What no version may change

This chapter is the constitution: a permanent list, which no deployment of Unbrowse may change, and the redeploy-only parameters, which change only with a new deployment. It also states what the protocol does not have: owners, votes and price feeds.

### 10.1 The permanent list

**R10.1** A deployment that breaks any item of R10.2 to R10.10 is a fork under another name. The reference client MUST NOT move to it. *(client)* (spec §38.4; whitepaper §7)

**R10.2** No UNB is minted after genesis ({{supply.minted_after_launch}}). *(contract)* (whitepaper §7; R9.1)

**R10.3** The contracts have no owner and no admin keys. No function lets any party, Unbrowse included, change a split, the site-escrow rules or a contract after deployment. *(contract)* (whitepaper §7, §17; spec §70.1 items 2 and 6)

**R10.4** A failed call is free: within the free-failure cap (R4.20) a failed line costs its payer nothing, and nobody is paid for a failure. Beyond the cap it pays as a passed line. *(contract)* (whitepaper §7; spec §70.1 item 2; `UnbLaunch.free_failure_costs_nothing`, `UnbLaunch.free_failures_bounded`)

**R10.5** The website whose API a route calls has a share of every detail fee, held in escrow until it claims. *(contract)* (whitepaper §7)

**R10.6** Stake never decides which entry is picked or what a node is paid for serving. Bond a wallet assigns to a route earns a share of that route's pool (R6.26), paid by the contract, and nothing else. *(contract)* *(client)* (whitepaper §7; spec §30.2, §33.2, §71; `Unb.pick_ignores_stake`, `UnbPool.line_pays_wallet_at_most_contrib`)

**R10.7** Unbrowse's team and treasury lines unlock by time only: nothing at genesis, the team and the treasury's first tranche after {{vesting.lock_short}}, the second tranche after {{vesting.lock_long}}, never by paid volume. *(contract)* (whitepaper §7; spec §38.4, §68.2; `Unb.vest_ignores_volume`, `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`)

**R10.8** The reserve's builders part moves only to indexers, never to the pool or to Unbrowse. *(contract)* (whitepaper §7; spec §50.1, §68.2 item 1; `UnbLaunch.builders_never_to_pool`)

**R10.9** The rewards reserve never matches earnings. Launch sponsorship is not earnings (R8.20); whether a share of the call price paid on top of a contributor's share is a match of earnings under this rule is OPEN (spec §80.2 item 1). *(contract)* (whitepaper §7; spec §42.1)

**R10.10** Only a fraud proof forfeits a bond or any part of it (R6.16, R6.31), and a vote may only release what a proof froze (R6.34). What is forfeited is burned, except the reporter's share of the fraudster's own bond (R6.16). *(contract)* (whitepaper §7; spec §33.2, §73.1 item 6, §73.5 item 6; `UnbVerify.fraud_burn_conserves`, `UnbVerify.vote_never_convicts`)

### 10.2 Redeploy-only parameters

**R10.11** These are constants of the immutable contracts and change only with a new deployment that users choose to move to: the fee splits (`fees.*`); the withdrawal delay (`time.withdrawal_delay`); the bond's opening price, floor and price rule, all in UNB (`bond.*`); the withheld share (`bond.withheld_share`); the route pool's entry share and check window (`route_pool.*`); the reporter's share, the reveal delay, the backing cap, the mark's length and the accident vote's terms (`fraud.*`); the commitment deadline range and minimum (`bounty.deadline_range`, `bounty.minimum`); the escrow wait (`escrow.wait`); the vesting and unbonding periods (`claims.*`); the free-failure cap `ρ` and its floor `N` (`refund.max_fail_rate`, `refund.min_lines`) and its window (`refund.window`); the `burnBatch` caller's margin (`fees.batch_margin`); launch sponsorship's phase, caps and shares (`bounty.phase1`, `bounty.phase1_reward`, `bounty.phase1_daily`, `bounty.sponsor_builder`, `bounty.sponsor_payer`); and the commitment split and release terms (`bounty.builder`, `bounty.burn`, `bounty.platform`, `bounty.release_multiple`, `bounty.sponsored_weight`). *(contract)* (whitepaper §7, §17; spec §70.1 items 2 and 6, §73.1, §73.5, §80)

**R10.12** A redeploy-only parameter whose status is *launch* or *proposed* MAY be tuned in the pilot and is fixed when the mainnet contracts deploy. One whose status is *open* MUST be set before then. (R0.3; whitepaper Annex B)

**R10.13** Everything else, prices included, is set by the market or by each client. (whitepaper §7)

### 10.3 What the protocol does not have

**R10.14** Rules change only by a new deployment that users choose to move to. There is no council, no vote and no party that decides disagreements. UNB carries no vote. (whitepaper §7, §17; spec §70.1 items 2 and 6)

**R10.15** The node and contracts are open source and may be forked by anyone. Unbrowse writes the code and is not a party to the protocol. (whitepaper §7, §14, §17)

**R10.16** Stake neither ranks nor votes. Listing needs no bond, and no role needs the bond posted in full (R6.11). A bond's size buys no rank, no pick, no capacity and no vote. Bond assigned to a route earns from that route's pool (R6.26) and nothing else. *(contract)* *(client)* (spec §30.2, §33.2, §51.1 item 4, §71)

**R10.17** No rule reads a price feed. No oracle or time-weighted price enters any contract or client rule. Bonds and bounty payouts are counted in UNB; payments, deposits, claims and gas in USDC; no rule converts between them (R0.6). *(contract)* *(client)* (spec §41.1, §48.1, §70.1 item 6)

### 10.4 Policies outside the protocol

*Informative.* The items below are policies of the project, not rules of the protocol. No contract enforces them.

*Informative.* Lending markets. The project will not list UNB on lending markets, seed them, or provide liquidity there. This is published as policy and disclosed as unenforceable: anyone can list a token. The case modelled for it was renting key-share seats cheaply with borrowed UNB (spec §49.3); there are no seats since spec §51, and borrowed UNB would still make bonds cheap to rent. (spec §50.1)

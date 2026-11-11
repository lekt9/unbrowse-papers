## 10. Constitutional commitments and voluntary upgrades

*Informative:* To prevent governance capture once developers and websites rely on the map, Unbrowse contracts have zero admin keys, zero upgrade proxies and zero token voting. Core economic promises are immutable in code, and protocol evolution happens exclusively by deploying new contracts that participants choose to adopt on merit.

### 10.1 Non-negotiable invariants

**R10.1** *(client†)* Any contract deployment that violates R10.2, R10.3, R10.4, R10.5, R10.7 or R10.9 ceases to be Unbrowse and constitutes an independent fork under another name; the reference client MUST NOT migrate to it.

*Note:* R10.1 previously included R10.6 (forbidding stake or token prices from entering route selection, superseded by `rank.collateral`) and R10.10 (superseded by `fraud.none`). Adopting that constitutional update awaits co-founder sign-off (`open.steefpls-review`).

**R10.2** *(contract)* Zero UNB is ever minted after genesis ({{supply.minted_after_launch}}).

**R10.3** *(contract)* Protocol contracts hold zero owner roles, zero admin keys and zero pause or upgrade hooks; no party, Unbrowse included, can alter fee shares, escrow rules or user balances after deployment.

**R10.4** *(contract)* Failed calls within a caller's free-failure cap (R4.20) charge the caller nothing and pay nobody; over-cap failures settle under standard passed-line splits.

**R10.5** *(contract)* Every passed detail fee reserves {{fees.website}} in on-chain escrow for the domain owner whose backend API the route calls.

**R10.7** *(contract)* Team and treasury allocations unlock strictly by elapsed time cliffs ({{vesting.lock_short}} and {{vesting.lock_long}}), never by call volume or market price.

**R10.9** *(contract)* The rewards reserve never matches earnings and pays zero bounties.

### 10.2 Immutable parameters and exit-based governance

**R10.11** *(contract)* The following parameters are compiled as immutable constants of each deployment and can change only in a new deployment adopted voluntarily by users: detail fee shares (`fees.contributor`, `fees.website`, `fees.server`, `fees.platform`, `fees.burn`), deposit withdrawal delay (`time.withdrawal_delay`), website escrow wait (`escrow.wait`), HTTP domain-witness parameters (`domain.*`), claim vesting window (`claims.vest`: {{claims.vest}}, whose retention is tracked under `open.claims-vest`), free-failure cap parameters (`refund.max_fail_rate`, `refund.min_lines`, `refund.window`), and the `burnBatch` caller margin (`fees.batch_margin`).

*Note:* Earlier immutable constants for entry bonds, withholding, route-pool splits, fraud courts and stake-bounty timers are superseded; whether `route_coin.*` curve parameters are likewise compiled as immutable factory constants is noted in Annex B.

**R10.12** Parameters marked *launch* or *proposed* MAY be calibrated from empirical pilot data prior to mainnet contract deployment, and all *open* parameters MUST be resolved before opening.

**R10.13** Every remaining quantity, including individual route prices and staker exit delays, is chosen freely by market participants or local client settings.

**R10.14** Rules change solely through deploying new immutable contracts that peers migrate to voluntarily; there is no governance council, no dispute board, and UNB carries zero voting power.

**R10.15** Both node software and smart contracts are open source and freely forkable; Unbrowse authors reference code without holding a privileged protocol role.

### 10.3 Voluntary migration to the route-coin deployment

**deploy.new** *(both)* Because the existing Settlement contract on Arc is immutable, route coins ship as a fresh contract deployment that node operators opt into by configuration. Nodes remaining on the earlier deployment continue settling lister payouts and route pools under its rules, while upgraded nodes list, fetch, stake and settle on the route-coin suite.
*Why a peer follows it:* Migrating gives callers routes ranked by live user-verified collateral and lets builders and callers accrue stake and USDC yield on routes they discover and use, without breaking backward safety for un-upgraded peers.

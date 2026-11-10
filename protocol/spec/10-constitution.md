## 10. Constitution

### 10.1 What a deployment must keep

**R10.1** *(client†)* A deployment that breaks any of R10.2, R10.3, R10.4, R10.5, R10.7 or R10.9 is a fork under another name. The reference client MUST NOT move to it.

*Note:* R10.1 also listed R10.6 (stake and price never enter a pick), superseded by `rank.collateral`, and R10.10, superseded by `fraud.none`. Whether steefpls accepts that change to this chapter is open (`open.steefpls-review`).

**R10.2** *(contract)* No UNB is minted after genesis ({{supply.minted_after_launch}}).

**R10.3** *(contract)* The contracts have no owner and no admin keys. No function lets any party, Unbrowse included, change a split, the site-escrow rules or a contract after deployment.

**R10.4** *(contract)* A failed call is free: within the free-failure cap (R4.20) a failed line costs its payer nothing, and nobody is paid for a failure. Beyond the cap it pays as a passed line.

**R10.5** *(contract)* The website whose API a route calls has a share of every detail fee ({{fees.website}}), held in escrow until it claims.

**R10.7** *(contract)* Unbrowse's team and treasury lines unlock by time only: nothing at genesis, the team and the treasury's first tranche after {{vesting.lock_short}}, the second tranche after {{vesting.lock_long}}, never by paid volume.

**R10.9** *(contract)* The rewards reserve never matches earnings, and it pays no bounty.

### 10.2 Constants and change

**R10.11** *(contract)* These are constants of the immutable contracts and change only with a new deployment that users choose to move to: the fee split (`fees.contributor`, `fees.website`, `fees.server`, `fees.platform`, `fees.burn`); the withdrawal delay (`time.withdrawal_delay`); the escrow wait (`escrow.wait`); the HTTP domain proof's witnesses, majority, windows, deposits, fee, re-check, seasoning and draw (`domain.*`); the claims' vesting period (`claims.vest`, {{claims.vest}}, whose use is open: `open.claims-vest`); the free-failure cap `ρ`, its floor `N` and its window (`refund.max_fail_rate`, `refund.min_lines`, `refund.window`); and the `burnBatch` caller's margin (`fees.batch_margin`).

*Note:* R10.11 also listed the bond, the withheld share, the route pool's entry share, the fraud court's terms and the bounty minimum, respond window and release split, all superseded. The graph does not say whether the route-coin parameters (`route_coin.*`) are constants of the coin contracts (Annex B).

**R10.12** A redeploy-only parameter whose status is *launch* or *proposed* MAY be tuned in the pilot and is fixed when the mainnet contracts deploy. One whose status is *open* MUST be set before then.

**R10.13** Everything else, prices included, is set by the market or by each client.

**R10.14** Rules change only by a new deployment that users choose to move to. There is no council, no vote and no party that decides disagreements. UNB carries no vote.

**R10.15** The node and contracts are open source and may be forked by anyone. Unbrowse writes the code and is not a party to the protocol.

### 10.3 The route-coin deployment

**deploy.new** *(both)* Route coins ship as a new deployment that peers move to by choice. Settlement is immutable (`core#94`), so on the current deployment the entry share keeps paying the credited lister and route stake keeps its pool, and a node lists, pays and serves on the deployment it runs.
*Why a peer follows it:* a node moves because the coin deployment's routes are ranked by the stake their own verifiers hold, and its own holdings there earn what its routes earn; an old client that stays only picks and earns on the old deployment.

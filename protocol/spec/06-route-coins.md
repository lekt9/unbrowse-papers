## 6. Route coins

*Informative:* every entry may have a coin traded against UNB. A paid fetch buys the coin for its payer and stakes it; staked, checked coins earn the entry's fees in USDC; and the coin's market and the stake behind it rank the entry (chapter five). Route coins are the only contract design (`decide.route-coins-only`).

### 6.1 One coin per entry

**coin.per-entry** *(contract)* Each entry has at most one coin, named by its content identifier: a clone of one shared ERC-20 implementation (`build.oz-erc20`) at `CREATE2(factory, salt = c)`, so an exact copy of an entry, being the same entry, can never launch a second coin. Its supply is {{route_coin.supply:n}} coins, fixed at launch, and nothing exists on chain for an entry before its coin launches.

**build.oz-erc20** *(contract)* Each route coin is OpenZeppelin's standard ERC-20, with a fixed supply minted once to the curve and no owner, mint, burn, pause or transfer hook, cloned per entry.

**build.clank** *(contract)* Route coins' curve, snipe tax, graduation and permanently locked pool position follow lalalune's Clank EVM launch contracts, with both audit findings fixed (`CL-02`, a failed launch paid an owner; `CL-03`, no trade deadline) and no owner anywhere. Each borrowed file keeps its own SPDX licence (`open.licences`).

**arc.unb** *(contract)* UNB is the live token on Arc, and it trades in its existing v4 pool, which contracts reach through the `V4UnbPool` adapter. Coins trade against UNB, and the burn's swap goes through that pool.

### 6.2 Launch

**coin.launch** *(contract)* A coin launches in one transaction that deploys it, opens its curve (`coin.curve`) and makes its first buy, which is either a bounty's (`coin.bounty-launch`) or the entry's credited contributor's own (R2.18); the launcher pays the gas. Listing launches no coin, and no coin is ever granted without a buy.

**coin.snipe-tax** *(contract)* A buy within {{route_coin.snipe_window}} of a coin's launch pays a snipe tax on top of the trade fee, starting at {{route_coin.snipe_start}} and falling evenly to nothing by the window's end, sent to the burn buffer (R4.6). The launch's own first buy pays none.

### 6.3 The curve and graduation

**coin.curve** *(contract)* A coin trades against UNB on a constant-product curve with virtual reserves, built from Clank's launch curve (`build.clank`). {{route_coin.curve_share}} of supply is sold on the curve and the rest held back for graduation; the virtual UNB reserve is {{route_coin.virtual_unb}}; and each buy and sell pays {{route_coin.trade_fee}} of its UNB to the platform and names a deadline and the least it accepts. The price rises with what is bought, so the earliest buyers pay least. A sale never pays out more than the curve's real reserve.

**coin.graduate** *(contract)* When a coin's curve sells out, anyone may graduate it: the UNB the curve raised and the held-back coins seed a full-range pool of the coin against UNB in Arc's v4 PoolManager (`arc.v4-poolmanager`), and the position goes to a locker that can never withdraw, approve or transfer it, as Clank's permanent lock does. Anyone may collect the position's trading fees, which go to the coin's staked, checked holders. Whether graduation stays is open (`open.graduation`).

**arc.v4-poolmanager** *(contract)* A graduated coin's pool lives in Arc's deployed Uniswap v4 PoolManager, whose address comes from the operator's environment, never a repo. A vendored PoolManager builds only for tests and private devnets.

**coin.no-expiry** *(contract)* A coin has no deadline: its curve stays open until it sells out and graduates, nothing stops it trading, and nothing refunds it at a date. A holder exits by selling into the curve. No owner or admin can take a coin's reserves.

### 6.4 Staking and checks

**coin.stake** *(contract)* A holder stakes coins in the coin's staking contract to earn: staked coins earn from the next epoch close, and coins held unstaked earn nothing. The staker names its exit delay when it stakes (`rank.exit-delay`): unstaking takes that long, earning nothing, before the coins return, and a client names {{route_coin.unstake_delay}} by default. A paid fetch buys and stakes the entry's coin for its payer (`coin.fetch-buys`, `coin.fetch-stakes`); beyond that, a node buys, stakes or sells a coin only when its owner asks.

**coin.check** *(contract)* A holder's staked coins earn only once its wallet has checked the entry: it paid the entry's listed price for a passed line another identity served, or its own live listing of the entry served a claimed passed line another identity paid. Only a counting line (R4.33) checks. The check is recorded once per wallet and entry and never lapses (`decide.coins-keep-91`).

**bond.none** *(contract)* There is no entry bond and no withholding: claims are paid whole in USDC, listing needs no bond, and the only stake is route coins staked by their holders (`coin.stake`).

**fraud.none** *(contract)* There are no fraud proofs: no fraud court, backing forfeit, juror vote or marks, and nothing can forfeit stake. A holder's only risk is the route's coin losing its price and its calls. Whether a proof should end a listing is open (`open.coin-fraud`).

### 6.5 What a fetch pays

**coin.fetch-pays** *(contract)* A fetch pays the stake that was there before it, then buys with the rest. Every coin of the fixed supply earns the same part of the route's share of a claimed, passed detail line (R4.1). Staked, checked coins that were staked before this epoch are paid their part in USDC. The part of every other coin (unsold on the curve, held unstaked, or staked too recently to earn) buys the coin for the payer (`coin.fetch-buys`), and those coins are staked for it (`coin.fetch-stakes`). There is no lister cut: the lister earns as a staker of its own coin. A payer is not paid by its own fetch, since stake earns from the epoch after it is staked.

**coin.fetch-buys** *(contract)* A claimed, passed detail line buys the entry's coin for its payer: the route's part of the fee, less what `coin.fetch-pays` pays earlier stake in USDC, is swapped from USDC to UNB and buys on the coin's curve, or in its pool once graduated, in the same transaction. The payer never handles UNB. An entry with no coin, or a part too small to buy, is paid as `coin.split` says.

**coin.fetch-stakes** *(both)* The coins a fetch buys are staked for the payer in the same call, with the exit delay the payer's client names ({{route_coin.unstake_delay}} by default). The payer has just seen the route work, so its stake counts at once (`coin.check`), and it stops counting the moment the payer's own call on the entry fails (`rank.counted-stake`).
*Why a peer follows it:* a client that stakes what its fetch bought makes its owner a verifier of a route the owner uses: the stake lifts the rank of a route it relies on, and it can leave after the delay it chose. A client that leaves the coins unstaked only gives that up for itself.

**coin.split** *(contract)* Of each claimed detail line, the route's share ({{fees.contributor}}) is the holders' part, and it divides as `coin.fetch-pays` says: staked, checked coins staked before this epoch are paid their part of the fixed supply in USDC through a running sum (`coin.holders-share`), and the part of every other coin buys the coin for the payer (`coin.fetch-buys`). Nothing is taken out of it: not for listing, not for being the credited contributor (R2.18), and not for the platform, which takes no share of a detail fee at all. A wallet earns from a route only what its own stake earns. If the entry has no coin, or the part is too small to buy, the credited contributor is paid it, so the units are not stranded. The website's share and the burn stay as R4.1 sets them.

**coin.holders-share** *(contract)* Of each line's holders' part (`coin.split`), each staked, checked coin staked before this epoch is paid its part of the fixed supply in USDC, through one running sum, and the part of every other coin buys the coin for the payer (`coin.fetch-pays`). Nothing is set aside for the lister: an unstaked holder earns nothing, whoever it is, and a dust stake earns only its own size.

**coin.claims** *(contract)* Holders' earnings are USDC claims of their wallets, taken against the epoch's Merkle root whenever the holder chooses; the contract never loops over holders.

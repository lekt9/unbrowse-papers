## 6. Route coins, curves and pay-then-buy settlement

*Informative:* Giving every byte-exact entry its own fixed-supply coin traded against UNB solves two problems with one primitive: early builders and bounty sponsors get upside for discovering routes first by sitting at the bottom of the bonding curve, while paying callers automatically become staked verifiers whose working calls sustain the route's rank and whose failing calls let better replacements overtake it (`decide.route-coins-only`).

### 6.1 One deterministic coin per entry

**coin.per-entry** *(contract)* Each content-addressed entry `c` has at most one route coin, deployed as a minimal proxy clone of a shared ERC-20 implementation (`build.oz-erc20`) at `CREATE2(factory, salt = c)` with a fixed supply of {{route_coin.supply:n}} coins. Because address derivation is deterministic on `c`, an exact copy of an existing recipe maps to the same entry and can never deploy a rival coin, and zero on-chain state exists for an entry until its coin launches.

**build.oz-erc20** *(contract)* Every route coin clones OpenZeppelin's standard `ERC20` implementation: the entire {{route_coin.supply:n}} supply mints once into the bonding curve at launch, with zero owner, admin, mint, burn, pause or transfer-hook functions.

**build.clank** *(contract)* Bonding-curve math and launch snipe taxes adapt Clank's open EVM launch contracts with both audit findings resolved (`CL-02` removing owner fee fallback on failed launches, and `CL-03` enforcing explicit trade deadlines and slippage minimums) and all owner roles stripped, preserving upstream SPDX licences (`open.licences`).

**arc.unb** *(contract)* UNB is the live base token on Arc mainnet, reached by Settlement and route-coin contracts via the `V4UnbPool` adapter connected to UNB's existing public liquidity pool. Every route coin prices against UNB, and epoch fee burns swap through that pool.

### 6.2 Atomic first-buy launch and anti-snipe protection

**coin.launch** *(contract)* Publishing a route listing deploys no contract and grants zero free coins. An entry's coin launches in a single atomic transaction (gas paid by the launcher) that deploys the ERC-20 clone, initialises its curve (`coin.curve`), and executes an opening purchase funded either by a releasing bounty (`coin.bounty-launch`) or by the entry's credited contributor (R2.18).

**decide.dev-buy-default-on** *(client)* A lister's node launches its entry's coin with a first buy by default, once the entry is first credited on chain (its first claim, R2.18), since only a credited contributor can launch (`coin.launch`). The buy is sized at {{route_coin.dev_buy_share}} of the wallet's UNB at that moment; a wallet holding no UNB then launches nothing. The owner can change the share or turn the buy off. A peer follows it because a lister that buys first sits at the bottom of its own curve and has stake behind its route from the first fetch; a client that skips it harms nobody but its owner.

**coin.snipe-tax** *(contract)* To prevent automated bots from capturing the bottom of a freshly opened curve in its opening blocks, buys executed within {{route_coin.snipe_window}} of launch pay an extra surcharge on top of the curve fee, decaying linearly from {{route_coin.snipe_start}} at launch to zero at window end, and burned at once as UNB with no swap (R9.29), since the burn buffer of R4.6 holds USDC. The atomic opening purchase inside `coin.launch` is exempt.

### 6.3 Constant-product curve and non-expiry

**coin.curve** *(contract)* Each launched coin trades against UNB on an ownerless constant-product bonding curve with virtual reserves (`build.clank`): {{route_coin.curve_share}} of the fixed supply is offered on the curve, with nothing held back, anchored by a virtual reserve of {{route_coin.virtual_unb}}. Every buy and sell specifies an execution deadline and minimum output, and pays {{route_coin.trade_fee}} of its UNB notional to the platform. Price rises monotonically with cumulative net purchases, rewarding earliest backers, while redemptions never exceed actual UNB reserves held by the curve.

**decide.no-graduation** *(contract)* A route coin does not graduate: its curve is the permanent market. No supply is held back, there is no coin pool and no pool fee, and a buy can never exhaust the curve, since the price rises without bound toward the last coin. Graduation came with the launcher design the coins were modelled on; its reason was to settle money stuck in a curve that never filled, which no longer applies with no expiry and no refunds (`coin.no-expiry`). The model holds without it: every invariant and scenario passes, and a replacement still overtakes a broken route on its sixth fetch.

**arc.v4-poolmanager** *(contract)* UNB's own public pool lives in Arc's Uniswap v4 `PoolManager`, reached through an adapter whose addresses come from deployment environment variables, never hardcoded repo constants. Route coins use no pool.

**coin.no-expiry** *(contract)* Route coins have no expiration date or forced-redemption deadline: curves remain open indefinitely, holders exit whenever they wish by selling into the curve, and no party can drain curve reserves.

### 6.4 Staking, counterparty verification and zero forfeiture

**coin.stake** *(contract)* Unstaked coins earn zero fees. Holders lock coins in the entry's staking contract to earn USDC starting from the next epoch close, specifying their chosen unstaking cooldown (`rank.exit-delay`, {{route_coin.unstake_delay}} client default), during which unstaked coins earn nothing before returning. Outside automatic stakes created by passed fetches (`coin.fetch-buys`, `coin.fetch-stakes`), nodes buy, stake or sell coins only on explicit owner instruction.

**coin.check** *(contract)* Staked coins earn USDC yield only after their wallet has **checked** (verified) the entry via a counting line (R4.33): either paying at least the listed price for a passed fetch served by a distinct identity, or serving a claimed passed fetch paid by a distinct identity through its own live listing. Verification is recorded once per `(wallet, entry)` pair and never expires (`decide.coins-keep-91`). A claim gives the staking contract {{claims.note_gas:n}} gas per line to record its checks and the caller's latest call.

**bond.none** *(contract)* There is no upfront listing bond and no payout withholding: USDC claims pay out whole, listing is free, and staked route coins (`coin.stake`) are the protocol's sole form of stake.

**fraud.none** *(contract)* There are no on-chain fraud proofs, dispute courts, juror votes, backer slashes or stake forfeitures; a holder's sole financial exposure is market price and call volume on the entry's coin (`open.coin-fraud` tracks whether cryptographic equivocation should delist an entry without slashing).

*Note (`decide.no-bond-no-slash-11nov`):* The absence of a bond and of slashing was tested against the model before the contracts were built. The only fault the chain can prove is a lister signing two bodies under one version, and that lister already earns nothing. A lister bond does not reach the harm users suffer (a lister that sells before a break commits no provable act) and rations listing by wealth; slashing on failure reports lets a rival take an honest route's bond or its stakers' coins for free; slashing staked coins takes from users whose fetch bought and staked the coin for them. So no function takes coins, UNB or USDC from a wallet except at that wallet's own call, a failure report changes only the reporter's own counted-stake flag, and no report or proof pays a reward. Lots are kept per exit delay, each unlocking after its own, and a stake made for a wallet never moves the unlock time of coins it already asked back, so nobody can lengthen another wallet's exit.

### 6.5 Pay-then-buy settlement on every passed fetch

**coin.fetch-pays** *(contract)* One symmetric rule governs how a passed detail line's {{fees.contributor}} route share divides between cash yield and curve purchases, eliminating any special lister royalty: every coin in the entry's fixed {{route_coin.supply:n}} supply holds an equal `1 / supply` claim on the route share. Coins staked *prior to the current epoch* by verified wallets (`coin.check`) receive their proportional share directly in USDC; the share attributable to every remaining coin (unsold on the curve, held unstaked, or staked during the current epoch) buys the entry's coin for the caller (`coin.fetch-buys`) and stakes it (`coin.fetch-stakes`). Because newly staked coins earn starting next epoch, a caller never pays itself on its own fetch, and the lister earns purely through its own staked coins.

**coin.fetch-buys** *(contract)* Inside the claim transaction for a passed counting line, the portion of the route share not paid out in USDC to prior verified stakers (`coin.fetch-pays`) swaps atomically from USDC to UNB through UNB's public pool and buys the entry's coin on its curve on the caller's behalf, without the caller ever holding UNB. Entries without a launched coin (or sub-unit dust remainders) credit directly to the credited contributor under `coin.split`.

**coin.fetch-stakes** *(both)* Coins purchased by `coin.fetch-buys` lock immediately in the entry's staking contract for the caller under its client-specified exit delay ({{route_coin.unstake_delay}} default). Because the caller just passed a counterparty fetch (`coin.check`), those coins enter counted collateral `Q` immediately and drop out of `Q` if a later paid call by that caller fails (`rank.counted-stake`). If the caller already holds the most lots the staking contract keeps for one wallet, none of them at its exit delay, the coins are sent to it unstaked and count in no rank until it stakes them.
*Why a peer follows it:* Auto-staking fetched coins boosts the ranking stability of a route the caller's own agent uses and earns future USDC fees, while remaining withdrawable after the caller's chosen cooldown.

**coin.split** *(contract)* The entire {{fees.contributor}} route share of a settled detail line belongs to the entry's coin economy (`the holders' part`), with zero deduction for listing credit (R2.18) and zero platform cut ({{fees.platform}}). Prior verified stakers accrue USDC via `coin.holders-share` and the complement buys staked coins for the caller via `coin.fetch-buys` (falling back to paying the credited lister in USDC only when no coin exists yet or the buy slice rounds to zero, preventing stranded funds). Website ({{fees.website}}) and burn ({{fees.burn}}) shares settle per R4.1.

**coin.holders-share** *(contract)* Each coin staked before the current epoch by a verified wallet accrues `1 / supply` of the route share in USDC via a single `O(1)` global accumulator (`coin.fetch-pays`), ensuring a tiny dust stake earns strictly its tiny fraction of total supply rather than capturing the whole pot when few coins are staked.

**coin.claims** *(contract)* Accrued staker USDC balances settle via wallet-initiated claims against a running sum kept per coin, whenever the holder chooses, so the contract never loops over holders. Nothing vests: a claim pays what is owed at once (`decide.no-claims-vest`), since the hold existed so a fraud forfeit could reach claims and there is no forfeit and no bond.

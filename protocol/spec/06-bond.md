## 6. The entry bond and forfeit

*Terms.* A wallet's **bond** is exactly the UNB it has staked on routes in `RouteStakes`, counting stake still cooling off a route (R6.24): `S_a = Σ_r σ_{a,r}`. Every bond starts at zero. There is no bond price, no opening price, no floor and no join-rate rule (spec §85). Its **stake** on a route, `σ_{a,r}`, earns from that route's pool and backs it; a fraud proof takes the whole bond. To **verify** a route is to keep stake there and check it (R6.27). Product copy says "verify", not "stake to earn": verifiers are paid for checking, from route fees, never from issuance. (spec §74.3, §85)

| Symbol | Meaning |
|---|---|
| `S_a` | Wallet `a`'s bond, in UNB: its stake on every route, cooling stake included, `S_a = Σ_r σ_{a,r}`. It starts at zero. |
| `σ_{a,r}` | Stake wallet `a` has on route `r`, in UNB (R6.24). |
| `Σ_r` | Counted stake on route `r`: the stake of the wallets that verify it, past the warm-up (R6.27). |

### 6.1 One bond per wallet

**R6.1** A wallet that lists routes or skills has {{bond.per_wallet:n}} refundable entry bond, which starts at zero (R6.8). It covers every node under the wallet, every entry they list and the serving of those entries. A wallet that only calls routes, and a website receiving its share or execute price, bond nothing. A host or seeder that serves only other wallets' entries needs no bond (R7.3). *(contract)* (spec §33.2, §38.3, §51.1 item 4, §85; whitepaper §9)

**R6.2** The bond is a number of UNB, held in the Settlement contract's `RouteStakes` keyed by the wallet's ERC-8004 `agentId`. No rule converts it to or from dollars, and no rule reads a price feed or a time-weighted price for it. Nothing is scaled after a price fall. *(contract)* (spec §48.1, superseding §47.3; R0.6)

**R6.3** Per-route listing and holding pledges do not exist. A wallet's one bond is its stake across routes (R6.24) and stands behind all its entries. It has no part that is not staked on a route. *(contract)* (spec §33.1, §33.4, §71, §85; `UnbPool.stake_bond_forfeit`)

### 6.2 Filling the bond

**R6.8** Listing needs no bond, and every bond starts at zero. A wallet's bond fills only as stake on routes, from:
- (a) the builder's part of a released bounty stake, staked on the route the bounty was for (R8.10);
- (b) {{bond.withheld_share}} of each USDC claim of a wallet that lists, withheld, swapped for UNB in the epoch's batch (R4.6) and staked on the routes the claim's lines came from, in proportion to what each route's lines paid (R6.9);
- (c) top-ups the wallet stakes on routes it names (R6.23).

There is no delegation (spec §89): UNB enters a bond only by these three paths.

Withholding has no target, so it never stops: there is no price to fill to. The wallet MAY take stake back at any time under R6.24. *(contract)* (spec §38.3, §50.1, §71, §80 item C, §85; whitepaper §9)

**R6.9** For each claim `c` of a wallet that lists, the withheld part is `w = ⌊s·c⌋`, where `s` = {{bond.withheld_share}}, and `c − w` is paid out. Paid plus withheld equals the claim, and the wallet is paid at least `c − ⌊s·c⌋`, whatever happens to a swap. `w` joins the burn buffer and is swapped once an epoch with the burn (R4.6). The UNB a batch buys for withheld parts is added to the wallets' stake on the claims' routes (R6.8), pro rata to the USDC each part withheld, through one running sum per batch, as R6.26 pays a pool, so no batch loops over wallets. Stake lands at the batch that swaps it, not at the claim, and counts from the epoch close after it (R6.27). Until it is swapped, the withheld USDC is forfeited by a fraud proof like a vesting claim (R6.16). The stake is the wallet's, and returns to it only by unstaking (R6.24). Over any run of claims, a bond that starts at zero holds exactly the UNB its withheld parts bought. *(contract)* (whitepaper A18; spec §85, §92 item D9; `Unb.withhold_conserves`, `Unb.withhold_pays_at_least_half`, `Unb.withheld_never_exceeds_claimed`, `UnbPool.stake_withhold_conserves`, `UnbPool.stake_withhold_pays_half`, `UnbPool.stake_fill_is_halves`)

**R6.11** No role needs a bond: listing starts at zero stake (R6.8), and serving is paid only through the serving share (R7.6). A wallet has at stake only its bond, its unvested claims and its uncollected pool earnings; fraud by a wallet with no stake and nothing vesting has nothing to burn. The clause that a key-share seat needed the full bond (spec §50.1) lapsed with spec §51: there are no seats. *(contract)* (spec §38.3, §51.1 item 4, §85)

**R6.37** A new identity costs nothing and has no stake, so a fake one gets nothing that stake gets:
- it earns nothing from any route's pool, which pays only counted stake, pro rata (R6.26, R6.27);
- it backs no route and vouches for none, because backing is stake (R6.24);
- it earns only as an entry that served real paid lines, its entry share (R6.25), and paying its own entries loses money (§4.6, R6.28).

Splitting one wallet's stake across many identities earns no more from a pool than keeping it in one. No rule prices an identity, and none needs to: picks read no stake (R5.21), so more identities buy no traffic, and stake alone earns from pools and backs routes. *(contract, client)* (spec §85; `UnbPool.fresh_bond_zero`, `UnbPool.zero_stake_earns_nothing`, `UnbPool.split_stake_earns_no_more`, `UnbPool.split_many_earns_no_more`, `UnbPool.wash_pool_never_free`)

**R6.23** A top-up is the wallet's own `stakeOn` write (R6.24), sent by the wallet itself (spec §79), naming the route the UNB is staked on; the UNB for it MAY come from any address. Once staked, the UNB is the wallet's: it counts in `S_a` like any other stake, a fraud proof forfeits it with the rest of the bond (R6.16), and unstaking (R6.24) releases it to the wallet alone. The contract records no backer. A backer has no claim on the bond, on the wallet's claims or fees, on a pick or on any decision, and the contract pays a backer nothing. An arrangement between a backer and a wallet, such as a loan or a share of the wallet's USDC, is private: the protocol neither enforces nor reads it. *(contract)* (spec §60, §85)

*Informative.* Backed stake does what any stake does: it is the wallet's stake on the route it names, and earns from that route's pool for the wallet, never for the backer (R6.26). A backer bears the wallet's fraud risk for no protocol reward, so it has to judge the wallet by its record. There is no delegation (spec §89): a holder that wants pool earnings stakes on a route itself and checks it (R6.27). Stake buys no picks (R5.21). Because a top-up needs the wallet's signature, nobody can stake on another wallet's behalf unasked.

### 6.3 Vesting, unbonding and forfeit

**R6.14** Each claim, in USDC, is withdrawable {{claims.vest}} after it is made. Vested claims are never clawed back. A wallet that leaves unstakes its whole bond, which returns to it {{claims.unbond}} after it leaves (R6.24). `claims.unbond` MUST exceed `claims.vest`, so a fraud found late still finds the bond. *(contract)* (spec §33.2; whitepaper §9, A18; `Unb.vesting_conserves`, `Unb.forfeit_spares_vested`)

**R6.15** Provable fraud is one of: (a) two conflicting statements signed by the same key, such as two different bodies signed under one version; or (b) a skill (R2.14) whose body sends a request to a website's domain, proven from the body whose hash is its content identifier (spec §76.2 item 7). Anyone MAY submit a proof, under R6.16's commit and reveal. A body that contains a credential is not proven on chain: clients find it and take it down (R6.36). *(contract)* (spec §33.2, §76.2 item 7, §92 item D5; whitepaper §9, Annex D)

**R6.16** A fraud proof forfeits the wallet's whole bond `S_a`, its stake on every route and stake still cooling included, and every claim still vesting on every entry of the wallet; its entries stop being live and the proof stays on its identity. A submitter first commits `hash(proof, submitter, salt)`, with a random salt, and reveals the proof at least {{fraud.reveal_delay}} later (`fraud.reveal_delay`) and within {{claims.vest}} of committing; a commitment not revealed in that window is void. The submitter of the earliest commitment so revealed is paid, once no earlier commitment can still be revealed, in UNB {{fraud.reporter_share}} (`fraud.reporter_share`) of the wallet's bonded UNB. A revealed proof forfeits the wallet without a commitment, and then the share is burned too. The rest of the wallet's bond is burned. The forfeited USDC is swapped for UNB through the pool and burned; refunding the payers instead is the alternative, OPEN (owner). A proof takes no other wallet's stake (spec §92 item D3). *(contract)* (spec §33.2, §49.1, §73.1 item 6, §73.5 item 3, §92 item D3; whitepaper §9, A18; `Unb.forfeit_takes_recent`, `Unb.forfeit_spares_vested`, `UnbVerify.first_commit_wins`, `UnbVerify.uncommitted_share_burned`, `UnbVerify.reporter_from_own_bond`, `UnbVerify.fraud_burn_conserves`)

**R6.17** Only a fraud proof forfeits a bond or any part of it, and only the fraudster's own (R6.16). Wrong data, silence and overselling are handled by the pass rate (R5.16) and by taking dark entries off the ranking (R7.12). Whatever is forfeited is burned, except the reporter's share (R6.16). This rule is permanent (constitution; amended with R10.10 by spec §92 item D3, for steefpls). *(contract)* (spec §27.1, §38.4, §51.1 item 3, §73.1 item 6, §92 item D3; whitepaper §7; `UnbVerify.fraud_burn_conserves`)

**R6.32** Self-reporting never pays. The reporter's share (R6.16) comes only from the fraudster's own bond and is less than all of it, so a fraudster that proves its own fraud from another wallet loses at least `1 − ρ` of its bond, `ρ` = {{fraud.reporter_share}}, and every claim still vesting. *(contract)* (spec §73.1 item 9; `UnbVerify.self_report_loses`, `UnbVerify.reporter_from_own_bond`)

### 6.4 A moved identity

**R6.21** The Settlement contract records the owner of a wallet's identity token, `ownerOf(agentId)`, the first time the wallet posts bond, lists, pays or claims. It checks the owner on every bond, listing-root, claim and payout write. If the owner differs from the recorded one, the identity has moved and the wallet has left (R6.14):
- its entries stop being live;
- its bond, its stake on every route, unbonds over {{claims.unbond}} and returns to the recorded owner;
- its claims and bounty UNB still vesting vest to the recorded owner, and a fraud proof before they vest still forfeits them (R6.16);
- nothing of its record passes to the new owner: not its payer weight (R5.2). The new owner starts as a new wallet, with no stake.

Clients check the owner before ranking an entry. Changing the identity's agent wallet without a change of owner is key rotation and moves nothing. *(contract, client)* (spec §55.1 item 1)

*Informative.* An identity is an ERC-721 token (R1.14), so without this rule a wallet with stake and a good record could be sold, and with it the weight its record earned (R5.2). An owner can still let someone else run its nodes; that operator's fraud burns the owner's bond.

### 6.5 Stake on routes and the route pool

**R6.24** A wallet MAY stake UNB on any route, whether or not it has an entry there, with `stakeOn(route, amount)`: UNB it sends (a top-up, R6.23). Withheld claims and the builder's part of a bounty release are staked by the contract itself (R6.8). The wallet's bond is the sum, `S_a = Σ_r σ_{a,r}`. It takes stake back with `unstakeFrom(route, amount)`. Stake taken off a route cools for {{claims.unbond}}: it earns nothing, it is still part of the bond, so a fraud proof against the wallet still takes it (R6.16), and after it the UNB leaves the bond and is the wallet's to withdraw or stake again. Moves between routes therefore wait out the cooling. Leaving waits for {{claims.unbond}} (R6.14). Whether a listing wallet may take its stake below some amount while its entries are live is OPEN (owner). A fraud proof against the wallet forfeits its whole bond (R6.16) and sets every `σ_{a,r}` to zero. Both writes are sent by the wallet itself (spec §79). *(contract)* (spec §71.1 item 2, §73.1 items 2 and 7, §85; `UnbPool.forfeit_takes_route_stake`, `UnbPool.stake_bond_forfeit`)

**R6.25** For each claimed passed detail line, the contributor share `c` (R4.1) is split. `e = ⌊φ_e·c⌋`, with `φ_e` = {{route_pool.entry_share}}, is paid to the contributor credited for the entry that served the line (R2.18), and `c − e` is added to the pool of the line's route. If no counted stake is on the route when the line is claimed, the entry's wallet is paid all of `c`. A failed line is never claimed (R4.20). The other shares of R4.1 are unchanged. *(contract)* (spec §71.1 item 3; `UnbPool.pool_split_conserves`, `UnbPool.entry_share_at_least`, `UnbPool.no_stake_all_to_entry`)

**R6.26** A route's pool is paid to the counted stake on it, pro rata, through one running sum per route:
- at each claim, `acc_r ← acc_r + ⌊(c − e)·K / Σ_r⌋`, with `K` the contract's fixed-point scale;
- a wallet's pending pool earnings are `⌊σ_{a,r}·(acc_r − d_{a,r}) / K⌋`, with `d_{a,r}` checkpointed whenever its counted stake on the route changes.

Rounding dust stays in the pool, and the stakers together are never paid more than was pooled. Pool earnings are USDC claims of the wallet: they vest over {{claims.vest}} (R6.14), and a fraud proof forfeits them while they vest (R6.16). They become claims when the wallet collects them (`collectPool(route)`), and vest from then; uncollected earnings are forfeited with the bond too. They are not detail fees, so they count in no payer's record. *(contract)* (spec §71.1 item 4, §73.1 items 5 and 8; `UnbPool.pool_payouts_within_pool`, `UnbPool.acc_payouts_within_pool`)

**R6.27** A wallet's stake on a route counts in `Σ_r`, and earns, once the wallet has verified the route: either its live entry on the route has served a claimed counting line (R4.33) paid by another identity, or its wallet has paid a counting line (R4.33) to another identity's entry on the route (a *check*), and the line has been claimed (R6.29). A line an identity pays its own entry is neither a serve nor a check. A live entry is one that neither a fraud proof, a moved identity nor the wallet's leaving has ended (R6.16, R6.21, R6.14). Failed lines are never checks. Stake added to a route counts from the epoch close after both the stake and the check are on record; stake taken off stops counting at once. Once checked, stake does not lapse on a timer (`route_pool.check_every` retired by spec §91); ongoing checks on a working route come from frequent and recent users whose agents call the route and stake on it as a side effect of use (R6.35). *(contract)* (spec §71.1 item 5, §73.1 items 1 to 3, §73.5 items 2 and 7, §91, §92 item D7; `UnbVerify.unchecked_earns_nothing`, `UnbVerify.checked_counts_after_warmup`, `UnbVerify.warmup_earns_nothing`, `UnbVerify.self_paid_never_counts`, `UnbVerify.other_paid_serve_counts`, `UnbVerify.serving_counts_as_check`, `UnbVerify.verifiers_within_pool`)

**R6.28** What any wallet is paid on a line, as the entry that served and as a staker together, is at most the line's contributor share, so paying one's own route still loses money (§4.6). *(contract)* (spec §71; `UnbPool.line_pays_wallet_at_most_contrib`, `UnbPool.wash_pool_never_free`)

**R6.29** A payee could keep a verifier out by never claiming its check lines. So a payer MAY submit a passed detail line of its own, with its voucher and the line's proof, with `check`. That claims the line for its payees exactly as their own claim would (R3.22): the contract pays the line's full split (R4.1), the line is spent, and it counts as a check on the route (R6.27). The line counts only if it is a counting line (R4.33) paid to another identity's entry. A line paid from a wallet's deposit is that wallet's check. The check MAY come from a fresh payer wallet: `check` carries the staker's signature over the payer wallet, which links the two only when the check is submitted, so a server can't tell a verifier from any other payer when it serves. A check costs the checker the price and pays the route; what the checker gets back from it as a staker is under the price. *(contract)* (spec §73.1 item 4, §73.5 items 2 and 5, §92 items D7 and D8; `UnbVerify.check_never_free`, `UnbVerify.underpriced_check_never_counts`, `UnbVerify.self_paid_never_counts`)

*Informative.* Clients still pick by results (R5.17), and no pick reads stake (R5.21). Stake moves money only, and only in the contract, so a peer running any client version picks as before and the rule holds whether or not peers update. A check is an ordinary paid fetch that any client can make; peers that don't run verifier software just don't verify. Without the warm-up, a wallet could stake just before a large claim batch on a route, take part of its pool and leave. A quiet route's pool can't pay for checks, so outside stake stays off it and its builder keeps the whole contributor share: verifiers go where the fees are. In the model, checks keep §71's coverage, but their cost grows with usage, so they have to stay rare (spec §73.2). Settlement is redeployed.

**R6.35** A node MAY verify by use. With a positive `agent.auto_stake` ({{agent.auto_stake}} by default, which is off), it:
- stakes up to that much UNB across the routes its agent has paid for and passed, weighted by frecency (recent and frequent paid passed uses), and rebalances at each epoch close under R6.24 as usage shifts;
- submits its own unclaimed check lines with `check` (R6.29) so the check is recorded on chain;
- MAY let its agent pick routes to stake on and check once within the same budget, spending at most {{agent.check_budget}} an epoch on initial checks;
- shows the owner which routes it stakes on, and how much.

There are no scheduled refresh fetches (`route_pool.check_every` retired by spec §91): a check is a one-time side effect of active/passive use, and ongoing checks on a working route come from other frequent and recent users who use the route and stake on it because it works. *(client)* (spec §74.1, §91)

*Informative.* A wallet that turns this on backs the routes it relies on, and every vote costs a real payment. Its rebate from a pool stays under the price (R6.28), so fake use still loses money. A peer that doesn't run it loses only the pool share it could have earned.

### 6.6 Leaked credentials

**R6.36** A leaked credential is prevented, detected and taken down, by client rules. No contract proves a leak (spec §92 item D5).
- **Prevent.** A recipe carries placeholders, never secrets (R2.2). Before listing, the node runs the pinned detector on the exact bytes it will publish (R2.5) and refuses to list a recipe it flags.
- **Detect.** Every check is a paid fetch of the recipe (R6.27), so a node runs the same detector on what it fetches, and never uses or seeds a body it flags.
- **The detector.** A versioned, open set of credential patterns: known key formats, such as cloud, payment and code-host tokens, private keys and signed session tokens, plus a randomness threshold. Each pattern has a false-positive rate, measured and published before the client release pins the version, and documented example and test keys are excluded. A new version applies only to listings made after it. Liveness isn't tested, because testing a credential means using it: a format match above the threshold is a leak.
- **Take down.** A node that finds a leak drops the body, withdraws its provider records for it (R7.20) and publishes a signed notice naming the entry on the site's change topic (R7.28), so the site's owner and the leaker know to rotate the credential. A node that hears the notice runs the detector on the body itself before it acts.

*(client)* (spec §73.7, §92 item D5)

*Informative.* Why a node follows R6.36. The detector reads bytes the node already holds, and a flagged body would send someone else's credential from the node's own machine. A deliberate leak earns nothing a working recipe doesn't, so the rule mostly catches accidents, and with bonds starting at zero (spec §85) an on-chain penalty would have been small. The contract still pays lines on a leaked entry until its contributor delists it or clients stop fetching it.

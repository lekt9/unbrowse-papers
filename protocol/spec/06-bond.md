## 6. The entry bond, capacity and forfeit

*Terms.* A wallet's **bond** is exactly the UNB it has staked on routes in `RouteStakes`, counting stake still cooling off a route (R6.24): `S_a = Σ_r σ_{a,r}`. Every bond starts at zero. There is no bond price, no opening price, no floor and no join-rate rule (spec §85). Its **stake** on a route, `σ_{a,r}`, earns from that route's pool and backs it; a fraud proof takes the whole bond. To **verify** a route is to keep stake there and check it (R6.27). Product copy says "verify", not "stake to earn": verifiers are paid for checking, from route fees, never from issuance. (spec §74.3, §85)

| Symbol | Meaning |
|---|---|
| `S_a` | Wallet `a`'s bond, in UNB: its stake on every route, cooling stake included, `S_a = Σ_r σ_{a,r}`. It starts at zero. |
| `σ_{a,r}` | Stake wallet `a` has on route `r`, in UNB (R6.24). |
| `Σ_r` | Counted stake on route `r`: the stake of the wallets that verify it, past the warm-up (R6.27). |
| `K_a` | Wallet `a`'s capacity: detail fees a day its entries may take, in USDC. |
| `V_a` | Wallet `a`'s clean fees (R6.12). |

### 6.1 One bond per wallet

**R6.1** A wallet that lists routes or skills has {{bond.per_wallet:n}} refundable entry bond, which starts at zero (R6.8). It covers every agent key and node under the wallet, every entry they list and the serving of those entries. A wallet that only calls routes, and a website receiving its share or execute price, bond nothing. A host or seeder that serves only other wallets' entries needs no bond (R7.3). *(contract)* (spec §33.2, §38.3, §51.1 item 4, §85; whitepaper §9)

**R6.2** The bond is a number of UNB, held in the Settlement contract's `RouteStakes` keyed by the wallet's ERC-8004 `agentId`. No rule converts it to or from dollars, and no rule reads a price feed or a time-weighted price for it. Nothing is scaled after a price fall. *(contract)* (spec §48.1, superseding §47.3; R0.6)

**R6.3** Per-route listing and holding pledges do not exist. A wallet's one bond is its stake across routes (R6.24) and stands behind all its entries. It has no part that is not staked on a route. *(contract)* (spec §33.1, §33.4, §71, §85; `UnbPool.stake_bond_forfeit`)

### 6.2 The price rule (retired)

**R6.4** Retired (owner, 2 November 2026; spec §85): the bond price `B_t`, its opening price (`bond.open`), its floor (`bond.floor`), the join-rate rule with its reaction parameter (`bond.alpha`), daily fall limit (`bond.max_daily_fall`), join window (`bond.join_window`) and minimum mean joins (`bond.min_mean_joins`). There is no bond price. `UnbLaunch.bondNext_mono`, `UnbLaunch.closePrice_ge_floor`, `UnbLaunch.closePrice_fall_le`, `UnbLaunch.bondNext_fall_le_alpha` and `UnbLaunch.closePrice_eq_formula` are kept as history.

**R6.5** Retired (owner, 2 November 2026; spec §85): the price a join paid within an epoch. Nothing is paid to join. `UnbLaunch.joinPrice_ge_floor`, `UnbLaunch.joinPrice_ge_open`, `UnbLaunch.joinPrice_mono_joins` and `UnbLaunch.joinPrice_mono_frauds` are kept as history.

**R6.6** Retired (owner, 2 November 2026; spec §85): each fraud proof counted as `bond.fraud_weight` joins in the join pressure. A fraud proof still forfeits the fraudster's bond (R6.16). `Unb.fraud_raises_pressure` and `UnbLaunch.closePrice_mono_frauds` are kept as history.

**R6.7** Retired (owner, 2 November 2026; spec §85): the integer computation of the price rule.

**R6.20** Retired (owner, 2 November 2026; spec §85): whether to re-size the opening price and floor (`bond.resize`). The bond has no size to set.

### 6.3 Filling the bond

**R6.8** Listing needs no bond, and every bond starts at zero. A wallet's bond fills only as stake on routes, from:
- (a) the builder's part of a released bounty stake, staked on the route the bounty was for (R8.10);
- (b) {{bond.withheld_share}} of each USDC claim of a wallet that lists, withheld, swapped for UNB through the pool and staked on the routes the claim's lines came from, in proportion to what each route's lines paid (R6.9);
- (c) top-ups the wallet stakes on routes it names (R6.23).

There is no delegation (spec §89): UNB enters a bond only by these three paths.

Withholding has no target, so it never stops: there is no price to fill to. The wallet MAY take stake back at any time under R6.24. *(contract)* (spec §38.3, §50.1, §71, §80 item C, §85; whitepaper §9)

**R6.9** For each claim `c` of a wallet that lists, the withheld part is `w = ⌊s·c⌋`, where `s` = {{bond.withheld_share}}, and `c − w` is paid out. Paid plus withheld equals the claim, and the wallet is paid at least `c − ⌊s·c⌋`. The UNB that `w` buys at the swap's quote is added to the wallet's stake on the claim's routes (R6.8) and counts from the next epoch close, like any stake added (R6.27). It is the wallet's, and returns to it only by unstaking (R6.24). Over any run of claims, a bond that starts at zero holds exactly the withheld parts. *(contract)* (whitepaper A18; spec §85; `Unb.withhold_conserves`, `Unb.withhold_pays_at_least_half`, `Unb.withheld_never_exceeds_claimed`, `UnbPool.stake_withhold_conserves`, `UnbPool.stake_withhold_pays_half`, `UnbPool.stake_fill_is_halves`)

**R6.10** Retired (owner, 2 November 2026; spec §85): a wallet's join epoch, join price and base price `B_a`, the lowest bond price since it joined, which withholding filled to (spec §58). With no price there is nothing to fill to. `UnbPool.wave_never_raises_base`, `UnbPool.fall_lowers_fill`, `Unb.withhold_within_shortfall`, `Unb.fill_closed_form` and `Unb.zero_start_reaches_requirement` are kept as history.

**R6.11** No role needs a bond: listing starts at zero stake (R6.8), and serving is paid only through the serving share (R7.6). A wallet has at stake only its bond, its unvested claims and its uncollected pool earnings; fraud by a wallet with no stake and nothing vesting has nothing to burn. The clause that a key-share seat needed the full bond (spec §50.1) lapsed with spec §51: there are no seats. *(contract)* (spec §38.3, §51.1 item 4, §85)

**R6.37** A new identity costs nothing and has no stake, so a fake one gets nothing that stake gets:
- it earns nothing from any route's pool, which pays only counted stake, pro rata (R6.26, R6.27);
- it backs no route and vouches for none, because backing is stake (R6.24);
- it puts no backer at risk: an equivocation takes backers' stake only up to {{fraud.backing_cap}} times the fraudster's own forfeited bond, which for a fake identity is zero (R6.31);
- it has no juror vote (R6.34);
- it earns only as an entry that served real paid lines, its entry share (R6.25), within its capacity (R6.12), and paying its own entries loses money (§4.7, R6.28).

Splitting one wallet's stake across many identities earns no more from a pool than keeping it in one. No rule prices an identity, and none needs to: picks read no stake (R5.21), so more identities buy no traffic, and stake alone earns from pools and backs routes. *(contract, client)* (spec §85; `UnbPool.fresh_bond_zero`, `UnbPool.zero_stake_earns_nothing`, `UnbPool.split_stake_earns_no_more`, `UnbPool.split_many_earns_no_more`, `UnbVerify.zero_bond_burns_no_backer`, `UnbPool.wash_pool_never_free`)

*Informative.* The retired join-rate rule (R6.4 to R6.10) priced a wave of new identities by raising what each had to fill from its earnings. It never cost anything up front either: listing has started at zero since spec §38.3. What a fake identity could still take, exploration picks within the free-failure cap (R3.4) and an entry share on real paid use, it could take under the priced bond too.

**R6.22** Retired by spec §71 (31 October 2026): the bond target `T_a`, which grew with a wallet's share of clean fees (spec §57 to §59). Withholding then filled only to the base price, itself retired by spec §85 (R6.10); stake earns from route pools instead (R6.24 to R6.27). `formal/UnbShare.lean` keeps its theorems as history.

**R6.23** A top-up is the wallet's own `stakeOn` write (R6.24), sent by the wallet itself (spec §79), naming the route the UNB is staked on; the UNB for it MAY come from any address. Once staked, the UNB is the wallet's: it counts in `S_a` like any other stake, a fraud proof forfeits it with the rest of the bond (R6.16), and unstaking (R6.24) releases it to the wallet alone. The contract records no backer. A backer has no claim on the bond, on the wallet's claims or fees, on a pick, on capacity or on any decision, and the contract pays a backer nothing. An arrangement between a backer and a wallet, such as a loan or a share of the wallet's USDC, is private: the protocol neither enforces nor reads it. *(contract)* (spec §60, §85; `UnbShare.backer_part_forfeited`, `Unb.capacity_ignores_stake`)

*Informative.* Backed stake does what any stake does: it is the wallet's stake on the route it names, and earns from that route's pool for the wallet, never for the backer (R6.26). A backer bears the wallet's fraud risk for no protocol reward, so it has to judge the wallet by its record. There is no delegation (spec §89): a holder that wants pool earnings stakes on a route itself and checks it (R6.27). Stake buys no picks (R5.21). Because a top-up needs the wallet's signature, nobody can stake on another wallet's behalf unasked.

### 6.4 Capacity

**R6.12** A wallet's entries take paid detail fees up to `K_a = K_0 + γ·V_a` a day, with `K_0` = {{capacity.base}} and `γ` = {{capacity.clean_share}}. `V_a` is the wallet's clean fees to date, counted as the contributor share `c` of the lines its entries served, whatever R6.25 pools: fees from payers that an audit cannot link to the wallet, on lines that passed, counted when they are claimed. A line drops out if it is forfeited by a fraud proof (R6.16) or its payer is later found linked; vesting (R6.14) still holds what the wallet can withdraw. Capacity is per wallet across all its entries. Over the cap, clients skip the wallet's entries for paid picks until the next epoch and pick the next candidate; the entries stay listed. *(client)* (spec §33.2, §48.1, §63; whitepaper A8, A18; `Unb.capacity_monotone`)

**R6.13** Capacity reads no price and no stake: a larger bond buys no capacity, and splitting into many wallets buys no more capacity per bond. What counts as an audit that links payers (KYC, an attestation or link analysis), whether the Settlement contract also refuses claims above capacity, and whether capacity stays now that stake earns from route pools (spec §71.3), are OPEN (owner). (spec §33.2, §33.5, §48.1; `Unb.capacity_ignores_stake`)

### 6.5 Vesting, unbonding and forfeit

**R6.14** Each claim, in USDC, is withdrawable {{claims.vest}} after it is made. Vested claims are never clawed back. A wallet that leaves unstakes its whole bond, which returns to it {{claims.unbond}} after it leaves (R6.24). `claims.unbond` MUST exceed `claims.vest`, so a fraud found late still finds the bond. *(contract)* (spec §33.2; whitepaper §9, A18; `Unb.vesting_conserves`, `Unb.forfeit_spares_vested`)

**R6.15** Provable fraud is one of: (a) two conflicting statements signed by the same key, such as two different bodies signed under one version; (b) a published body that contains a credential: a zero-knowledge proof that the body whose hash is the entry's content identifier (R2.5) matches pattern `k` of the pinned detector's version `v` (R6.36). A verifier contract for the chosen proof system (`fraud.proof_system`) checks the proof. Its public inputs are the content identifier, `k` and `v`; the body stays private and nothing of the credential is revealed. Anyone MAY submit a proof, under R6.16's commit and reveal. An accidental credential leak is fraud, so a node MUST run the detector on a body before publishing it (R6.36). Or (c): a skill (R2.14) whose body sends a request to a website's domain, proven from the body whose hash is its content identifier, which forfeits the author's bond as (b) does (spec §76.2 item 7). A domain witness's false answer is no kind of fraud here: a re-check overturns it and takes only the answer deposit it posted, which `Domains` holds apart from its bond (R4.15 item 5). *(contract)* (spec §33.2, §73.7 items 3 and 4, §76.2 item 7; whitepaper §9, Annex D)

**R6.16** A fraud proof forfeits the wallet's whole bond `S_a`, its stake on every route and stake still cooling included, and every claim still vesting on every entry of the wallet; its entries stop being live and the proof stays on its identity. A submitter first commits `hash(proof, submitter, salt)`, with a random salt, and reveals the proof at least {{fraud.reveal_delay}} later (`fraud.reveal_delay`) and within {{claims.vest}} of committing; a commitment not revealed in that window is void. The submitter of the earliest commitment so revealed is paid, once no earlier commitment can still be revealed, in UNB {{fraud.reporter_share}} (`fraud.reporter_share`) of the wallet's bonded UNB. The share is never taken on the backers' stake (R6.31). A revealed proof forfeits the wallet without a commitment, and then the share is burned too. The rest of the wallet's bond is burned, and no submitter is exempt from R6.31. The forfeited USDC is swapped for UNB through the pool and burned; refunding the payers instead is the alternative, OPEN (owner). An equivocation also forfeits the stake that backed the fraudulent entry (R6.31). *(contract)* (spec §33.2, §49.1, §73.1 item 6, §73.5 item 3; whitepaper §9, A18; `Unb.forfeit_takes_recent`, `Unb.forfeit_spares_vested`, `UnbVerify.first_commit_wins`, `UnbVerify.uncommitted_share_burned`, `UnbVerify.reporter_from_own_bond`, `UnbVerify.fraud_burn_conserves`)

**R6.17** Only a fraud proof forfeits a bond or any part of it: the fraudster's bond (R6.16) and the stake that backed its entry (R6.31). A vote may only release what a proof froze (R6.34), and never forfeits or marks anyone. Wrong data, silence and overselling are handled by reports (R5.4) and by taking dark entries off the ranking (R7.12). Whatever is forfeited is burned, except the reporter's share of the fraudster's own bond (R6.16). This rule is permanent (constitution). *(contract)* (spec §27.1, §38.4, §51.1 item 3, §73.1 item 6, §73.5 item 6; whitepaper §7; `UnbVerify.fraud_burn_conserves`, `UnbVerify.vote_never_convicts`)

### 6.6 Relayed writes (removed)

**R6.18** Removed (owner, 2 November 2026; spec §79). Bond writes and claim batches were relayable under R1.7 for gas plus a margin. There is no relayer: the sender of a write pays its own gas in USDC (spec §76). `Unb.write_fee_covers_gas` and `Unb.relayer_margin` are kept as history.

**R6.19** Removed (owner, 2 November 2026; spec §79). It paid a claim batch's write fees out of its payout, so a wallet with an empty deposit could claim through a relayer. There is no relayer and no write fee; a payee with no gas is paid by the payer's backstop claim (R3.22). `Unb.fee_from_payout_conserves` is kept as history.

### 6.7 A moved identity

**R6.21** The Settlement contract records the owner of a wallet's identity token, `ownerOf(agentId)`, the first time the wallet posts bond, lists, pays or claims. It checks the owner on every bond, listing-root, claim and payout write. If the owner differs from the recorded one, the identity has moved and the wallet has left (R6.14):
- its entries stop being live;
- its bond, its stake on every route, unbonds over {{claims.unbond}} and returns to the recorded owner;
- its claims and bounty UNB still vesting vest to the recorded owner, and a fraud proof before they vest still forfeits them (R6.16);
- nothing of its record passes to the new owner: not its clean fees `V_a` or the capacity above `K_0` they bought (R6.12), its paid and failed line counts (R4.20), its payer weight (R5.2) or its record of reports and declines on bounties (R8.28). The new owner starts as a new wallet, with no stake.

Clients check the owner before ranking an entry. Changing the identity's agent wallet without a change of owner is key rotation and moves nothing. *(contract, client)* (spec §55.1 item 1)

*Informative.* An identity is an ERC-721 token (R1.14), so without this rule a wallet with stake and a good record could be sold, and with it the capacity and juror standing its record earned (R6.12, R6.34). An owner can still let someone else run its nodes; that operator's fraud burns the owner's bond.

### 6.8 Stake on routes and the route pool

**R6.24** A wallet MAY stake UNB on any route, whether or not it has an entry there, with `stakeOn(route, amount)`: UNB it sends (a top-up, R6.23). Withheld claims and the builder's part of a bounty release are staked by the contract itself (R6.8). The wallet's bond is the sum, `S_a = Σ_r σ_{a,r}`. It takes stake back with `unstakeFrom(route, amount)`. Stake taken off a route cools for {{claims.unbond}}: it earns nothing, it is still part of the bond, a fraud on that route committed while the stake was there still reaches it (R6.31), and after it the UNB leaves the bond and is the wallet's to withdraw or stake again. Moves between routes therefore wait out the cooling. Leaving waits for {{claims.unbond}} (R6.14). Whether a listing wallet may take its stake below some amount while its entries are live is OPEN (owner). A fraud proof against the wallet forfeits its whole bond (R6.16) and sets every `σ_{a,r}` to zero. Both writes are sent by the wallet itself (spec §79). *(contract)* (spec §71.1 item 2, §73.1 items 2 and 7, §73.5 item 7, §85; `UnbPool.forfeit_takes_route_stake`, `UnbPool.stake_bond_forfeit`, `UnbVerify.backing_loss_bounded`)

**R6.25** For each claimed detail line that pays, a passed line or a failed one beyond the free-failure cap (R4.22), the contributor share `c` (R4.1) is split. `e = ⌊φ_e·c⌋`, with `φ_e` = {{route_pool.entry_share}}, is paid to the contributor credited for the entry that served the line (R2.18), and `c − e` is added to the pool of the line's route. If no counted stake is on the route when the line is claimed, the entry's wallet is paid all of `c`. A failed line within the free-failure cap pays neither (R4.22). The other shares of R4.1 are unchanged. *(contract)* (spec §71.1 item 3; `UnbPool.pool_split_conserves`, `UnbPool.entry_share_at_least`, `UnbPool.no_stake_all_to_entry`)

**R6.26** A route's pool is paid to the counted weight on it, pro rata, through one running sum per route. Each stake carries a weight `ω_{a,r}` fixed when it is staked (R6.38); counted weight `Ω_r` is the weight of the counted stake (R6.27).
- at each claim, `acc_r ← acc_r + ⌊(c − e)·K / Ω_r⌋`, with `K` the contract's fixed-point scale;
- a wallet's pending pool earnings are `⌊ω_{a,r}·(acc_r − d_{a,r}) / K⌋`, with `d_{a,r}` checkpointed whenever its counted weight on the route changes.

Rounding dust stays in the pool, and the stakers together are never paid more than was pooled. Pool earnings are USDC claims of the wallet: they vest over {{claims.vest}} (R6.14), and a fraud proof forfeits them while they vest (R6.16). They become claims when the wallet collects them (`collectPool(route)`), and vest from then; uncollected earnings are forfeited with the bond too. While the wallet is marked, all of it is burned instead (R6.33). They are not detail fees, so they count neither toward capacity (R6.12) nor in any payer's record. *(contract)* (spec §71.1 item 4, §73.1 items 5 and 8; `UnbPool.pool_payouts_within_pool`, `UnbPool.acc_payouts_within_pool`, `UnbVerify.collect_conserves`)


**R6.38** Early stake weighs more. Each route keeps `U_r`, the sum of the prices of the claimed counting lines (R4.33) on it, in USDC's smallest unit.
- **Every stake.** `a` UNB staked on route `r`, whether a top-up (R6.23), the withheld part of a claim (R6.9), the builder's part of a released bounty (R8.10) or the poster's stake left by a release (R8.27), gets weight `ω = a · m(U_r) / B`, read when it is staked. Here `B = 10000`, `m(U) = B + (M − B) · h(U) / B` and `M` is {{route_pool.early_multiplier:n}} × `B`.
- **The fade.** `h` halves every `H` = {{route_pool.early_halflife}} of the route's paid use, interpolated between halvings: `h(U) = (B >> k) · (2H − ρ) / (2H)`, with `k = ⌊U / H⌋` and `ρ = U mod H`, and `h = 0` once `k ≥ 64`.
- **Unstaking.** Unstaking `x` of a stake `σ` removes `⌊ω · x / σ⌋` of its weight. A fraud proof sets both to zero. UNB staked again is weighed at the route's paid use then, which is never more.
- **Only the pool reads weight.** The bond, backing caps, the reporter's share, the juror test, the warm-up and picks read UNB.

*(contract)* (spec §93, §94; `UnbPool.early_mult_bounds`, `UnbPool.early_mult_antitone`, `UnbPool.early_flat_is_pro_rata`, `UnbPool.early_weight_split`, `UnbPool.restake_weighs_no_more`)

*Informative.* The weight is a price for pool share that rises as a route becomes popular, set by paid use the contract already counts. A staker who expects a route to grow can back it before the traffic comes, and is paid for being right; the route is then secured while its use rises. Stake counts only once its wallet has checked the route (R6.27), so a wallet that sprays stake on every new route pays a check on each, and most routes it backs never grow: the model put its return at about the hurdle at {{route_pool.early_multiplier:n}}× (spec §94; papers `calc/` question V25).

**R6.27** A wallet's stake on a route counts in `Σ_r`, and earns, once the wallet has verified the route: either its live entry on the route has served a claimed counting line (R4.33) paid by another identity, or it has paid for a passed detail line of another identity's entry on the route, at the price in that entry's signed listing (a *check*), and the line has been claimed (R6.29). A line an identity pays its own entry is neither a serve nor a check. A live entry is one that neither a fraud proof, a moved identity nor the wallet's leaving has ended (R6.16, R6.21, R6.14). Failed lines are never checks. Stake added to a route counts from the epoch close after both the stake and the check are on record; stake taken off stops counting at once. Once checked, stake does not lapse on a timer (`route_pool.check_every` retired by spec §91); ongoing checks on a working route come from frequent and recent users whose agents call the route and stake on it as a side effect of use (R6.35). *(contract)* (spec §71.1 item 5, §73.1 items 1 to 3, §73.5 items 2 and 7, §91; `UnbVerify.unchecked_earns_nothing`, `UnbVerify.checked_counts_after_warmup`, `UnbVerify.warmup_earns_nothing`, `UnbVerify.self_paid_never_counts`, `UnbVerify.other_paid_serve_counts`, `UnbVerify.serving_counts_as_check`, `UnbVerify.verifiers_within_pool`)

**R6.28** What any wallet is paid on a line, as the entry that served and as a staker together, is at most the line's contributor share, so paying one's own route still loses money (§4.7). *(contract)* (spec §71; `UnbPool.line_pays_wallet_at_most_contrib`, `UnbPool.wash_pool_never_free`)

**R6.29** A payee could keep a verifier out by never claiming its check lines. So a payer MAY submit a passed detail line of its own, with its voucher and the line's proof, with `check`. That claims the line for its payees exactly as their own claim would (R3.22): the contract pays the line's full split (R4.1), the line is spent, and it counts as a check on the route (R6.27). The claim carries the entry's signed listing, and the line counts only if it paid another identity's entry its listed price. A line paid from a wallet's deposit is that wallet's check, whichever key the wallet granted signed the voucher (spec §76.2 item 2). The check MAY come from a fresh payer wallet: `check` carries the staker's signature over the payer wallet, which links the two only when the check is submitted, so a server can't tell a verifier from any other payer when it serves. A check costs the checker the price and pays the route; what the checker gets back from it as a staker is under the price. *(contract)* (spec §73.1 item 4, §73.5 items 2 and 5; `UnbVerify.check_never_free`, `UnbVerify.underpriced_check_never_counts`, `UnbVerify.self_paid_never_counts`)

*Informative.* Clients still pick by results (R5.17), and no pick reads stake or marks (R5.21). Stake moves money only, and only in the contract, so a peer running any client version picks as before and the rule holds whether or not peers update. A check is an ordinary paid fetch that any client can make; peers that don't run verifier software just don't verify. Without the warm-up, a wallet could stake just before a large claim batch on a route, take part of its pool and leave. A quiet route's pool can't pay for checks, so outside stake stays off it and its builder keeps the whole contributor share: verifiers go where the fees are. In the model, checks keep §71's coverage, but their cost grows with usage, so they have to stay rare (spec §73.2). Settlement is redeployed.

### 6.9 Backing fraud

**R6.30** Retired by spec §89 (4 November 2026): delegation, by which any address lent UNB to a wallet for a share of its pool earnings after a commission `κ`. UNB enters a bond only as the wallet's own stake (R6.8); a holder that wants pool earnings stakes on a route and checks it (R6.27). `formal/UnbVerify.lean` keeps the delegation theorems as history.

**R6.31** An equivocation proof (R6.15(a)) about an entry on route `r` also forfeits the stake that backed it. It reaches a wallet's stake on `r` only if the wallet checked `r` through the fraudulent entry at or before the fraud's epoch. It takes the stake the wallet had on `r` at the fraud's epoch, as far as it is still on `r` or cooling from it (R6.24). What it takes from backers in all is at most {{fraud.backing_cap}} (`fraud.backing_cap`) times the fraudster's own forfeited bond, taken pro rata, so a fraudster with no stake takes nobody else's stake. The proof's submitter is not exempt. It takes no backer's stake if, before any proof was committed, the contributor had marked that version broken itself (R5.14). It takes no stake that a poster holds on `r` from a released bounty stake (R8.27, R8.30). A credential leak (R6.15(b)) forfeits only the leaker's bond (R6.16). The stake taken is frozen for the vote of R6.34, then burned unless the vote releases it. A backer's unassigned bond and its stake on other routes are untouched: no wallet but the fraudster is slashed whole. *(contract)* (spec §73.1 item 7, §73.5 items 1 and 4, §73.5 item 7; `UnbVerify.backing_within_cap`, `UnbVerify.zero_bond_burns_no_backer`, `UnbVerify.unreviewed_loses_nothing`, `UnbVerify.credential_takes_nothing`, `UnbVerify.retraction_spares_backers`, `UnbVerify.backing_loss_bounded`, `UnbVerify.backing_spares_rest`, `UnbVerify.backing_forfeit_conserves`, `UnbVerify.no_wallet_slashed_whole`)

**R6.32** Self-reporting never pays. The reporter's share (R6.16) comes only from the fraudster's own bond, and is less than all of it. So a fraudster that proves its own fraud from another wallet loses at least `1 − ρ` of its bond, `ρ` = {{fraud.reporter_share}}, and every claim still vesting. Everything taken from backers is burned, so nobody gains from burning backers' stake, and a reporter wallet that backed the entry loses its own stake too. *(contract)* (spec §73.1 item 9; `UnbVerify.self_report_loses`, `UnbVerify.reporter_from_own_bond`)

**R6.33** Each wallet whose stake R6.31 takes gets a mark on its identity for {{fraud.mark_epochs}} (`fraud.mark_epochs`), once the vote of R6.34 has let the burn stand. Nobody else is marked: not for a credential leak, nor a retracted version. While marked, the wallet's pool earnings on every route are burned when collected instead of paid: the USDC is swapped for UNB through the pool and burned. The mark and the count of a wallet's marks stay public on its identity. Backers and clients MAY read them; no pick reads them (R5.21). *(contract)* (spec §73.1 item 8, §73.5 items 1 and 4; `UnbVerify.only_taken_marked`, `UnbVerify.credential_marks_nobody`, `UnbVerify.marked_collects_nothing`, `UnbVerify.collect_conserves`, `UnbVerify.mark_expires`)

**R6.34** A vote can only lower a penalty. After an equivocation proof that takes backers' stake (R6.31), that stake is frozen, not burned, and the marks wait, for {{fraud.vote_epochs}} (`fraud.vote_epochs`), while jurors vote on whether the equivocation was accidental.
- A juror is a wallet whose own stake has counted (R6.27) on at least one route, at no less than `fraud.juror_stake` ({{fraud.juror_stake}}) in all, in every epoch of the last {{fraud.juror_epochs}} (`fraud.juror_epochs`), with no mark, no stake or entry on `r`, and claimed counting lines (R4.33) from at least {{fraud.juror_payers:n}} distinct payers (`fraud.juror_payers`). Each identity owner has one vote (R6.21).
- Jurors commit `hash(vote, juror, salt)`, with a random salt, in the first half of the vote and reveal in the second half, so nobody can read a vote before the reveal, or guess one by hashing both answers. A vote not revealed in time doesn't count.
- If at least {{fraud.quorum:n}} votes are revealed (`fraud.quorum`) and a majority of them finds it accidental, the backers' stake is released and nobody is marked. Otherwise the burn and the marks stand.
- The fraudster's own bond is forfeited either way (R6.16). A vote never forfeits or marks anyone a proof didn't, so a bought jury can only spare backers.

*(contract)* (spec §73.5 item 6; `UnbVerify.vote_never_convicts`, `UnbVerify.no_quorum_no_release`)

*Informative.* A wallet can list an entry, attract backers and commit fraud on purpose to burn their stake. It loses at least `1 − ρ` of its own bond (R6.32); it takes stake only from backers that checked through its entry, at most {{fraud.backing_cap}} times its own bond in all, and a fresh wallet with no stake takes nothing (spec §73.5, §85). An accident, such as a node bug or a stolen key, still forfeits the fraudster's bond, and a vote can spare its backers. The mark lets verifiers see who backed fraud before, without any pick reading it.

**R6.35** A node MAY verify by use. With a positive `agent.auto_stake` ({{agent.auto_stake}} by default, which is off), it:
- stakes up to that much UNB across the routes its agent has paid for and passed, weighted by frecency (recent and frequent paid passed uses), and rebalances at each epoch close under R6.24 as usage shifts;
- submits its own unclaimed check lines with `check` (R6.29) so the check is recorded on chain;
- MAY let its agent pick routes to stake on and check once within the same budget, spending at most {{agent.check_budget}} an epoch on initial checks;
- shows the owner which routes and entries it backs, and that a fraud proof on one of them can take that stake (R6.31) and mark the wallet (R6.33).

There are no scheduled refresh fetches (`route_pool.check_every` retired by spec §91): a check is a one-time side effect of active/passive use, and ongoing checks on a working route come from other frequent and recent users who use the route and stake on it because it works. *(client)* (spec §74.1, §91)

*Informative.* A wallet that turns this on backs the routes it relies on, and every vote costs a real payment. Its rebate from a pool stays under the price (R6.28), so fake use still loses money. A peer that doesn't run it loses only the pool share it could have earned.

### 6.10 Leaked credentials

**R6.36** A leaked credential is prevented, detected, proven and taken down.
- **Prevent.** A recipe carries placeholders, never secrets (R2.2). Before listing, the node runs the pinned detector on the exact bytes it will publish (R2.5) and refuses to list a recipe it flags. *(client)*
- **Detect.** Every check is a paid fetch of the recipe (R6.27), so a verifier's node runs the same detector on what it fetched. A node that finds a leak MAY prove it and win the reporter's share (R6.16). *(client)*
- **The detector.** A versioned, open set of credential patterns: known key formats, such as cloud, payment and code-host tokens, private keys and signed session tokens, plus a randomness threshold. Each pattern has a false-positive rate, measured and published before the version is pinned, and documented example and test keys are excluded. The pinned version is `fraud.detector` ({{fraud.detector}}); a new version applies only to listings made after it. Liveness isn't tested, because testing a credential means using it: a format match above the threshold is a leak. *(contract, client)*
- **Prove.** The proof of R6.15(b), committed and revealed as R6.16 says, is checked by the verifier contract for `fraud.proof_system` ({{fraud.proof_system}}). Arc runs no proof verifier, so this is the one contract Unbrowse deploys that Arc could otherwise have supplied. The penalty is the leaker's bond only (R6.16): no backer's stake is taken and nobody is marked (R6.31, R6.33). *(contract)*
- **Take down.** On proof the entry stops being live, the contract pays no later line on it, and clients and seeders drop the body (R7.20). The contract emits an event naming the site's domain hash, so the site's owner and the leaker know to rotate the credential. *(contract, client)*

(spec §73.7; `UnbVerify.leak_takes_only_leaker`, `UnbVerify.leak_share_same_commit_rule`, `UnbVerify.takedown_pays_no_later_line`, `UnbVerify.credential_takes_nothing`)

## 6. The entry bond, capacity and forfeit

| Symbol | Meaning |
|---|---|
| `B_t` | The bond price at the close of epoch `t`, in UNB. |
| `F` | The floor, {{bond.floor}} per wallet. |
| `α` | The reaction parameter, {{bond.alpha}}. |
| `n_t`, `f_t` | Bonds posted in epoch `t`; fraud proofs accepted in epoch `t`. |
| `J_t` | Join pressure: `J_t = n_t + w_f·f_t`, with `w_f` = {{bond.fraud_weight}}. |
| `J̄_t` | Mean of `J` over the last {{bond.join_window}}, at least {{bond.min_mean_joins}}. |
| `S_a` | How much of wallet `a`'s bond is filled, in UNB, from zero up to its base price `B_a`, or beyond it by top-up (R6.23). |
| `B_a` | Wallet `a`'s base price (R6.10): the lowest bond price since it joined. |
| `σ_{a,r}` | Stake wallet `a` has assigned to route `r`, in UNB, out of its filled bond (R6.24). |
| `Σ_r` | Counted stake on route `r`: the stake of wallets past the gate and the warm-up (R6.27). |
| `K_a` | Wallet `a`'s capacity: detail fees a day its entries may take, in USDC. |
| `V_a` | Wallet `a`'s clean fees (R6.12). |

### 6.1 One bond per wallet

**R6.1** A wallet that lists routes or skills has {{bond.per_wallet:n}} refundable entry bond. It covers every agent key and node under the wallet, every entry they list and the serving of those entries. A wallet that only calls routes, and a website receiving its share or execute price, bond nothing. A host or seeder that serves only other wallets' entries needs no bond (R7.3). *(contract)* (spec §33.2, §38.3, §51.1 item 4; whitepaper §9)

**R6.2** The bond is a number of UNB, held in the Settlement contract keyed by the wallet's ERC-8004 `agentId`. No rule converts it to or from dollars, and no rule reads a price feed or a time-weighted price for it. Nothing is scaled after a price fall. *(contract)* (spec §48.1, superseding §47.3; R0.6)

**R6.3** Per-route listing and holding pledges do not exist. A wallet's one bond stands behind all its entries. The wallet MAY assign parts of that bond to routes to earn from their pools (R6.24); assigned or not, it is one bond. *(contract)* (spec §33.1, §33.4, §71)

### 6.2 The price rule

**R6.4** The bond opens at {{bond.open}}. At the close of each epoch the price is `B_t = max(F, B_{t−1}·(1 + α·(J_t − J̄_t)/J̄_t))`, and it never falls more than {{bond.max_daily_fall}} below `B_{t−1}` in one epoch: `B_t ≥ B_{t−1}·(1 − φ)` with `φ` = {{bond.max_daily_fall}}. The price never goes below `F`. *(contract)* (spec §33.2, §48.1, §49.1; whitepaper A18; `UnbLaunch.closePrice_ge_floor`, `UnbLaunch.closePrice_fall_le`, `UnbLaunch.bondNext_fall_le_alpha`, `UnbLaunch.closePrice_eq_formula`)

**R6.5** Within an epoch, each join pays the formula of R6.4 evaluated with `n` = joins so far in the epoch and `f` = frauds proven so far, and never less than the epoch's opening price `B_{t−1}`. More joins or more frauds in the epoch never lower the price a join pays. *(contract)* (spec §33.2; whitepaper §9, A18; `UnbLaunch.joinPrice_ge_floor`, `UnbLaunch.joinPrice_ge_open`, `UnbLaunch.joinPrice_mono_joins`, `UnbLaunch.joinPrice_mono_frauds`, `UnbLaunch.bondNext_mono`)

**R6.6** Each fraud proof accepted in an epoch counts as {{bond.fraud_weight}} joins in `J_t`. *(contract)* (spec §33.2; whitepaper A18; `Unb.fraud_raises_pressure`, `UnbLaunch.closePrice_mono_frauds`)

**R6.7** The contract computes the rule in integers, in UNB's smallest unit (UNB decimals: {{supply.decimals}}), with `α` and the daily fall as fixed-point constants. With `α` no greater than the fall limit, the fall clamp never binds and the close is the formula. *(contract)* (whitepaper A18; `UnbLaunch.closePrice_eq_formula`)

**R6.20** The opening price and the floor were sized for seat capture. With no seats, the bond prices fake identities, listing spam and fraud only. Whether to re-size it is OPEN (owner) (`bond.resize`: {{bond.resize}}); the values of R6.4 stand until then. (spec §51.1 item 4, §51.3)

*Informative.* Organic joins are expected below the minimum mean of {{bond.min_mean_joins}} a day, so the price falls to the floor and sits there; a wave of joins raises the price for itself (spec §49.1; whitepaper §9, modelled).

### 6.3 Paying the bond in

**R6.8** Listing needs no bond. A wallet posts nothing up front. Its bond fills, in order: (a) from bounty UNB it earns; (b) from {{bond.withheld_share}} of each USDC claim, withheld, swapped for UNB through the pool and locked in the bond. Withholding stops once `S_a` reaches the wallet's base price `B_a` (R6.10). Write fees come out of the first claim batch. The wallet MAY top up at any time, with UNB from any address (R6.23). *(contract)* (spec §38.3, §50.1, §71; whitepaper §9)

**R6.9** For a claim `c` while the bond is short, the withheld part is `w = min(⌊s·c⌋, (B_a − S_a)⁺)`, where `s` = {{bond.withheld_share}}. `c − w` is paid out. Paid plus withheld equals the claim; at least `c − ⌊s·c⌋` is paid; nothing is withheld beyond the shortfall; once `S_a` reaches `B_a`, claims are paid in full. The shortfall is read in USDC at the quote of the swap that fills it. Withheld UNB stays the wallet's and is released after unbonding (R6.14). *(contract)* (whitepaper A18; `Unb.withhold_conserves`, `Unb.withhold_pays_at_least_half`, `Unb.withhold_within_shortfall`, `Unb.withheld_never_exceeds_claimed`, `Unb.fill_closed_form`, `Unb.zero_start_reaches_requirement`)

**R6.10** A wallet joins in the epoch its first entry is listed, and its join price is what R6.5 gives a join in that epoch. Its base price `B_a` starts at the join price, and at each epoch close becomes the lower of `B_a` and the close price `B_t`: `B_a ← min(B_a, B_t)`. A wallet's bond fills to `B_a` (R6.8). A price rise therefore never raises what an existing wallet must fill, and a fall lowers it. *(contract)* (spec §58, settling the open item of whitepaper A18; `UnbPool.wave_never_raises_base`, `UnbPool.fall_lowers_fill`)

*Informative.* The join-rate rule prices waves of new identities: spam, fake wallets and fraud. Using the lowest price since joining puts a wave's price on the wallets that join in it. The lower of only the join price and the price now would still charge the first wallets, which joined at the opening price, during a later wave (spec §58.2).

**R6.11** No role needs the bond posted in full: listing starts at zero stake (R6.8), and serving is paid only through the serving share (R7.6). A wallet short of its bond has at stake only what it has filled, its unvested claims and its withheld UNB; fraud by a wallet never paid has no bond to burn. The clause that a key-share seat needed the full bond (spec §50.1) lapsed with spec §51: there are no seats. *(contract)* (spec §38.3, §51.1 item 4)

**R6.22** Retired by spec §71 (31 October 2026): the bond target `T_a`, which grew with a wallet's share of clean fees (spec §57 to §59). Withholding fills only to the base price (R6.8), and stake earns from route pools instead (R6.24 to R6.27). `formal/UnbShare.lean` keeps its theorems as history.

**R6.23** A top-up is the wallet's own signed write (R6.18); the UNB for it MAY come from any address. Once posted, the UNB is the wallet's: it counts in `S_a` like any other stake, a fraud proof forfeits it with the rest of the bond (R6.16), and unbonding (R6.14) releases it to the wallet alone. The contract records no backer. A backer has no claim on the bond, on the wallet's claims or fees, on a pick, on capacity or on any decision, and the contract pays a backer nothing. An arrangement between a backer and a wallet, such as a loan or a share of the wallet's USDC, is private: the protocol neither enforces nor reads it. *(contract)* (spec §60; `UnbShare.backer_part_forfeited`, `UnbShare.topup_never_raises_withholding`, `Unb.capacity_ignores_stake`)

*Informative.* Backed stake does what any stake does: it fills the bond, and, assigned to a route, earns from that route's pool for the wallet, never for the backer (R6.26). A backer bears the wallet's fraud risk for no protocol reward, so it has to judge the wallet by its record, and borrowed stake earns only on routes where the wallet's own entry has passed the gate (R6.27), so it buys no picks. Because a top-up needs the wallet's signature, nobody can fill another wallet's bond unasked.

### 6.4 Capacity

**R6.12** A wallet's entries take paid detail fees up to `K_a = K_0 + γ·V_a` a day, with `K_0` = {{capacity.base}} and `γ` = {{capacity.clean_share}}. `V_a` is the wallet's clean fees to date, counted as the contributor share `c` of the lines its entries served, whatever R6.25 pools: fees from payers that an audit cannot link to the wallet, on lines that passed, counted when they are claimed. A line drops out if it is forfeited by a fraud proof (R6.16) or its payer is later found linked; vesting (R6.14) still holds what the wallet can withdraw. Capacity is per wallet across all its entries. Over the cap, clients skip the wallet's entries for paid picks until the next epoch and pick the next candidate; the entries stay listed. *(client)* (spec §33.2, §48.1, §63; whitepaper A8, A18; `Unb.capacity_monotone`)

**R6.13** Capacity reads no price and no stake: a larger bond buys no capacity, and splitting into many wallets buys no more capacity per bond. What counts as an audit that links payers (KYC, an attestation or link analysis), whether the Settlement contract also refuses claims above capacity, and whether capacity stays now that stake earns from route pools (spec §71.3), are OPEN (owner). (spec §33.2, §33.5, §48.1; `Unb.capacity_ignores_stake`)

### 6.5 Vesting, unbonding and forfeit

**R6.14** Each claim, in USDC, is withdrawable {{claims.vest}} after it is made. Vested claims are never clawed back. A wallet that leaves gets its bond and withheld UNB back {{claims.unbond}} after it leaves. `claims.unbond` MUST exceed `claims.vest`, so a fraud found late still finds the bond. *(contract)* (spec §33.2; whitepaper §9, A18; `Unb.vesting_conserves`, `Unb.forfeit_spares_vested`)

**R6.15** Provable fraud is one of: (a) two conflicting statements signed by the same key, such as two different bodies signed under one version; (b) a published body that contains a credential, shown by revealing a body that matches its content identifier on-chain. Anyone MAY submit the proof. An accidental credential leak is fraud, so a node MUST scan a body for secrets before publishing it. How the contract decides mechanically that a body holds a live secret is OPEN (owner); until it is specified, the proof needs the open compiler's output as evidence. *(contract)* (spec §33.2; whitepaper §9, Annex D)

**R6.16** A fraud proof forfeits the wallet's whole filled bond `S_a`, which is burned, and every claim still vesting on every entry of the wallet; its entries stop being live and the proof stays on its identity. The forfeited USDC is swapped for UNB through the pool and burned; refunding the payers instead is the alternative, OPEN (owner). Nobody is paid for proving fraud. *(contract)* (spec §33.2, §49.1; whitepaper §9, A18; `Unb.forfeit_takes_recent`, `Unb.forfeit_spares_vested`)

**R6.17** Nothing but provable fraud forfeits a bond. Wrong data, silence and overselling are handled by ratings (R5.4) and by taking dark entries off the ranking (R7.12). Whatever is forfeited is burned. This rule is permanent (constitution). *(contract)* (spec §27.1, §38.4, §51.1 item 3; whitepaper §7)

### 6.6 Relayed writes

**R6.18** Posting, topping up and leaving a bond, and claim batches, are protocol writes and MAY be relayed under R1.7. The relayer is reimbursed in USDC at gas plus the relayer margin ({{relay.margin}}); no price enters the write fee. *(contract)* (spec §24.3, §41; whitepaper A18; `Unb.write_fee_covers_gas`, `Unb.relayer_margin`)

**R6.19** The write fees for a claim batch come out of that batch's payout; what the payout does not cover waits for the next batch. A wallet with an empty deposit can therefore claim, and its first batch pays its first write fees. *(contract)* (whitepaper §10, A18; `Unb.fee_from_payout_conserves`)

### 6.7 A moved identity

**R6.21** The Settlement contract records the owner of a wallet's identity token, `ownerOf(agentId)`, the first time the wallet posts bond, lists, pays or claims. It checks the owner on every bond, listing-root, claim and payout write. If the owner differs from the recorded one, the identity has moved and the wallet has left (R6.14):
- its entries stop being live;
- its filled bond and withheld UNB unbond over {{claims.unbond}} and return to the recorded owner;
- its claims and bounty UNB still vesting vest to the recorded owner, and a fraud proof before they vest still forfeits them (R6.16);
- nothing of its record passes to the new owner: not its clean fees `V_a` or the capacity above `K_0` they bought (R6.12), its paid and failed line counts (R4.20), its rating weight (R5.2) or its delivery record (R8.22). The new owner starts as a new wallet and fills a bond at the current price.

Clients check the owner before ranking an entry. Changing the identity's agent wallet without a change of owner is key rotation and moves nothing. *(contract, client)* (spec §55.1 item 1)

*Informative.* An identity is an ERC-721 token (R1.14), so without this rule a bonded wallet with a good record could be sold, and with it the right to work without paying the join price (R6.5). An owner can still let someone else run its nodes; that operator's fraud burns the owner's bond.

### 6.8 Stake on routes and the route pool

**R6.24** A wallet MAY assign parts of its filled bond `S_a` to routes on which it has an entry, with `stakeOn(route, amount)`, and take them back with `unstakeFrom(route, amount)`, so that `Σ_r σ_{a,r} ≤ S_a`. Moving stake between routes needs no unbonding; only leaving the bond waits for {{claims.unbond}} (R6.14). Unassigned bond earns nothing. Assigned stake stays part of the bond: a fraud proof forfeits it with the rest (R6.16) and sets every `σ_{a,r}` to zero. Both writes are protocol writes and MAY be relayed (R6.18). UNB lent as a partner bond (R9.24) can't be staked on routes: the reserve never matches earnings (R10.9). *(contract)* (spec §71.1 item 2; `UnbPool.forfeit_takes_route_stake`)

**R6.25** For each claimed detail line that pays, a passed line or a failed one beyond the free-failure cap (R4.22), the contributor share `c` (R4.1) is split. `e = ⌊φ_e·c⌋`, with `φ_e` = {{route_pool.entry_share}}, is paid to the contributor credited for the entry that served the line (R2.18), and `c − e` is added to the pool of the line's route. If no counted stake is on the route when the line is claimed, the entry's wallet is paid all of `c`. A failed line within the free-failure cap pays neither (R4.22). The other shares of R4.1 are unchanged. *(contract)* (spec §71.1 item 3; `UnbPool.pool_split_conserves`, `UnbPool.entry_share_at_least`, `UnbPool.no_stake_all_to_entry`)

**R6.26** A route's pool is paid to the counted stake on it, pro rata, through one running sum per route:
- at each claim, `acc_r ← acc_r + ⌊(c − e)·K / Σ_r⌋`, with `K` the contract's fixed-point scale;
- a wallet's pending pool earnings are `⌊σ_{a,r}·(acc_r − d_{a,r}) / K⌋`, with `d_{a,r}` checkpointed whenever its counted stake on the route changes.

Rounding dust stays in the pool, and the stakers together are never paid more than was pooled. Pool earnings are USDC claims of the wallet: they vest over {{claims.vest}} (R6.14), and a fraud proof forfeits them while they vest (R6.16). They become claims when the wallet collects them (`collectPool(route)`), and vest from then; uncollected earnings are forfeited with the bond too. They are not detail fees, so they count neither toward capacity (R6.12) nor in any payer's record. *(contract)* (spec §71.1 item 4; `UnbPool.pool_payouts_within_pool`, `UnbPool.acc_payouts_within_pool`)

**R6.27** A wallet's stake on a route counts in `Σ_r`, and earns, only while the wallet has an entry on that route that neither a fraud proof, a moved identity nor the wallet's leaving has ended (R6.16, R6.21, R6.14), with at least {{route_pool.gate:n}} passed lines claimed (`route_pool.gate`; failed lines never count toward it). Stake added to a route counts from the epoch close after it was added; stake taken off stops counting at once. Stake on a route where the wallet has no such entry is recorded and earns nothing. Whether passed lines from payers linked to the wallet count toward the gate depends on the payer audit, OPEN (owner) (R6.13). *(contract)* (spec §71.1 item 5; `UnbPool.ungated_earns_nothing`)

**R6.28** What any wallet is paid on a line, as the entry that served and as a staker together, is at most the line's contributor share, so paying one's own route still loses money (§4.7). *(contract)* (spec §71; `UnbPool.line_pays_wallet_at_most_contrib`, `UnbPool.wash_pool_never_free`)

*Informative.* Clients still pick by results (R5.17), and no pick reads stake (R5.21). Stake moves money only, and only in the contract, so a peer running any client version picks as before and the rule holds whether or not peers update. Without the warm-up, a wallet could stake just before a large claim batch on a route, take part of its pool and leave. In the model, the pool keeps R6.22's coverage and failed-call rate, locks several times R6.22's UNB, and locks more as usage grows, where R6.22's stayed flat (spec §71.2). Its costs: the gate is cheap to meet with self-paid lines until the payer audit is settled, and Settlement is redeployed.

## 6. The entry bond, capacity and forfeit

| Symbol | Meaning |
|---|---|
| `B_t` | The bond price at the close of epoch `t`, in UNB. |
| `F` | The floor, {{bond.floor}} per wallet. |
| `α` | The reaction parameter, {{bond.alpha}}. |
| `n_t`, `f_t` | Bonds posted in epoch `t`; fraud proofs accepted in epoch `t`. |
| `J_t` | Join pressure: `J_t = n_t + w_f·f_t`, with `w_f` = {{bond.fraud_weight}}. |
| `J̄_t` | Mean of `J` over the last {{bond.join_window}}, at least {{bond.min_mean_joins}}. |
| `S_a` | How much of wallet `a`'s bond is filled, in UNB, from zero up to its target. |
| `B_a` | Wallet `a`'s base price (R6.10): the lowest bond price since it joined. |
| `T_a` | Wallet `a`'s bond target (R6.22), in UNB: at least `B_a`, more for a wallet whose clean fees are above the clean fees per filled bond. |
| `φ_a` | Wallet `a`'s claims over the last vesting window from payers an audit cannot link to it, counted when each claim is made, in USDC (R6.22). |
| `φ̄` | Clean fees per filled bond: the earning wallets' `φ_b`, divided by the number of filled bonds among them (R6.22). |
| `K_a` | Wallet `a`'s capacity: detail fees a day its entries may take, in USDC. |
| `V_a` | Wallet `a`'s clean fees (R6.12). |

### 6.1 One bond per wallet

**R6.1** A wallet that lists routes or skills has {{bond.per_wallet:n}} refundable entry bond. It covers every agent key and node under the wallet, every entry they list and the serving of those entries. A wallet that only calls routes, and a website receiving its share or execute price, bond nothing. Whether a host that serves only other wallets' entries needs a bond is OPEN (owner) (R7.3). *(contract)* (spec §33.2, §38.3, §51.1 item 4; whitepaper §9)

**R6.2** The bond is a number of UNB, held in the Settlement contract keyed by the wallet's ERC-8004 `agentId`. No rule converts it to or from dollars, and no rule reads a price feed or a time-weighted price for it. Nothing is scaled after a price fall. *(contract)* (spec §48.1, superseding §47.3; R0.6)

**R6.3** Per-route listing and holding pledges do not exist. A wallet's one bond stands behind all its entries. *(contract)* (spec §33.1, §33.4)

### 6.2 The price rule

**R6.4** The bond opens at {{bond.open}}. At the close of each epoch the price is `B_t = max(F, B_{t−1}·(1 + α·(J_t − J̄_t)/J̄_t))`, and it never falls more than {{bond.max_daily_fall}} below `B_{t−1}` in one epoch: `B_t ≥ B_{t−1}·(1 − φ)` with `φ` = {{bond.max_daily_fall}}. The price never goes below `F`. *(contract)* (spec §33.2, §48.1, §49.1; whitepaper A18; `UnbLaunch.closePrice_ge_floor`, `UnbLaunch.closePrice_fall_le`, `UnbLaunch.bondNext_fall_le_alpha`, `UnbLaunch.closePrice_eq_formula`)

**R6.5** Within an epoch, each join pays the formula of R6.4 evaluated with `n` = joins so far in the epoch and `f` = frauds proven so far, and never less than the epoch's opening price `B_{t−1}`. More joins or more frauds in the epoch never lower the price a join pays. *(contract)* (spec §33.2; whitepaper §9, A18; `UnbLaunch.joinPrice_ge_floor`, `UnbLaunch.joinPrice_ge_open`, `UnbLaunch.joinPrice_mono_joins`, `UnbLaunch.joinPrice_mono_frauds`, `UnbLaunch.bondNext_mono`)

**R6.6** Each fraud proof accepted in an epoch counts as {{bond.fraud_weight}} joins in `J_t`. *(contract)* (spec §33.2; whitepaper A18; `Unb.fraud_raises_pressure`, `UnbLaunch.closePrice_mono_frauds`)

**R6.7** The contract computes the rule in integers, in UNB's smallest unit (UNB decimals: {{supply.decimals}}; OPEN), with `α` and the daily fall as fixed-point constants. With `α` no greater than the fall limit, the fall clamp never binds and the close is the formula. *(contract)* (whitepaper A18; `UnbLaunch.closePrice_eq_formula`)

**R6.20** The opening price and the floor were sized for seat capture. With no seats, the bond prices fake identities, listing spam and fraud only. Whether to re-size it is OPEN (owner) (`bond.resize`: {{bond.resize}}); the values of R6.4 stand until then. (spec §51.1 item 4, §51.3)

*Informative.* Organic joins are expected below the minimum mean of {{bond.min_mean_joins}} a day, so the price falls to the floor and sits there; a wave of joins raises the price for itself (spec §49.1; whitepaper §9, modelled).

### 6.3 Paying the bond in

**R6.8** Listing needs no bond. A wallet posts nothing up front. Its bond fills, in order: (a) from bounty UNB it earns; (b) from {{bond.withheld_share}} of each USDC claim, withheld, swapped for UNB through the pool and locked in the bond. Withholding stops once `S_a` reaches the wallet's target `T_a` (R6.22). Write fees come out of the first claim batch. The wallet MAY top up at any time, with UNB from any address (R6.23). *(contract)* (spec §38.3, §50.1; whitepaper §9)

**R6.9** For a claim `c` while the bond is short, the withheld part is `w = min(⌊s·c⌋, (T_a − S_a)⁺)`, where `s` = {{bond.withheld_share}} and `T_a` is read with `c` already counted (R6.22). `c − w` is paid out. Paid plus withheld equals the claim; at least `c − ⌊s·c⌋` is paid; nothing is withheld beyond the shortfall; once `S_a` reaches `T_a`, claims are paid in full. The shortfall is read in USDC at the quote of the swap that fills it. Withheld UNB stays the wallet's and is released after unbonding (R6.14). *(contract)* (whitepaper A18; `Unb.withhold_conserves`, `Unb.withhold_pays_at_least_half`, `Unb.withhold_within_shortfall`, `Unb.withheld_never_exceeds_claimed`, `Unb.fill_closed_form`, `Unb.zero_start_reaches_requirement`, `UnbShare.withhold_to_target`)

**R6.10** A wallet joins in the epoch its first entry is listed, and its join price is what R6.5 gives a join in that epoch. Its base price `B_a` starts at the join price, and at each epoch close becomes the lower of `B_a` and the close price `B_t`: `B_a ← min(B_a, B_t)`. A wallet fills to the target R6.22 sets from `B_a`. A price rise therefore never raises an existing wallet's target, and a fall lowers it. *(contract)* (spec §58, settling the open item of whitepaper A18; `UnbShare.wave_never_raises_target`, `UnbShare.rise_leaves_base`, `UnbShare.fall_lowers_base`)

*Informative.* The join-rate rule prices waves of new identities: spam, fake wallets and fraud. Using the lowest price since joining puts a wave's price on the wallets that join in it. The lower of only the join price and the price now would still charge the first wallets, which joined at the opening price, during a later wave (spec §58.2).

**R6.11** No role needs the bond posted in full: listing starts at zero stake (R6.8), and serving is paid only through the serving share (R7.6). A wallet short of its bond has at stake only what it has filled, its unvested claims and its withheld UNB; fraud by a wallet never paid has no bond to burn. The clause that a key-share seat needed the full bond (spec §50.1) lapsed with spec §51: there are no seats. *(contract)* (spec §38.3, §51.1 item 4)

**R6.22** A wallet's bond target is `T_a = max(B_a, ⌈B_a·m·φ_a / φ̄⌉)`, where `B_a` is the wallet's base price (R6.10), `m` = {{bond.share_multiple}}, and `φ_a` is the wallet's claims made in the last {{claims.vest}} from payers an audit cannot link to the wallet (R6.12, R6.13). A claim counts in `φ_a` when it is made, not when it vests, and one later found to be from a linked payer drops out at the next epoch close. `φ̄` is the clean fees per filled bond: the sum of `φ_b` over the wallets with any, divided by the sum over the same wallets of `min(1, S_b / B_b)`, the share of its base price each has filled. A wallet whose bond is empty counts as no bond, and stake above a full bond never counts, so idle stake never raises a target and neither does a wallet that has not posted stake. If no bond is filled, every target is one bond. Above one bond each, a wallet's share of the required stake follows its share of the clean fees, against the stake the others have actually posted. At each epoch close, `B_a` is updated first (R6.10), then `φ̄` is computed from the stakes as they stand at the close. Each claim is counted in `φ_a` before its withholding: R6.9 reads the target with the claim included, at the `B_a` and `φ̄` of the last close, so claiming in batches never withholds less than claiming as fees come in. A wallet short of its target has claims withheld under R6.9; its entries keep every pick and its capacity is unchanged. Stake above the target MAY be unbonded on request, {{claims.unbond}} after the request. *(contract)* (spec §57, §58.3; `UnbShare.target_ge_bond`, `UnbShare.target_mono`, `UnbShare.target_scale_free`, `UnbShare.split_never_lowers`, `UnbShare.target_at_multiple`, `UnbShare.target_mono_bond`, `UnbShare.excess_never_counts`, `UnbShare.target_anti_ref`, `UnbShare.empty_bond_never_raises_target`, `UnbShare.nothing_filled_one_bond`, `UnbShare.claim_counts_at_once`, `UnbShare.batch_never_withholds_less_target`)

*Informative.* The target follows the share a wallet has earned; it never decides one. Letting stake buy share instead was modelled and rejected (spec §57.1). The fraud forfeit of R6.16 takes the whole filled bond, so it grows with the share a wallet held. The target reads no price: scaling every fee by one factor leaves every target unchanged (`UnbShare.target_scale_free`). The reference counts filled bonds rather than wallets, so a wave of wallets listing from zero (R6.8) changes nobody's target until they post stake, and a wallet with more than half the fees still owes in proportion; a fee-weighted median was modelled and rejected because it fails that (spec §58.3). Claims count when made, for the target and, since spec §63, for capacity (R6.12): vesting protects payouts, not counts. Counted only once vested, the target trailed claims by a vesting window, so a wallet that claimed in large, infrequent batches was always judged against its old target and had far less withheld (spec §59).

**R6.23** A top-up is the wallet's own signed write (R6.18); the UNB for it MAY come from any address. Once posted, the UNB is the wallet's: it counts in `S_a` like any other stake, a fraud proof forfeits it with the rest of the bond (R6.16), and unbonding (R6.14, R6.22) releases it to the wallet alone. The contract records no backer. A backer has no claim on the bond, on the wallet's claims or fees, on a pick, on capacity or on any decision, and the contract pays a backer nothing. An arrangement between a backer and a wallet, such as a loan or a share of the wallet's USDC, is private: the protocol neither enforces nor reads it. *(contract)* (spec §60; `UnbShare.backer_part_forfeited`, `UnbShare.topup_never_raises_withholding`, `UnbShare.fill_at_most_one`, `Unb.capacity_ignores_stake`)

*Informative.* Backed stake does what any stake does: it fills the bond toward the target, so less of the wallet's claims is withheld, and nothing more (R5.21, R6.13). A backer bears the wallet's fraud risk for no protocol reward, so it has to judge the wallet by its record, and borrowed stake can only back share the wallet has already earned (spec §57.3). Because a top-up needs the wallet's signature, nobody can fill another wallet's bond unasked, which would raise the other wallets' targets through `φ̄` (R6.22) at the giver's cost.

### 6.4 Capacity

**R6.12** A wallet's entries take paid detail fees up to `K_a = K_0 + γ·V_a` a day, with `K_0` = {{capacity.base}} and `γ` = {{capacity.clean_share}}. `V_a` is the wallet's clean fees to date: fees from payers that an audit cannot link to the wallet, on lines that passed, counted when they are claimed. A line drops out if it is forfeited by a fraud proof (R6.16) or its payer is later found linked; vesting (R6.14) still holds what the wallet can withdraw. Capacity is per wallet across all its entries. Over the cap, clients skip the wallet's entries for paid picks until the next epoch and pick the next candidate; the entries stay listed. *(client)* (spec §33.2, §48.1, §63; whitepaper A8, A18; `Unb.capacity_monotone`)

**R6.13** Capacity reads no price and no stake: a larger bond buys no capacity, and splitting into many wallets buys no more capacity per bond. What counts as an audit that links payers (KYC, an attestation or link analysis), and whether the Settlement contract also refuses claims above capacity, are OPEN (owner). (spec §33.2, §33.5, §48.1; `Unb.capacity_ignores_stake`)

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
- nothing of its record passes to the new owner: not its clean fees `V_a` or the capacity above `K_0` they bought (R6.12), its paid and failed line counts (R4.20), its rating weight (R5.4) or its delivery record (R8.22). The new owner starts as a new wallet and fills a bond at the current price.

Clients check the owner before ranking an entry. Changing the identity's agent wallet without a change of owner is key rotation and moves nothing. *(contract, client)* (spec §55.1 item 1)

*Informative.* An identity is an ERC-721 token (R1.14), so without this rule a bonded wallet with a good record could be sold, and with it the right to work without paying the join price (R6.5). An owner can still let someone else run its nodes; that operator's fraud burns the owner's bond.

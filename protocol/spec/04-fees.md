## 4. Fees and the split

### 4.1 The detail-fee split

| Share | Paid to | Symbol |
|---|---|---|
| {{fees.contributor}} | the contributor credited for the entry (R2.18) | `φ_c` |
| {{fees.website}} | the escrow of the route's domain (R4.13) | `φ_s` |
| {{fees.server}} | the serving share: the node that served the line, often the contributor (R4.3) | `φ_h` |
| {{fees.platform}} | the platform | `φ_q` |
| {{fees.burn}} and the rounding remainder | swapped for UNB and burned (R4.6) | `φ_b` |

**R4.1** A detail line of price `p`, counted in USDC's smallest unit ({{fees.smallest_unit}}), is split `c(p) = ⌊φ_c·p⌋`, `s(p) = ⌊φ_s·p⌋`, `h(p) = ⌊φ_h·p⌋`, `q(p) = ⌊φ_q·p⌋` and `b(p) = p − c(p) − s(p) − h(p) − q(p)`. *(contract)* (A16; spec §47.2)

**R4.2** The parts add up to the price exactly, the burn is at least `φ_b·p`, and the burn is at least one unit whenever `p` is positive. Rounding costs the contributor less than one unit per line. *(contract)* (A16; `Unb.split_conserves`, `Unb.burn_at_least_twentieth`, `Unb.burn_pos`, `Unb.contrib_rounding`)

**R4.3** The serving share `h(p)` of a passed line is paid to the node the line names as its server (R3.14), often the contributor. On a failed line within the free-failure cap it is paid to nobody; beyond the cap the line pays as a passed line (R4.22). *(contract)* (A16; spec §47.2, §51.1 item 2)

**R4.4** The split is {{fees.contributor:status}}: fixed in the immutable contracts, and changed only by a new deployment that users choose to move to. That the website whose API a route calls has a share of every detail fee is permanent. *(contract)* (spec §47.2; whitepaper §7 constitution, §11)

**R4.5** Each share is paid in USDC to `getAgentWallet(agentId)` of its payee, except the website's share, which accrues to its domain's escrow (R4.13), and the burn share (R4.6). On a passed detail line, the contributor share is split between the contributor credited for the entry (R2.18) and the route's pool (R6.25). *(contract)* (spec §25.4, §41.1)

### 4.2 The burn

**R4.6** The burn share is paid in USDC into the contract's burn buffer at claim time. Once per epoch anyone MAY call `burnBatch`, which swaps the buffer for UNB through the routed pool, at most {{fees.burn_batch_max_share}} of the pool's USDC reserve at a time, and burns the UNB. What the cap leaves stays in the buffer for the next epoch. The caller is reimbursed from the buffer at gas plus the batch margin ({{fees.batch_margin}}, spec §79). The swap pays the pool fee ({{pool.fee}} at launch). The burn pays no one; no share is paid for holding UNB. Batching was chosen over a swap at each claim because it is cheaper: one swap an epoch, less gas and less price impact per swap, and a swap that can't run waits in the buffer. *(contract)* (spec §41.1, §47.2, §63, §70.1 item 5; whitepaper §11)

**R4.7** The burn is a buyback funded from fees and is disclosed as one. (spec §41.1)

**R4.8** The burn swap is batched once per epoch and sized against the pool's own reserves (R4.6), so no price feed is read and a claim of a few cents never pays for a swap of its own. Whether the batch also sets a minimum output is OPEN (owner). (spec §41.1, §63)

### 4.3 Skill calls and execute prices

**R4.9** A skill line or an execute line of price `p` is split `⌊φ_a·p⌋` to the skill's author or the site, `⌊φ_p·p⌋` to the platform, and the remainder to the burn, with `φ_a` = {{fees.skill_author}}, `φ_p` = {{fees.skill_platform}} and the burn at least {{fees.skill_burn}}. The parts add up to the price exactly. This split is {{fees.skill_author:status}}. *(contract)* (spec §33.1 item two, §47.2; A16; `Unb.call_split_conserves`, `Unb.call_burn_at_least_twentieth`)

**R4.10** A skill call is its own line, paid only when an agent fetches the skill's workflow definition. When no skill is used, nothing is paid for one, and the route's contributor keeps the whole contributor share of {{fees.contributor}}, split under R6.25. *(contract)* (whitepaper §9, §11)

**R4.11** Only a site that has proved control of its domain with DNSSEC (R4.14), or by HTTP witnesses with a seasoned binding (R4.15 item 6), MAY set an execute price, with `setSitePolicy`. Its share is paid to its wallet directly, with no escrow. The site enforces the price itself with the receipt rule: it admits agent traffic only with a signed receipt naming a paid execute. *(contract; site for enforcement)* (whitepaper §11, §14, §17)

### 4.4 Website escrow and domain claims

**R4.12** A website needs no bond to receive its share or its execute price. *(contract)* (A11; whitepaper §11)

**R4.13** For each claimed detail line on domain `d`, the contract adds the website's share to that domain's escrow: `E_d ← E_d + Σ_{r: d(r) = d} s(F_r)`. Skill calls are excluded. Escrow accrues whether or not the site has heard of the protocol. *(contract)* (A11; whitepaper §11)

**R4.14** A site owner claims its domain's escrow with `claimEscrow`, by an on-chain DNSSEC proof of a TXT record at `_unbrowse.<domain>` naming its wallet. `escrow.wait` ({{escrow.wait}}) after a wallet is first proven, the accrued escrow is released to it (`releaseEscrow`) and later shares are paid to it directly. Only a proof signed later than the last one accepted may name another wallet, and the wait starts again for it. The wait is fixed when the contracts deploy (spec §83). A DNSSEC proof replaces an HTTP binding (R4.15) whatever wallet it names, before that binding seasons or after, and its wait starts from the proof. *(contract)* (A11; spec §27.8, §81; whitepaper §11, §17; Annex B)

**R4.15** A domain without DNSSEC proves control by HTTP witnesses: bonded nodes fetch `https://<domain>/.well-known/unbrowse-escrow`, whose line `wallet=0x<address>` names the wallet, and say on chain what they found. The contract (`Domains`) holds the deposits, draws the witnesses, counts them, holds and slashes their answer deposits, runs the challenge and pays out. Witnessing never touches a bond: own counted stake only makes a wallet eligible and weighs its draw, and only an answer deposit is ever at risk. *(contract; client for the fetch)* (whitepaper §11; spec §81, §85 item 6)
1. **Request.** Anyone MAY ask for a domain to be bound to a wallet (`requestDomain(domain, wallet)`), the domain in the canonical form a DNSSEC proof uses, with a deposit in USDC (`domain.deposit`, {{domain.deposit}}). A domain proven with DNSSEC can't be asked for; one bound by HTTP only once its binding has seasoned (item 6), for another wallet; one domain has one open request at a time. The request fixes its seed block, {{domain.seed_delay}} after the block that holds it (`domain.seed_delay`).
2. **Draw.** Once the seed block is mined, anyone MAY draw (`draw`). {{domain.witnesses:n}} witnesses (`domain.witnesses`) are drawn by the seed block's hash from the enlisted witnesses as they stood at the request, each with a chance in proportion to its pledge then: an amount the wallet names when it enlists, at most its own counted stake (R6.27), checked again at the draw and at its commit, so pledging less or splitting across wallets gains nothing: wallets whose own stake counts, that haven't left or been marked by a fraud proof, and that hold, and have let `Domains` take, an answer deposit (item 3). The requester, the wallet asked for, and any wallet that is an agent key of either, or has either as its agent key, are never drawn; for a re-check, neither are the first witnesses nor the first requester. A draw that finds too few in {{domain.max_probes:n}} tries (`domain.max_probes`) ends the request with its deposit returned. A seed block whose hash is gone (older than {{domain.draw_history}}, `domain.draw_history`, from EIP-2935) ends it with its deposit burned, so waiting never draws again.
3. **Attest.** Each drawn witness fetches the file and commits to the wallet it found, or to none, within {{domain.commit_window}} of the draw (`domain.commit_window`), posting an answer deposit of {{domain.stake}} of the pledge it was drawn with (`domain.stake`) in UNB from the wallet's own UNB, which `Domains` holds. Its stake must still count, and is never taken from. It reveals its answer once every witness has committed or the commit window is over, before {{domain.reveal_window}} more ends (`domain.reveal_window`). A witness that couldn't reach the site gives no answer: it loses nothing and isn't paid. Every witness that reveals is paid a fee in USDC (`domain.witness_fee`, {{domain.witness_fee}}) from the round's deposit, whatever it found.
4. **Bind.** When {{domain.majority:n}} reveals (`domain.majority`) name the wallet asked for, the domain is bound to it by HTTP, its shares are held for `escrow.wait`, the escrow it holds then is recorded as its backlog, and the deposit is returned less the fees. The answer deposits of the witnesses who named it stay held until the binding seasons (item 6); the others are returned at once. When fewer agree, the request fails and the rest of its deposit burns. In a first round or a re-check, when {{domain.majority:n}} or more reveals name one wallet, the *settled answer*, each reveal that names a different wallet loses a share of its answer deposit (`domain.minority_loss`, {{domain.minority_loss}}), burned, so answering the wallet asked for without fetching loses whenever the file names another; a reveal that found no file, and a witness that does not reveal, lose nothing. Every other answer deposit not held under item 6 is returned, and when no wallet has that many reveals, every answer deposit is returned (spec §87). A request whose majority agreed after a DNSSEC proof of the domain binds nothing, and its deposit is returned less the fees.
5. **Challenge.** Until the binding seasons ({{domain.seasoning}} from it, `domain.seasoning`), anyone MAY deposit {{domain.recheck:n}} times the largest answer deposit the first witnesses still hold, in UNB (`domain.recheck`), for a re-check by fresh witnesses (`recheck`), drawn and answering as in items 2 and 3; one at a time, and none once it has seasoned. While one is open, nothing is paid to the bound wallet. If `domain.majority` of its reveals don't name the bound wallet, the binding is overturned: the domain is unbound and its policy cleared, each first witness who named the wallet loses its answer deposit, {{fraud.reporter_share}} of what they lose goes to the challenger and the rest is burned, and the challenger has its deposit back less the fees. No bond is touched. Site shares paid to the wallet before an overturn stay paid; later shares follow the new result, and accrue to the escrow while the domain is unbound. Otherwise the binding stands and the challenger's deposit goes to the witnesses: the fees, then equal parts to the first witnesses whose answer deposits are still held. A DNSSEC proof overrides the binding at any time (R4.14).
6. **An HTTP-proven owner.** It is paid the shares earned after its binding: what accrued in the first `escrow.wait` is released to it once that has passed with no re-check open, and later shares are paid to it as lines are claimed. It MAY set a fee floor and delist its routes at once (R4.17). It MAY set an execute price (R4.11) or declare hosts (R2.27 (b)) only once its binding has stood `domain.seasoning` with no re-check open, or after a DNSSEC proof. It is never paid the backlog: that waits for a DNSSEC proof, which makes the domain's wallet a full owner and releases it under R4.14's wait.
7. **Release.** Both proofs release escrow through one function, `releaseEscrow`, and Settlement pays the site share wherever `Domains.payee` names, else into the escrow. `escrow.wait` applies to an HTTP binding's shares as to a DNSSEC proof's: a re-check after it no longer holds back what was paid. The answer deposits a bound request still holds are returned (`release`) once nothing can overturn it: the binding has seasoned with no re-check open, or the domain is no longer bound by that request.

*Informative.* Randomness on Arc, read from Arc testnet's and Arc mainnet's public RPC on 1 November 2026: `mixHash`, and so `prevrandao`, is zero in every block sampled; `parentBeaconBlockRoot` equals the parent's hash; and EIP-2935's history contract is deployed. So the seed is the hash of a block a fixed delay after the request: the requester can't know it when it asks, and whoever draws, whenever, draws the same witnesses. The bias left is the proposer's of that one block, which can try orderings of its transactions and pick a hash; using it needs a validator colluding with the claimer. The draw reads the witness list as it stood at the request, so a witness leaving the list after seeing the seed only takes itself out.

*Informative.* Independent, on chain, means distinct bonded wallets. A wallet has one bond (R6.1) and enlists once, so identities that share an owner wallet share its one place on the list. The off-chain payer audit that links payers (R5.18) isn't on chain, so an owner of several wallets gains nothing by splitting: the draw weighs counted stake, so its chance of a majority follows the share of enlisted stake it holds, however many wallets hold it, and each answer deposit is the same share of the stake behind it.

*Informative.* A false attestation is handled by the re-check, not as provable fraud (R6.15). A re-check is a majority's fetch, not a mechanical proof, and a fraud proof forfeits the whole bond: too much for an answer a cache, a site's own change or a split network can explain. The penalty is the answer deposit, held apart from the bond, so only a fraud proof forfeits a bond (R6.17). A witness's answer deposit is a share of its own counted stake, so a witness risks in proportion to its chance of being drawn. The request deposit and the witness fee are in USDC, because a requester may hold no stake and a fee pays for work.

**R4.16** What happens to escrow that is never claimed, {{escrow.unclaimed}}, is OPEN (owner). (whitepaper §11; Annex B)

**R4.17** A domain's verified owner, the wallet a DNSSEC proof (R4.14) or an HTTP binding (R4.15) names, MAY, with `setSitePolicy` on `Domains`, set a floor on the detail fee for its routes, set an execute price, delist its routes, or list the hosts its routes call (R2.27): at most {{routes.site_hosts_max:n}} entries, each an exact host name in lowercase ASCII (IDNA A-labels), optionally followed by a path prefix beginning with `/`, with no wildcards, as the contract checks. An HTTP-proven owner MAY set the floor and delist at once, and an execute price or hosts only once seasoned (R4.15 item 6). A policy is cleared when its domain's wallet changes or its binding is overturned. The default client honours the floor, the delisting and the hosts: it refuses an entry priced under the floor and says the floor; a delisted site's routes leave the live set (R3.36); a listed host is the site's own (R2.27 (b)). It reads a site's policy at most once an epoch, for each site it uses. *(contract stores; client honours)* (whitepaper §11, §17; spec §81)

**R4.32** A site MAY delist its routes without proving control of its domain. A client reads the robots rules (RFC 9309) of the host a route calls, and does not call a route whose path a group naming the product token `Unbrowse` disallows. It re-reads them at most {{routes.optout_recheck}} apart. Delisting this way needs no wallet and no DNSSEC, takes the route out of the live set for that client, and changes nothing about the site's escrow, whose release still needs a domain proof (R4.14, R4.15). *(client)* (spec §63)

*Informative.* Opting out should cost a site nothing, while releasing money to it needs proof of who controls the domain. Only a group naming `Unbrowse` counts here, not the `*` group: a call is made for a user, as a browser makes it. Learning a route also follows the site's robots rules (R2.12).

**R4.18** A site owner MAY list its own routes like any contributor; when its entries are picked it earns both the contributor's and the website's share. *(contract)* (whitepaper §11)

**R4.19** A contributor's reputation counts a use only on a domain whose escrow was claimed by a wallet other than the contributor's; a use on an unclaimed domain counts for nobody. *(client)* (spec §38.4 item five; A5; `Unb.own_domain_never_counts`, `Unb.unclaimed_domain_never_counts`)

### 4.5 Failed lines are free, within a cap

**R4.20** A failed line pays nobody and costs its payer nothing while the payer is within the free-failure cap: `f_j ≤ ρ·max(n_j, N)`, where, over the last {{refund.window}}, `n_j` is the payer's paid lines and `f_j` how many of them it marked failed, this one included; `ρ` = {{refund.max_fail_rate}} and `N` = {{refund.min_lines:n}}. No record is needed: a fresh payer fails for free at most `ρ·N` times before it has `N` lines. `N` is {{refund.min_lines:status}}; `ρ` is {{refund.max_fail_rate:status}}. *(contract)* (spec §70.1 item 2; `UnbLaunch.free_failure_costs_nothing`, `UnbLaunch.fresh_payer_free_failures`)

**R4.21** The contract keeps each payer's lines and failed lines over the window from the counts its vouchers carry (R3.13), and evaluates the cap at the start of the voucher's epoch, through `failFree(agentId, epoch)`, which servers also read before releasing a body. The counts are the payer's own, signed, and the chain can't check them, so a server refuses vouchers from a payer whose signed counts contradict the server's own receipts for that payer. A server is paid nothing for a free failure, so it gains by refusing. *(contract, client)* (spec §70.1 item 2, §76.2 item 5)

**R4.22** A failed detail line beyond the cap pays as a passed line, under this chapter's split. Within the cap the server, the contributor, the website, the platform and the burn are paid nothing. This replaces the earned refund right (spec §38, A23) and the burned serving share on a failed line (spec §51.1 item 2). *(contract)* (spec §70.1 item 2; `UnbLaunch.over_cap_failure_pays_in_full`)

**R4.23** Skill and execute lines follow the same cap: within it a failed line pays nothing; beyond it, it pays as a passed line. *(contract)* (spec §70.1 item 2)

**R4.24** A payer over the cap is still served at the listed price and pays every failed line in full until paid lines bring it back within the cap. The cap is never a ban. A payer pays by voucher. *(contract)* (spec §54.1, §70.1 item 2)

**R4.25** Paying for more lines never takes free failures away, and what a payer avoids by marking lines failed is bounded: `f_j·p ≤ ρ·max(n_j, N)·p`. At `ρ` = {{refund.max_fail_rate}} and `N` = {{refund.min_lines:n}}, nobody fails for free more than a share `ρ` of its lines once it has `N`, and a fresh payer at most `ρ·N` times. *(contract)* (`UnbLaunch.passed_lines_keep_free`, `UnbLaunch.free_failures_bounded`)

*Informative.* The Lean model takes lines and failures as given. It proves the cap's arithmetic, not the counts the contract reads from vouchers.

**R4.34** *(Proposed, spec §96.)* A failed line within the free-failure cap MAY be shown to the break contract for a break report, a void or a confirmation (R8.36 to R8.38). Showing it pays nobody, charges the payer nothing, spends no line and changes no count of R4.21; within the cap it can still not be claimed. This amends R4.20: it is the only path by which a free failure reaches the chain. *(contract)* (spec §96 R4.34)

### 4.6 The false-fail gate

**R4.26** Each payer's false-fail rate is estimated from public receipts by Dawid–Skene: each payer's error rates are fitted jointly with the latent truth of each route version. Clients and index nodes compute it. *(client)* (spec §47.1 item three)

**R4.27** A server or contributor that applies the gate MAY decline to serve a payer whose estimated false-fail rate is above `τ` = {{refund.false_fail_gate}}, or that has misreported a canary within the suspension period (`rating.canary_penalty`: {{rating.canary_penalty}}). `τ` is a {{refund.false_fail_gate:status}} default. The suspension after a canary misreport is OPEN (owner). *(client)* (spec §47.1 items two and three, §70.1 item 2; Annex B)

**R4.28** Removed (owner, 2 November 2026; spec §79). It let a server serve a payer over the gate only against a pay-on-fetch authorisation, which could not be marked failed. With no pay on fetch, a server that applies the gate declines (R4.27) or serves at the listed price.

**R4.29** The gate is not in the contract. The contract keeps only the cap `ρ` as a backstop: beyond it a failed line pays in full whatever the estimate, and the gate never grants free failures the contract would not. *(contract)* (spec §47.1 item three; `UnbLaunch.fail_backstop_whatever_estimate`, `UnbLaunch.fail_gate_within_cap`, `UnbLaunch.fail_over_tau_pays`)

### 4.7 Paying yourself

*Informative.* A wallet that pays for its own route from a second wallet gets back only the shares it owns. A contributor usually serves its own entries, so a wallet owning the route also gets the serving share back: it loses at least `s + q + b` of every fake fee (spec §51.1; `UnbLaunch.wash_route_and_server`). Owning the route with another node serving it, it loses at least `s + h + q + b`; owning and serving the route and owning the site, `q + b`; and the platform owning all of them still loses `b`, at least one unit a line. Paying yourself is never free (A16; `Unb.wash_route_only`, `Unb.wash_real_site`, `Unb.wash_own_site`, `Unb.wash_own_site_holders`, `Unb.wash_own_everything`, `Unb.wash_never_free`, `Unb.wash_repeated`).

*Informative.* The platform's share pays for the canaries (spec §47.1 item two). The split's shares do not change for it.

### 4.8 No pay on fetch

**R4.30** Removed (owner, 2 November 2026; spec §79). It let a payer pay a line at the moment of fetch with a USDC EIP-3009 `receiveWithAuthorization`, submitted by the serving node through `payOnFetch`, needing no deposit. A payer pays only by voucher against a deposit (R1.2, R3.13), and a payer with no deposit funds one (R1.29).

**R4.31** The protocol puts no x402 handshake on any path. An agent's call goes from its own machine to the site with no protocol payment on it; the only paid hop is a fetch between nodes that both run the protocol's client. A site that answers with HTTP status `402` and its own price is outside the protocol, which pays sites their share through escrow (R4.13). (spec §54.1 item 1)

### 4.9 Lines that count

**R4.33** A claimed passed line *counts* only if it pays at least the route fee, the fee the entry's signed listing sets for that payer (R2.14, R3.11), and at least {{fees.smallest_unit}}, USDC's smallest unit, so a zero-amount line never counts. A line that pays less is still claimed and paid as it says, but counts for nothing beyond its own payment: it releases no bounty stake (R8.26), is not one of a juror's distinct payers (R6.34), and is neither a serve nor a check that keeps route stake counting (R6.27). *(contract)* (spec §84 item D; audit `S-1`; `Unb.bounty_dust_line_never_counts`)

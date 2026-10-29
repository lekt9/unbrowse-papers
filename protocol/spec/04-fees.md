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

**R4.3** The serving share `h(p)` of a passed line is paid to the node the line names as its server (R3.14), often the contributor. On a failed line it is paid to nobody (R4.22). *(contract)* (A16; spec §47.2, §51.1 item 2)

**R4.4** The split is {{fees.contributor:status}}: fixed in the immutable contracts, and changed only by a new deployment that users choose to move to. That the website whose API a route calls has a share of every detail fee is permanent. *(contract)* (spec §47.2; whitepaper §7 constitution, §11)

**R4.5** Each share is paid in USDC to `getAgentWallet(agentId)` of its payee, except the website's share, which accrues to its domain's escrow (R4.13), and the burn share (R4.6). *(contract)* (spec §25.4, §41.1)

### 4.2 The burn

**R4.6** The burn share is paid in USDC into the contract's burn buffer at claim time. Once per epoch anyone MAY call `burnBatch`, which swaps the buffer for UNB through the routed pool, at most {{fees.burn_batch_max_share}} of the pool's USDC reserve at a time, and burns the UNB. What the cap leaves stays in the buffer for the next epoch. The caller is reimbursed from the buffer at gas plus the relayer margin (R1.7). The swap pays the pool fee ({{pool.fee}} at launch). The burn pays no one; no share is paid for holding UNB. *(contract)* (spec §41.1, §47.2, §63; whitepaper §11)

**R4.7** The burn is a buyback funded from fees and is disclosed as one. (spec §41.1)

**R4.8** The burn swap is batched once per epoch and sized against the pool's own reserves (R4.6), so no price feed is read and a claim of a few cents never pays for a swap of its own. Whether the batch also sets a minimum output is OPEN (owner). (spec §41.1, §63)

### 4.3 Skill calls and execute prices

**R4.9** A skill line or an execute line of price `p` is split `⌊φ_a·p⌋` to the skill's author or the site, `⌊φ_p·p⌋` to the platform, and the remainder to the burn, with `φ_a` = {{fees.skill_author}}, `φ_p` = {{fees.skill_platform}} and the burn at least {{fees.skill_burn}}. The parts add up to the price exactly. This split is {{fees.skill_author:status}}. *(contract)* (spec §33.1 item two, §47.2; A16; `Unb.call_split_conserves`, `Unb.call_burn_at_least_twentieth`)

**R4.10** A skill call is its own line, paid only when an agent fetches the skill's workflow definition. When no skill is used, nothing is paid for one, and the route's contributor keeps its full {{fees.contributor}} of the detail fee. *(contract)* (whitepaper §9, §11)

**R4.11** Only a site that has proved control of its domain (R4.14) MAY set an execute price, with `setSitePolicy`. Its share is paid to its wallet directly, with no escrow. The site enforces the price itself with the receipt rule: it admits agent traffic only with a signed receipt naming a paid execute. *(contract; site for enforcement)* (whitepaper §11, §14, §17)

### 4.4 Website escrow and domain claims

**R4.12** A website needs no bond to receive its share or its execute price. *(contract)* (A11; whitepaper §11)

**R4.13** For each claimed detail line on domain `d`, the contract adds the website's share to that domain's escrow: `E_d ← E_d + Σ_{r: d(r) = d} s(F_r)`. Skill calls are excluded. Escrow accrues whether or not the site has heard of the protocol. *(contract)* (A11; whitepaper §11)

**R4.14** A site owner claims its domain's escrow with `claimEscrow`, by an on-chain DNSSEC proof of a DNS record naming its wallet. After the escrow waiting period, {{escrow.wait}}, the accrued escrow is released to that wallet and later shares are paid to it directly. The waiting period is OPEN (owner). *(contract)* (A11; spec §27.8; whitepaper §11, §17; Annex B)

**R4.15** How a domain without DNSSEC proves control (for example a DNS record or a file at a well-known path) is OPEN (owner); its escrow waits until it can. (whitepaper §11; Annex D)

**R4.16** What happens to escrow that is never claimed, {{escrow.unclaimed}}, is OPEN (owner). (whitepaper §11; Annex B)

**R4.17** A verified owner MAY, with `setSitePolicy`, set a floor on the detail fee for its routes, set an execute price, delist its routes, or list the hosts its routes call (R2.27): at most {{routes.site_hosts_max:n}} entries, each an exact host name in lowercase ASCII (IDNA A-labels), optionally followed by a path prefix beginning with `/`, with no wildcards. The default client honours the floor and the delisting; a delisted route leaves the live set. *(contract stores; client honours)* (whitepaper §11, §17)

**R4.32** A site MAY delist its routes without proving control of its domain. A client reads the robots rules (RFC 9309) of the host a route calls, and does not call a route whose path a group naming the product token `Unbrowse` disallows. It re-reads them at most {{routes.optout_recheck}} apart. Delisting this way needs no wallet and no DNSSEC, takes the route out of the live set for that client, and changes nothing about the site's escrow, whose release still needs a domain proof (R4.14, R4.15). *(client)* (spec §63)

*Informative.* Opting out should cost a site nothing, while releasing money to it needs proof of who controls the domain. Only a group naming `Unbrowse` counts here, not the `*` group: a call is made for a user, as a browser makes it. Learning a route also follows the site's robots rules (R2.12).

**R4.18** A site owner MAY list its own routes like any contributor; when its entries are picked it earns both the contributor's and the website's share. *(contract)* (whitepaper §11)

**R4.19** A contributor's reputation counts a use only on a domain whose escrow was claimed by a wallet other than the contributor's; a use on an unclaimed domain counts for nobody. *(client)* (spec §38.4 item five; A5; `Unb.own_domain_never_counts`, `Unb.unclaimed_domain_never_counts`)

### 4.5 Failed lines and the refund right

**R4.20** A payer `j` holds the refund right `R(j)` when, over the last {{refund.window}}, `n_j ≥ N`, `S_j ≥ S`, `a_j ≥ A` and `f_j ≤ ρ·n_j`, where `n_j` is its paid lines, `f_j` how many of them it marked failed, `S_j` the distinct sites among them, `a_j` the epochs since its first line, `N` = {{refund.min_lines:n}}, `S` = {{refund.min_sites:n}}, `A` = {{refund.min_epochs}} and `ρ` = {{refund.max_fail_rate}}. The thresholds are {{refund.min_lines:status}}; the failure-rate cap is {{refund.max_fail_rate:status}}. *(contract)* (A23; spec §38.4 item one; `Unb.refundRight`)

**R4.21** The contract keeps each payer's record from claimed lines: first epoch, lines and failed lines as totals over the window, and sites counted up to `S`. It evaluates `R(j)` from the record at the start of the voucher's epoch, through `refundRight(agentId, epoch)`, which servers also read before releasing a body. *(contract)* (whitepaper §10, §17)

**R4.22** A failed detail line of price `p` from a payer that holds the right costs the payer only `h(p)`, and that part is swapped for UNB and burned (R4.6): the server, the contributor, the website and the platform are paid nothing. A failed line from a payer without the right pays as a passed line. Nobody is paid for a failure, and claiming one still costs the payer. Burning the serving share is a proposed detail; it replaces the rule that failed lines paid the holders (spec §47.2), superseded by spec §51. *(contract)* (A23; spec §51.1 item 2; `UnbLaunch.failed_line_pays_nobody`, `Unb.fresh_payer_pays_on_fetch`, `Unb.over_threshold_pays_on_fetch`, `Unb.failed_lines_pay_nothing`)

**R4.23** A failed skill or execute line from a payer with the right pays nothing; from a payer without it, it pays as a passed line. Whether this holds for execute lines is OPEN (owner): the Settlement interface applies R4.22 to every line, while whitepaper §10 makes an execute price payable only for a call that passed. (whitepaper §10, §17)

**R4.24** A payer without the record pays on fetch: every line pays in full, passed or failed. A payer over the cap steps back to pay on fetch, is still served at the listed price, and regains the right once paid lines bring its rate back to the cap or under. The right is never a ban. It pays by voucher, or by an authorisation at fetch (R4.30). *(contract)* (A23; spec §38.4 item one, §54.1)

**R4.25** Adding passed lines never removes the right, and while a payer holds it, what it avoids is bounded: `f_j·(p − h(p)) ≤ ρ·n_j·p`. *(contract)* (A23; `Unb.passed_lines_keep_right`, `Unb.refund_avoidance_bounded`)

*Informative.* The Lean model takes lines and failures as given; the contract checks the site count and age, which are not proved (A23).

### 4.6 The false-fail gate

**R4.26** Each payer's false-fail rate is estimated from public receipts by Dawid–Skene: each payer's error rates are fitted jointly with the latent truth of each route version. Clients and index nodes compute it. *(client)* (spec §47.1 item three)

**R4.27** Servers and contributors that apply the gate refuse the refund right to a payer whose estimated false-fail rate is above `τ` = {{refund.false_fail_gate}}, or that has misreported a canary within the suspension period (`rating.canary_penalty`: {{rating.canary_penalty}}); that payer pays on fetch with them. `τ` is a {{refund.false_fail_gate:status}} default. The suspension after a canary misreport is OPEN (owner). *(client)* (spec §47.1 items two and three; Annex B)

**R4.28** How a server or contributor that applies the gate makes a payer that holds the contract's right pay on fetch is not specified: the contract applies only `R(j)` at claim time (R4.21). An authorisation at fetch (R4.30) is a way to do it; whether a server may ask it of a payer that holds the right is OPEN (owner). (spec §47.1 item three, §54.2; whitepaper §17)

**R4.29** The gate is not in the contract. The contract keeps only the cap `ρ` as a backstop: over the cap the payer pays on fetch whatever the estimate, and the gate never grants a right the contract would not. *(contract)* (spec §47.1 item three; A23; `UnbLaunch.backstop_whatever_estimate`, `UnbLaunch.gate_within_contract`, `UnbLaunch.over_tau_pays_on_fetch`)

### 4.7 Paying yourself

*Informative.* A wallet that pays for its own route from a second wallet gets back only the shares it owns. A contributor usually serves its own entries, so a wallet owning the route also gets the serving share back: it loses at least `s + q + b` of every fake fee (spec §51.1; `UnbLaunch.wash_route_and_server`). Owning the route with another node serving it, it loses at least `s + h + q + b`; owning and serving the route and owning the site, `q + b`; and the platform owning all of them still loses `b`, at least one unit a line. Paying yourself is never free (A16; `Unb.wash_route_only`, `Unb.wash_real_site`, `Unb.wash_own_site`, `Unb.wash_own_site_holders`, `Unb.wash_own_everything`, `Unb.wash_never_free`, `Unb.wash_repeated`).

*Informative.* The platform's share pays for the canaries (spec §47.1 item two). The split's shares do not change for it.

### 4.8 Pay on fetch

**R4.30** A payer MAY pay a line at the moment of fetch with a USDC EIP-3009 `receiveWithAuthorization` it signs from its wallet, naming the Settlement contract as payee and the line's price as value. The serving node submits the authorisation with the line through `payOnFetch`. The contract pulls the USDC, pays the line at once in full under this chapter's split, and counts it in the payer's record as a paid line that can't be marked failed. The authorisation's nonce commits to the entry's content identifier, the payer, the server and a per-fetch value, so it pays for one fetch, and its `validBefore` is at most {{fees.fetch_authorisation}} after signing. The payer needs no deposit. *(contract)* (spec §54.1 item 2)

**R4.31** The protocol puts no x402 handshake on any path. An agent's call goes from its own machine to the site with no protocol payment on it; the only paid hop is a fetch between nodes that both run the protocol's client. A site that answers with HTTP status `402` and its own price is outside the protocol, which pays sites their share through escrow (R4.13). (spec §54.1 item 1)

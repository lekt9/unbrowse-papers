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

**R4.3** The serving share `h(p)` of a passed line is paid to the nodes the line names as its holders (R3.14), often the contributor. A failed line pays nobody (R4.20). *(contract)* (A16; spec §47.2, §51.1 item 2, §92 item D4)

**R4.4** The split is {{fees.contributor:status}}: fixed in the immutable contracts, and changed only by a new deployment that users choose to move to. That the website whose API a route calls has a share of every detail fee is permanent. *(contract)* (spec §47.2; whitepaper §7 constitution, §11)

**R4.5** Each share is paid in USDC to `getAgentWallet(agentId)` of its payee, except the website's share, which accrues to its domain's escrow (R4.13), and the burn share (R4.6). On a passed detail line, the contributor share is split between the contributor credited for the entry (R2.18) and the route's pool (R6.25). *(contract)* (spec §25.4, §41.1)

### 4.2 The burn

**R4.6** The burn share is paid in USDC into the contract's burn buffer at claim time, and so is the withheld part of each claim of a wallet that lists (R6.9). Once per epoch anyone MAY call `burnBatch`, which swaps the buffer for UNB through the routed pool, at most {{fees.burn_batch_max_share}} of the pool's USDC reserve at a time. It burns the UNB the burn shares bought and stakes the UNB the withheld parts bought for the wallets they came from (R6.9). What the cap leaves stays in the buffer for the next epoch, burn and withheld parts in proportion. A swap that can't run leaves the buffer as it is: no claim is ever paid in full because a swap failed. The caller is reimbursed from the buffer at gas plus the batch margin ({{fees.batch_margin}}, spec §79). The swap pays the pool fee ({{pool.fee}} at launch). The burn pays no one; no share is paid for holding UNB. Batching was chosen over a swap at each claim because it is cheaper: one swap an epoch, less gas and less price impact per swap, and a swap that can't run waits in the buffer. *(contract)* (spec §41.1, §47.2, §63, §70.1 item 5, §92 item D9; whitepaper §11)

**R4.7** The burn is a buyback funded from fees and is disclosed as one. (spec §41.1)

**R4.8** The burn swap is batched once per epoch and sized against the pool's own reserves (R4.6), so no price feed is read and a claim of a few cents never pays for a swap of its own. Whether the batch also sets a minimum output is OPEN (owner). (spec §41.1, §63)

### 4.3 Skill calls and execute prices

**R4.9** A skill line or an execute line of price `p` is split `⌊φ_a·p⌋` to the skill's author or the site, `⌊φ_p·p⌋` to the platform, and the remainder to the burn, with `φ_a` = {{fees.skill_author}}, `φ_p` = {{fees.skill_platform}} and the burn at least {{fees.skill_burn}}. The parts add up to the price exactly. This split is {{fees.skill_author:status}}. *(contract)* (spec §33.1 item two, §47.2; A16; `Unb.call_split_conserves`, `Unb.call_burn_at_least_twentieth`)

**R4.10** A skill call is its own line, paid only when an agent fetches the skill's workflow definition. When no skill is used, nothing is paid for one, and the route's contributor keeps the whole contributor share of {{fees.contributor}}, split under R6.25. *(contract)* (whitepaper §9, §11)

**R4.11** Only a site that has proved control of its domain with DNSSEC (R4.14) MAY set an execute price, with `setSitePolicy`. Its share is paid to its wallet directly, with no escrow. The site enforces the price itself with the receipt rule: it admits agent traffic only with a signed receipt naming a paid execute. *(contract; site for enforcement)* (whitepaper §11, §14, §17)

### 4.4 Website escrow and domain claims

**R4.12** A website needs no bond to receive its share or its execute price. *(contract)* (A11; whitepaper §11)

**R4.13** For each claimed detail line on domain `d`, the contract adds the website's share to that domain's escrow: `E_d ← E_d + Σ_{r: d(r) = d} s(F_r)`. Skill calls are excluded. Escrow accrues whether or not the site has heard of the protocol. *(contract)* (A11; whitepaper §11)

**R4.14** A site owner claims its domain's escrow with `claimEscrow`, by an on-chain DNSSEC proof of a TXT record at `_unbrowse.<domain>` naming its wallet. `escrow.wait` ({{escrow.wait}}) after a wallet is first proven, the accrued escrow is released to it (`releaseEscrow`) and later shares are paid to it directly. Only a proof signed later than the last one accepted may name another wallet, and the wait starts again for it. The wait is fixed when the contracts deploy (spec §83). *(contract)* (A11; spec §27.8, §83; whitepaper §11, §17; Annex B)

**R4.15** DNSSEC is the only domain proof in the first deployment. A domain without DNSSEC keeps accruing escrow (R4.13) until its owner proves it; a later deployment MAY add another proof, which peers move to by choice. *(contract)* (spec §81, §92 item D2)

**R4.16** What happens to escrow that is never claimed, {{escrow.unclaimed}}, is OPEN (owner). (whitepaper §11; Annex B)

**R4.17** A domain's verified owner, the wallet a DNSSEC proof names (R4.14), MAY, with `setSitePolicy` on `Domains`, set a floor on the detail fee for its routes, set an execute price, delist its routes, or list the hosts its routes call (R2.27): at most {{routes.site_hosts_max:n}} entries, each an exact host name in lowercase ASCII (IDNA A-labels), optionally followed by a path prefix beginning with `/`, with no wildcards, as the contract checks. A policy is cleared when its domain's wallet changes. The default client honours the floor, the delisting and the hosts: it refuses an entry priced under the floor and says the floor; a delisted site's routes leave the live set (R3.36); a listed host is the site's own (R2.27 (b)). It reads a site's policy at most once an epoch, for each site it uses. *(contract stores; client honours)* (whitepaper §11, §17; spec §81, §92 item D2)

**R4.32** A site MAY delist its routes without proving control of its domain. A client reads the robots rules (RFC 9309) of the host a route calls, and does not call a route whose path a group naming the product token `Unbrowse` disallows. It re-reads them at most {{routes.optout_recheck}} apart. Delisting this way needs no wallet and no DNSSEC, takes the route out of the live set for that client, and changes nothing about the site's escrow, whose release still needs a domain proof (R4.14). *(client)* (spec §63)

*Informative.* Opting out should cost a site nothing, while releasing money to it needs proof of who controls the domain. Only a group naming `Unbrowse` counts here, not the `*` group: a call is made for a user, as a browser makes it. Learning a route also follows the site's robots rules (R2.12).

**R4.18** A site owner MAY list its own routes like any contributor; when its entries are picked it earns both the contributor's and the website's share. *(contract)* (whitepaper §11)

**R4.19** A contributor's reputation counts a use only on a domain whose escrow was claimed by a wallet other than the contributor's; a use on an unclaimed domain counts for nobody. *(client)* (spec §38.4 item five; A5; `Unb.own_domain_never_counts`, `Unb.unclaimed_domain_never_counts`)

### 4.5 Failed lines are free

**R4.20** A line marked failed is never claimable: it pays nobody and costs its payer nothing. The contract refuses it in every claim (R3.22). Skill and execute lines follow the same rule. *(contract)* (spec §70.1 item 2, §92 item D4)

**R4.21** A server gates a payer on that payer's failures in the server's own receipts: it MAY refuse vouchers from a payer whose share of failed lines, among the lines the server served it, is above what the server accepts. *(client)* (spec §92 item D4)

*Informative.* Why a server follows R4.21. A failed line pays it nothing (R4.20), so serving a payer that marks lines failed costs it the serving for no fee, and refusing that payer gains. The server reads only receipts the payer signed to it, so the payer can't dispute them. A payer that marks working lines failed gets at most a few bodies free from each server before it is refused. The on-chain cap this replaces read the payer's own signed line count, which the contract can't check, so it bounded nothing (spec §92 item D4).

### 4.6 Paying yourself

*Informative.* A wallet that pays for its own route from a second wallet gets back only the shares it owns. A contributor usually serves its own entries, so a wallet owning the route also gets the serving share back: it loses at least `s + q + b` of every fake fee (spec §51.1; `UnbLaunch.wash_route_and_server`). Owning the route with another node serving it, it loses at least `s + h + q + b`; owning and serving the route and owning the site, `q + b`; and the platform owning all of them still loses `b`, at least one unit a line. Paying yourself is never free (A16; `Unb.wash_route_only`, `Unb.wash_real_site`, `Unb.wash_own_site`, `Unb.wash_own_site_holders`, `Unb.wash_own_everything`, `Unb.wash_never_free`, `Unb.wash_repeated`).

### 4.7 No x402 on the call path

**R4.31** The protocol puts no x402 handshake on any path. An agent's call goes from its own machine to the site with no protocol payment on it; the only paid hop is a fetch between nodes that both run the protocol's client. A site that answers with HTTP status `402` and its own price is outside the protocol, which pays sites their share through escrow (R4.13). (spec §54.1 item 1)

### 4.8 Lines that count

**R4.33** A claimed passed line *counts* only if it pays at least `max(f, u)`, where `f` is the detail fee Settlement holds for the entry's contributor (`setFee`, R3.30) and `u` is {{fees.smallest_unit}}, USDC's smallest unit, so a zero-amount line never counts. The contract reads no listing terms for it and sets no other minimum. A line that pays less is still claimed and paid as it says, but counts for nothing beyond its own payment: it releases no bounty stake (R8.26), and it is neither a serve nor a check that makes route stake count (R6.27). *(contract)* (spec §84 item D, §92 item D7; audit `S-1`; `Unb.bounty_dust_line_never_counts`)

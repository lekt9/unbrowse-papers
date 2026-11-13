## 4. Fee splits, website escrow and free failures

*Informative:* Every passed route fetch divides cleanly into three flows: rewarding the staked verifiers behind the route, compensating the website whose backend answered the call, and burning UNB. Failed calls are always free, so callers can try unfamiliar routes without risk; the cost is that a payer that marks working fetches failed is not stopped on chain (§4.4).

### 4.1 Three-way split of a passed fetch fee

**R4.1** *(contract)* A passed detail line of price `p` (in integer units of {{fees.smallest_unit}}) splits into `c(p) = ⌊φ_c · p⌋` for the route, `s(p) = ⌊φ_s · p⌋` for the website's domain escrow, `h(p) = ⌊φ_h · p⌋` for the server, `q(p) = ⌊φ_q · p⌋` for the platform, and `b(p) = p − c(p) − s(p) − h(p) − q(p)` for the UNB burn. The shares are `φ_c` = {{fees.contributor}}, `φ_s` = {{fees.website}}, `φ_h` = {{fees.server}}, `φ_q` = {{fees.platform}}, and `φ_b` = {{fees.burn}}. The route's share `c(p)` distributes according to `coin.fetch-pays` and `coin.split`.

*Informative:* Under `decide.one-part-to-stake` (10 November 2026), both the server share and the platform share of detail fees were set to zero and folded into the route share, leaving the route's staked holders as the sole earning counterparty alongside the website and the burn.

**R4.2** *(contract)* The integer shares sum to `p` with zero remainder lost, `b(p) ≥ φ_b · p`, and `b(p)` is at least one unit whenever `p > 0`, costing the route less than one smallest unit in floor rounding.

**R4.3** *(contract)* The serving share `h(p)` ({{fees.server}}) applies only to passed lines; a failed line pays zero to every party.

**R4.4** *(contract)* Fee shares are {{fees.contributor:status}} constants of the immutable contracts, changeable only by deploying a new contract suite that peers adopt voluntarily. Reserving a fee share for the target website is a permanent constitutional commitment (R10.5).

**execute.none** *(contract)* Websites set no per-call execute toll, no receipt line carries kind `execute`, and running a cached route is free; sites earn from route adoption via their {{fees.website}} escrow share (R4.1) while retaining full domain-policy controls (R4.17). Should execute tolls ever be introduced in a future deployment, the entire toll would go to the website (`decide.execute-to-site`).

**skills.none** *(contract)* Multi-site skill listings are omitted from the protocol: every listing names a concrete target domain, and no fee split exists for site-free calls.

**R4.31** The protocol places no `x402` payment handshake on HTTP calls to websites; agents call websites directly from their own machines, and any site returning HTTP `402` with its own payment terms operates outside this settlement layer.

### 4.2 Epoch-batched buy-and-burn

**R4.6** *(contract)* At claim time, each line's burn share `b(p)` accrues in USDC inside Settlement's burn buffer. Once per epoch, any caller MAY invoke `burnBatch`, swapping the buffered USDC for UNB through UNB's public pool (capped per batch at {{fees.burn_batch_max_share}} of the pool's USDC reserve, carrying any excess into the next epoch) and permanently burning the acquired UNB. The caller is reimbursed from the buffer for a fixed {{fees.batch_gas:n}} gas at the base fee plus a {{fees.batch_margin}} incentive margin, so no caller can raise its repayment by spending more, and the swap pays the pool's standard {{pool.fee}} fee. Burned UNB goes to nobody; passive UNB holders receive no fee distribution.

**R4.7** The burn is a deterministic fee-funded buyback and MUST be disclosed plainly as one rather than as a price floor.

**R4.8** Batching swaps once per epoch and sizing them against pool reserves (R4.6) avoids reading external price feeds and avoids charging swap gas on sub-cent claims. Settlement also refuses a swap whose own size would cost it more than {{fees.max_impact}} against the pool's steady price, which it reads from the pool itself (`decide.match-plan-answers`).

### 4.3 Permissionless website escrow and domain verification

**R4.12** *(contract)* Websites post zero bond to accrue or claim their fee share.

**R4.13** *(contract)* Every settled passed line on domain `d` credits `s(p)` USDC to `E_d`, that domain's on-chain escrow balance, whether or not the website operator has registered or heard of Unbrowse.

**R4.14** *(contract)* Domains with DNSSEC claim escrow trustlessly via `claimEscrow`, submitting an on-chain cryptographic proof of a signed `_unbrowse.<domain>` TXT record naming their payout wallet. After a fixed security wait of {{escrow.wait}} (`escrow.wait`), `releaseEscrow` transfers the accrued balance and routes subsequent shares directly to that wallet. Newer DNSSEC signatures can rotate the payout wallet (restarting the wait).

**decide.dnssec-only** *(contract)* A domain is bound to a payout wallet only by the DNSSEC proof of R4.14. There are no HTTP witnesses: no drawn committee of nodes fetches a file and votes, and there is no witness pledge, answer deposit, witness fee, re-check or seasoning. A domain without DNSSEC cannot be bound until its owner enables DNSSEC with its DNS provider; its share keeps accruing in escrow meanwhile, and nothing is lost by waiting. The witness path was the last place a committee of nodes decided something about money, and it carried weaknesses the contract could not close (a block proposer could grind the draw, and a pledge split across unlinked wallets bought extra seats). DNSSEC needs no third party: the contract verifies the DNS signature chain itself.

**R4.16** *(contract)* Unclaimed domain escrow {{escrow.unclaimed}}: nothing takes it, and a site claims it whenever it proves its domain (R4.14, `decide.match-plan-answers`).

**R4.17** *(both)* Verified domain owners (via R4.14 or R4.15) MAY call `setSitePolicy` on `Domains` to set a minimum USDC fee floor for their routes, delist all routes on their domain, or declare up to {{routes.site_hosts_max:n}} exact lowercase ASCII API hosts/path prefixes (no wildcards) for R2.27(b). Default clients refresh site policies for active domains once per epoch and enforce floors, delistings and host bindings automatically.

**R4.18** *(contract)* Website operators MAY publish routes for their own domains like any contributor, collecting their {{fees.website}} domain share alongside whatever their staked route coins earn (`coin.split`).

*Note:* Under `decide.split-by-stake`, listing confers no automatic contributor cut without staked coins.

**R4.19** *(client†)* Cross-site contributor reputation counts uses only on domains whose escrow was claimed by an independent wallet; unclaimed domains confer zero cross-site reputation, and self-owned domains boost only entries on that same domain.

**R4.32** *(client†)* Any website MAY opt out of Unbrowse calls immediately without a wallet or domain proof by disallowing user-agent token `Unbrowse` in standard `robots.txt` (RFC 9309). Compliant clients re-check `robots.txt` at least every {{routes.optout_recheck}} and stop calling disallowed paths, leaving any accrued escrow untouched.

### 4.4 Failed fetches are free

**decide.failed-fetch-always-free** *(contract)* A failed fetch never costs its payer anything, whatever share of its fetches fail. Settlement charges no failed line and pays nobody for one, and it keeps no count of a payer's failures. There is no free-failure cap: its rate (`refund.max_fail_rate`, {{refund.max_fail_rate}}), floor (`refund.min_lines`, {{refund.min_lines}}), window (`refund.window`, {{refund.window}}) and value limit (`refund.fail_value`, {{refund.fail_value}}) are removed, along with R4.20 to R4.25 and `decide.fail-value-five`. This replaces the cap adopted in §70.1 item 2 and changes R10.4 and R10.11. Proved: a failed line is charged nothing whatever the history (`UnbLaunch.free_failure_costs_nothing`), a payer is charged exactly its passed lines (`UnbLaunch.charge_is_passed_lines`), and a payer that always signs fail pays nothing (`UnbLaunch.always_fail_pays_nothing`).

*Why:* a payer that hits a broken route many times did nothing wrong, yet the cap charged it in full for failures past a quarter of its paid lines. The owner decided on 12 November 2026 that failed fetches stay free regardless of the failure rate.

*What it costs:* the payer's own client signs pass or fail, so a payer that signs every fetch failed gets every answer unpaid and keeps the body, and nothing on chain bounds it (`attack.fail-keep-body`). The owner accepted this cost over three alternatives: servers reading an on-chain failure record, a dispute raised by the server, and a higher cap.

*What it costs the payer:* a failed line pays no fee, so it buys the payer none of the entry's coin (`coin.fetch-buys`), and a wallet with no passed counting line has not checked the entry, so coin it buys on the curve earns nothing (`coin.check`) and stays out of counted stake (`rank.counted-stake`). A payer that wants to hold the entry's coin therefore pays for its fetch; the attack pays only a payer that wants the answer and no stake, by one fee per body.

*Kind and why a peer follows it:* the money part is in the contract, which never charges a failed line, so no client version can make a failed line cost its payer anything or pay anyone. Declining a payer (R4.27) is a client choice: a server earns nothing from a payer that always signs fail, so each server gains by refusing such a payer, and a server that keeps serving it only loses its own bandwidth. While some peers still run a client that counts failures against the old cap, they can only refuse a payer earlier; no peer can charge for a failure, because the contract has no path that does. The rule binds only a deployment built with it: a Settlement already deployed with the cap keeps charging over-cap failures, so peers get the rule by moving to the new deployment, as with every contract change (`deploy.new`).

**R4.26** *(client†)* A serving peer MAY estimate a payer's false-failure rate from the lines it served that payer and the receipts it holds itself. The chain records no failures for it to read.

**R4.27** *(client†)* Serving peers MAY decline requests from payers whose estimated false-failure rate exceeds `τ` = {{refund.false_fail_gate}} ({{refund.false_fail_gate:status}}) or who misreported a canary within `rating.canary_penalty` ({{rating.canary_penalty}}, open). Each server sets its own policy; declining is not a network rule.

**R4.29** *(contract)* Settlement enforces nothing about failures: it charges no failed line and keeps no failure count. The false-failure gate of R4.27 is only a client filter: whatever a server estimates, it can decline a payer but never charge it for a failed line (`UnbLaunch.fail_gate_never_charges`).

### 4.5 Counting lines

**R4.33** *(contract)* A settled passed line **counts** for protocol state transitions only if it paid at least the entry's listed price for that caller (R2.14, R3.11) and at least {{fees.smallest_unit}}, preventing zero-price or discounted dust lines from gaming state. Sub-price lines still transfer their stated USDC, and their route share still buys the coin for the caller (`coin.fetch-buys`), but they do nothing else: they record no verification check (`coin.check`), unlock no bounty (`coin.bounty-confirm`, `coin.bounty-by-use`), and maintain no counted stake (`rank.counted-stake`). A line paid by the entry contributor's own party (`decide.own-use-earns-no-bounty`) counts for nothing either, since a check needs another identity (`coin.check`).

*Note:* R4.33's references to retired bounty stakes (R8.26), jurors (R6.34) and route pools (R6.27) are replaced by the route-coin rules above.

## 4. Fee splits, website escrow and free-failure bounds

*Informative:* Every passed route fetch divides cleanly into three flows: rewarding the staked verifiers behind the route, compensating the website whose backend answered the call, and burning UNB. Failed calls are free up to a strict mathematical ceiling so callers can try unfamiliar routes without risk while dishonest callers cannot drain recipes for free.

### 4.1 Three-way split of a passed fetch fee

**R4.1** *(contract)* A passed detail line of price `p` (in integer units of {{fees.smallest_unit}}) splits into `c(p) = ⌊φ_c · p⌋` for the route, `s(p) = ⌊φ_s · p⌋` for the website's domain escrow, `h(p) = ⌊φ_h · p⌋` for the server, `q(p) = ⌊φ_q · p⌋` for the platform, and `b(p) = p − c(p) − s(p) − h(p) − q(p)` for the UNB burn. The shares are `φ_c` = {{fees.contributor}}, `φ_s` = {{fees.website}}, `φ_h` = {{fees.server}}, `φ_q` = {{fees.platform}}, and `φ_b` = {{fees.burn}}. The route's share `c(p)` distributes according to `coin.fetch-pays` and `coin.split`.

*Informative:* Under `decide.one-part-to-stake` (10 November 2026), both the server share and the platform share of detail fees were set to zero and folded into the route share, leaving the route's staked holders as the sole earning counterparty alongside the website and the burn.

**R4.2** *(contract)* The integer shares sum to `p` with zero remainder lost, `b(p) ≥ φ_b · p`, and `b(p)` is at least one unit whenever `p > 0`, costing the route less than one smallest unit in floor rounding.

**R4.3** *(contract)* The serving share `h(p)` ({{fees.server}}) applies only to passed lines or over-cap failures (R4.22); within-cap failed lines pay zero to every party.

**R4.4** *(contract)* Fee shares are {{fees.contributor:status}} constants of the immutable contracts, changeable only by deploying a new contract suite that peers adopt voluntarily. Reserving a fee share for the target website is a permanent constitutional commitment (R10.5).

**execute.none** *(contract)* Websites set no per-call execute toll, no receipt line carries kind `execute`, and running a cached route is free; sites earn from route adoption via their {{fees.website}} escrow share (R4.1) while retaining full domain-policy controls (R4.17). Should execute tolls ever be introduced in a future deployment, the entire toll would go to the website (`decide.execute-to-site`).

**skills.none** *(contract)* Multi-site skill listings are omitted from the protocol: every listing names a concrete target domain, and no fee split exists for site-free calls.

**R4.31** The protocol places no `x402` payment handshake on HTTP calls to websites; agents call websites directly from their own machines, and any site returning HTTP `402` with its own payment terms operates outside this settlement layer.

### 4.2 Epoch-batched buy-and-burn

**R4.6** *(contract)* At claim time, each line's burn share `b(p)` accrues in USDC inside Settlement's burn buffer. Once per epoch, any caller MAY invoke `burnBatch`, swapping the buffered USDC for UNB through UNB's public pool (capped per batch at {{fees.burn_batch_max_share}} of the pool's USDC reserve, carrying any excess into the next epoch) and permanently burning the acquired UNB. The caller is reimbursed from the buffer for gas plus a {{fees.batch_margin}} incentive margin, and the swap pays the pool's standard {{pool.fee}} fee. Burned UNB goes to nobody; passive UNB holders receive no fee distribution.

**R4.7** The burn is a deterministic fee-funded buyback and MUST be disclosed plainly as one rather than as a price floor.

**R4.8** Batching swaps once per epoch and sizing them against pool reserves (R4.6) avoids reading external price feeds and avoids charging swap gas on sub-cent claims (whether `burnBatch` also enforces a minimum slippage parameter remains open).

### 4.3 Permissionless website escrow and domain verification

**R4.12** *(contract)* Websites post zero bond to accrue or claim their fee share.

**R4.13** *(contract)* Every settled passed line on domain `d` credits `s(p)` USDC to `E_d`, that domain's on-chain escrow balance, whether or not the website operator has registered or heard of Unbrowse.

**R4.14** *(contract)* Domains with DNSSEC claim escrow trustlessly via `claimEscrow`, submitting an on-chain cryptographic proof of a signed `_unbrowse.<domain>` TXT record naming their payout wallet. After a fixed security wait of {{escrow.wait}} (`escrow.wait`), `releaseEscrow` transfers the accrued balance and routes subsequent shares directly to that wallet. Newer DNSSEC signatures can rotate the payout wallet (restarting the wait) and immediately supersede any HTTP witness binding (R4.15).

**R4.15** *(both: contract state machine + client HTTP fetch)* Domains without DNSSEC prove control through randomly drawn HTTP witnesses checking `https://<domain>/.well-known/unbrowse-escrow` for `wallet=0x<address>`. The `Domains` contract manages deposits, random witness draws, commit-reveal voting, challenges and payouts, placing only witness answer deposits at risk:

1. **Request.** Anyone MAY call `requestDomain(domain, wallet)` with an anti-spam USDC deposit (`domain.deposit`: {{domain.deposit}}), provided the domain is not DNSSEC-proven and has no unseasoned HTTP request open. The request locks its randomness seed block {{domain.seed_delay}} (`domain.seed_delay`) ahead.
2. **Draw.** Once the seed block is mined (and before EIP-2935 block-hash history expires after {{domain.draw_history}}, `domain.draw_history`, which burns stale requests to prevent selective redrawing), anyone calls `draw` to select {{domain.witnesses:n}} witnesses (`domain.witnesses`) weighted by enlisted pledge, excluding parties linked to the requester, target wallet or prior round. If fewer than {{domain.witnesses:n}} eligible witnesses are found within {{domain.max_probes:n}} probes (`domain.max_probes`), the request cancels and refunds its deposit.
3. **Commit and reveal.** Within {{domain.commit_window}} (`domain.commit_window`), each drawn witness fetches the well-known file over HTTPS and commits a hash of the wallet found (or none) alongside an answer deposit of {{domain.stake}} (`domain.stake`) of its pledge in UNB. Once commits close, witnesses reveal within {{domain.reveal_window}} (`domain.reveal_window`). Unreachable sites may be skipped with zero penalty and zero fee; every revealing witness earns {{domain.witness_fee}} (`domain.witness_fee`) in USDC from the request deposit regardless of outcome.
4. **Binding and minority slash.** If at least {{domain.majority:n}} reveals (`domain.majority`) confirm the requested wallet, the domain binds to that wallet (holding shares for `escrow.wait` and isolating pre-binding backlog for DNSSEC only) and refunds the request deposit net of witness fees; otherwise the remainder of the request deposit burns. Whenever {{domain.majority:n}} or more witnesses agree on a single wallet, witnesses naming a conflicting wallet forfeit {{domain.minority_loss}} (`domain.minority_loss`) of their answer deposit to the burn, while "no file found" reveals forfeit nothing.
5. **Challenge during seasoning.** For {{domain.seasoning}} (`domain.seasoning`) after binding, anyone MAY stake {{domain.recheck:n}}× (`domain.recheck`) the largest held witness deposit in UNB to trigger a fresh witness re-check (pausing payouts). If {{domain.majority:n}} re-check reveals disagree with the bound wallet, the binding and its policy clear, initial affirmative witnesses forfeit their answer deposits (split between challenger reward and burn), and the challenger recovers its stake net of fees; otherwise the binding stands and the challenger's stake pays the round's fees and rewards the initial witnesses.
6. **HTTP-bound rights.** An HTTP-bound owner collects post-binding shares (after `escrow.wait`) and MAY set a fee floor or delist routes immediately (R4.17), unlocking custom host declarations (R2.27(b)) only after `domain.seasoning` passes unchallenged. Pre-binding escrow backlog releases exclusively to cryptographic DNSSEC proofs (R4.14).
7. **Final release.** Both verification paths settle via `releaseEscrow`, returning held witness answer deposits (`release`) once seasoning completes unchallenged or DNSSEC supersedes the binding.

*Note:* R4.15 originally drew witnesses from bonded route stakers (R6.27) and used `param.fraud.reporter_share` for challenger rewards. With both superseded (`coin.check`, `fraud.none`), witness eligibility and backing (`open.witness-backing`) plus challenger reward shares are open items in Annex B.

**R4.16** Disposition of long-unclaimed domain escrow ({{escrow.unclaimed}}) is open (`open`).

**R4.17** *(both)* Verified domain owners (via R4.14 or R4.15) MAY call `setSitePolicy` on `Domains` to set a minimum USDC fee floor for their routes, delist all routes on their domain, or declare up to {{routes.site_hosts_max:n}} exact lowercase ASCII API hosts/path prefixes (no wildcards) for R2.27(b). Default clients refresh site policies for active domains once per epoch and enforce floors, delistings and host bindings automatically.

**R4.18** *(contract)* Website operators MAY publish routes for their own domains like any contributor, collecting their {{fees.website}} domain share alongside whatever their staked route coins earn (`coin.split`).

*Note:* Under `decide.split-by-stake`, listing confers no automatic contributor cut without staked coins.

**R4.19** *(client†)* Cross-site contributor reputation counts uses only on domains whose escrow was claimed by an independent wallet; unclaimed domains confer zero cross-site reputation, and self-owned domains boost only entries on that same domain.

**R4.32** *(client†)* Any website MAY opt out of Unbrowse calls immediately without a wallet or domain proof by disallowing user-agent token `Unbrowse` in standard `robots.txt` (RFC 9309). Compliant clients re-check `robots.txt` at least every {{routes.optout_recheck}} and stop calling disallowed paths, leaving any accrued escrow untouched.

### 4.4 Bounded free failures

**R4.20** *(contract)* Failed fetches pay nobody and cost the caller nothing while the caller stays within its rolling free-failure allowance: `f_j ≤ ρ · max(n_j, N)` over the past {{refund.window}}, where `n_j` counts claimed passed lines paying at least their listed fee, `f_j` counts failed lines including the current one (R4.21), `ρ` = {{refund.max_fail_rate}} ({{refund.max_fail_rate:status}}), and `N` = {{refund.min_lines:n}} ({{refund.min_lines:status}}). A brand-new wallet with zero history therefore receives at most `ρ · N` (five) free failures before paying.

**R4.21** *(both)* To prevent callers from inflating `n_j` with unsubmitted self-vouchers, Settlement counts `n_j` strictly from lines settled in closed epochs (`failFree(agentId, epoch)`), while taking `f_j` as the maximum of voucher-declared and settled failures. Servers MAY submit within-cap failed lines at zero payout solely to record unreported failures on chain, and refuse vouchers whose failure counters contradict local receipts or exceed remaining deposit coverage (R3.11).

**R4.22** *(contract)* Once a caller exceeds `ρ · max(n_j, N)`, each additional failed line settles at full price under R4.1's split until new paid passes restore headroom.

**R4.24** *(contract)* Exceeding the free-failure allowance never bans a caller; over-cap callers continue fetching normally and simply pay for failures until their ratio drops back below `ρ`.

**R4.25** *(contract)* Paying for additional passed lines monotonically increases or preserves free-failure allowance, and total fees avoided through failure marks over any window are strictly bounded by `ρ · max(n_j, N) · p`.

**R4.26** *(client†)* Clients and indexers estimate each payer's false-failure rate off chain from public receipt patterns via joint Dawid-Skene expectation-maximisation across payers and route versions.

**R4.27** *(client†)* Serving peers MAY optionally decline requests from payers whose estimated false-failure rate exceeds `τ` = {{refund.false_fail_gate}} ({{refund.false_fail_gate:status}}) or who misreported a canary within `rating.canary_penalty` ({{rating.canary_penalty}}, open).

**R4.29** *(contract)* The statistical false-failure gate (R4.27) is purely an optional client filter; on chain, Settlement enforces only the deterministic `ρ` cap.

### 4.5 Counting lines

**R4.33** *(contract)* A settled passed line **counts** for protocol state transitions only if it paid at least the entry's listed price for that caller (R2.14, R3.11) and at least {{fees.smallest_unit}}, preventing zero-price or discounted dust lines from gaming state. Sub-price lines still transfer their stated USDC and do nothing else: they record no verification check (`coin.check`), unlock no bounty (`coin.bounty-confirm`, `coin.bounty-by-use`), and maintain no counted stake (`rank.counted-stake`).

*Note:* R4.33's references to retired bounty stakes (R8.26), jurors (R6.34) and route pools (R6.27) are replaced by the route-coin rules above.

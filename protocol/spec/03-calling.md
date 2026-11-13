## 3. Discovery, calling and settlement claims

*Informative:* Calling a route happens entirely off the blockchain in milliseconds. Payment vouchers sign cumulative off-chain receipts in USDC, mechanical code checks verify whether the website returned real data before a fee becomes payable, and batch claims settle balances asynchronously on Arc.

### 3.1 Candidate discovery and selection

**R3.1** *(client†)* Given a task intent, an agent's node resolves candidates in order of lowest cost and latency: first its local cache of already-fetched routes; second, peer listings for the target domain via the hash table (R7.21) or an untrusted index node when no domain is known (R3.2); and finally, a live local browser walk if no network entry succeeds, publishing any newly learned route afterward (R2.15).

**R3.2** *(client†)* Candidate resolution proceeds through four deterministic stages: domain/URL scoping, hybrid lexical and embedding recall merged via reciprocal rank fusion, collateral-and-market ranking (`rank.score`), and local LLM tie-breaking only when top candidates score nearly identically. Because the ranking formula is versioned in this specification, any two clients viewing the same registry state compute identical rankings.

*Note:* R3.2 previously referenced an earlier energy score and skill recall, superseded by `rank.pick` and `skills.none`.

**R3.3** *(client†)* Clients filter out any listing priced above the agent's task budget `p̄` or above the owner's automatic per-fetch cap ({{agent.max_fetch}} by default).

*Note:* Deterministic `argmin` selection in R3.3 was replaced by proportional `rank.pick`.

**R3.4** *(client†)* To overcome cold-start bias so superior new routes can prove themselves, {{ranking.exploration_share}} of picks (`ε`) on every public, read-only intent are allocated to unverified entries (R3.36), drawn uniformly among them, since selection reads no identity weight (`decide.users-stake-no-weight`). A failed exploration pick costs the caller nothing (`decide.failed-fetch-always-free`). Exploration picks NEVER fire on state-changing (R1.25) or signed-in calls. When no unverified candidate exists, every pick follows `rank.pick`.

*Note:* R3.4 previously weighted the exploration draw by contributor reputation.

**R3.6** *(client†)* Entries whose credited wallet has exhausted its daily fee capacity (R6.12) are skipped for paid picks until the next epoch.

**R3.7** *(client†)* Clients treat both index nodes and domain DHT providers (R7.21) as untrusted transport: every returned candidate MUST carry its contributor signature and Merkle root inclusion proof, and the client recomputes rankings locally. Querying multiple providers or inspecting root leaf lists exposes censorship omissions.

**R3.36** *(client†)* Clients expose all live entries for a route rather than hiding alternatives. Entries with fewer than {{ranking.unverified_uses:n}} counted uses (R5.18) carry an *unverified* tag; dark entries in backoff (R7.12) appear as unavailable; and domain-delisted routes (R4.17) are excluded completely.

**R3.37** *(client†)* An agent MAY explicitly request a specific unverified entry by ID or fall back to one after ranked entries fail, subject to the same host-binding guards (R2.27, R2.28) and write restrictions (R1.25).

### 3.2 Fetching and caching recipe bodies

**R3.9** *(client†)* A client always takes the expected content hash from the contributor-signed, root-verified listing, never from the serving peer. Upon downloading the body (R7.1), it hashes the bytes locally and drops any mismatch without paying; an unanswered request records a failed attempt and moves to the next candidate (R3.19, R7.9).

**R3.10** *(client†)* To fetch a missing recipe body, the client signs a USDC payment voucher covering the listed detail fee and sends it to a provider, which releases the bytes upon verifying voucher solvency (R7.5). When all listed entries fail to serve or pass, the node falls back to its browser and learns a fresh route (R7.17).

**R3.11** *(client†)* Before releasing a recipe body, a serving peer checks via any Arc RPC that the voucher covers the applicable price schedule, the payer's deposit is funded without a draining withdrawal pending, the spending key is valid and within cap. The chain keeps no failure count; a peer MAY apply its own policy from what it saw itself (R4.26, R4.27).

**R3.12** *(client†)* Once fetched, a working recipe body is cached locally and reused across unlimited future tasks with zero additional protocol fees for as long as that version continues working.

### 3.3 Off-chain EIP-712 vouchers and receipt lines

**R3.13** *(contract)* Payment vouchers are `EIP-712` typed messages signed by an authorised spending key or wallet key (R1.20): `Voucher { payer, agent, epoch, cumulative, lines, passedLines, receiptRoot, sig }`, where `receiptRoot` commits to a Merkle tree of individual receipt lines and `lines`/`passedLines` expose the payer's aggregate pass rate publicly without writing per-call transactions on chain.

**R3.14** *(contract)* Each voucher leaf is `Line { index, entryId, amount, passed, holders, bounty }`. Every line is a detail fee (`execute.none`, `skills.none`), so it carries no kind, and the contract reads the author and the site from the entry's credited listing (R2.18). `holders` names the nodes that served the use; the first is the line's server. No field marks an unanswered try: a failed line is free and its failure is reported off chain (`decide.failed-fetch-always-free`, `decide.failures-reported-off-chain`). `bounty` is carried in the leaf and read by no contract, since bounties release by confirmation and by use (`coin.bounty-confirm`, `coin.bounty-by-use`). One fetch produces one receipt line.

*Note:* R3.14 previously carried `kind`, `author`, `domainHash`, `server` and `unanswered` in the leaf.

**R3.15** *(contract)* Before a fetch, the payer's node reserves room for its line under the key's cap and the deposit; after the call it writes one line with the outcome, passed or failed. Once signed as passed, a line remains permanently claimable regardless of later vouchers.

*Note:* R3.15 previously appended a pending line at fetch time and signed the outcome in the next voucher. The pending line protected a server only while a failure could cost its payer; a failed line is now free whatever the payer signs (`decide.failed-fetch-always-free`).

**R3.16** Reconciling immediate payee claims (which reveal `passed` on chain) with epoch commit-reveal reporting (R5.7) remains open (`open`).

### 3.4 Mechanical call verification

**R3.17** *(client†)* Payment depends on deterministic verification in the caller's client rather than human ratings. A call is signed `passed` if and only if: (a) HTTP status matches the route's declared success codes (`2xx` default); (b) the final URL after redirects stays on a bound host (R2.27) rather than a login or challenge page; (c) the payload validates strictly against the response schema with all required fields present; (d) at least one declared result field is non-null (unless emptiness is explicitly permitted); and (e) on signed-in or state-changing calls, the sorted path-and-type structural hash matches. Any violation marks the line `failed`.

**R3.18** *(client†)* A node MAY additionally ask its local model whether a mechanically valid response genuinely answers the user's intent; the model can only downgrade a pass to a failure, never override a failed code check, and private signed-in payloads never leave the machine for checking.

**R3.19** *(client†)* When a candidate fails to serve bytes or fails R3.17, the client marks the line failed (free to the caller, `decide.failed-fetch-always-free`), steps to the next-ranked candidate, and launches its local browser only after candidates are exhausted.

**R3.21** *(client†)* The mechanical check of R3.17 governs settlement with zero subjective ratings. State-changing routes run an asynchronous read-back check (R5.6) for local verification without reversing settled claims.

### 3.5 Batch claims and gasless earner backstop

**R3.22** *(both)* Payees settle directly against payer deposits via `claim` or `claimBatch`, submitting receipt lines, Merkle proofs, the payer's voucher signature, and (on an entry's first ever claim, R2.18) its signed listing and root proof. If a payee has not claimed a line halfway through the claim window, the **payer's own node** submits the claim as a backstop (`showAndClaim`), guaranteeing that contributors with zero gas still get paid; servers refuse new vouchers from payers with overdue backstop claims.

**R3.23** *(contract)* Each claimable line settles at most once from the payer's USDC deposit under chapter four and `coin.fetch-pays`, reverting on replay. Total payouts across any sequence or ordering of claims never exceed signed obligations or available deposit balances, and fully funded passed lines always pay in full.

**R3.24** *(contract)* Settled claims are final and non-reversible.

**R3.25** *(contract)* Settlement keeps no on-chain counters of a payer's lines, failures, domains or first active epoch, and none of an entry's serves (`decide.match-plan-answers`): no rule reads them since failed fetches went free (`decide.failed-fetch-always-free`), and each would cost gas on every claim.

**R3.28** *(contract)* Settlement accepts a voucher's lines through {{claims.window}} after the voucher's epoch and refuses them after (`decide.match-plan-answers`). The window stays below the withdrawal delay ({{time.withdrawal_delay}}, R1.27), so every claim lands before a withdrawal requested in the voucher's epoch can complete.

### 3.6 Open dollar pricing

**R3.29** *(contract)* All fetch prices, deposits, caps, vouchers and claims are denominated and settled strictly in USDC with no price oracle on the payment path.

**R3.30** Each contributor sets the USDC price of its own entry freely, bounded below only by USDC's smallest unit ({{fees.smallest_unit}}).

**R3.31** *(client†)* A listing MAY carry a price schedule in place of one price, varying transparently with a caller's public on-chain age; clients evaluate candidates using the price applicable to themselves. No schedule reads a failure rate, since the chain keeps no failure count (`decide.failed-fetch-always-free`).

**R3.32** *(both)* Verified domain owners MAY publish a minimum detail-fee floor for routes calling their domain via `setSitePolicy`, honoured by default clients.

**R3.33** *(client†)* The protocol and client software suggest no default route price, allowing equivalent routes to compete prices down freely. Public documentation states who sets prices and the {{fees.smallest_unit}} technical minimum rather than quoting fixed call prices. A node whose owner has set no price lists at {{fees.suggested_detail}}, a starting point the owner may change at any time (`decide.match-plan-answers`).

**R3.34** *(client†)* Searching for listings and executing cached routes against websites are both free (`execute.none`).

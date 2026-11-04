## 3. Calling and paying

### 3.1 Finding an entry

**R3.1** An agent with an intent tries, in order: its own cache and its own routes; the listings for the intent's site, found through the hash table (R7.21), or an index node when the intent names no site, through candidate selection (R3.3); and its own browser, through the node. A route learned in the browser is listed as a new entry (R2.15). *(client)* (whitepaper §3, §10)

**R3.2** Candidate selection runs in four stages: scope (domain or URL match), recall (BM25 and embeddings, merged by reciprocal rank fusion, over routes and skills), rank (the energy score of A9) and tie-break (a judge model, only when the top candidates are close). Candidates below a confidence threshold are dropped. The ranking function is part of this specification and is versioned, so two clients holding the same registry and the same intent rank the same way. *(client)* (whitepaper §10)

**R3.3** Among recalled candidates `C(x)` for intent `x` whose price fits the agent's budget `p̄`, the client picks `r* = argmin_{r ∈ C(x), p_r ≤ p̄} E(x, r)`. The client never pays more than the agent's maximum price. *(client)* (A8, A9)

**R3.4** On every intent, whether or not a working entry exists, an exploration share `ε` of picks ({{ranking.exploration_share}}) goes to unverified entries (R3.36), in proportion to their contributor's reputation. A failed exploration pick costs the payer nothing (R4.20). Exploration picks are never made on an entry that changes state (R1.25) or needs a sign-in. When an intent has no unverified entry, every pick follows R3.3 and R3.8. *(client)* (A8; spec §38.4 item five, §61, §92 item D4; Annex B)

**R3.5** No rule reads stake or bonds when ranking or picking an entry or a server. Stake never enters `E`. *(client)* (A8; whitepaper §7 constitution; `Unb.pick_ignores_stake`)

**R3.7** A client that queries an index node treats it as untrusted: every candidate MUST come with its signed listing, and the client re-ranks the top candidates itself with the reputation and prices it reads. Querying a second index node, or checking a root's leaf list, catches omissions. The same holds for a site's providers (R7.21). *(client)* (whitepaper §10; spec §53.1 item 2)

**R3.8** Among the entries of one route, the default pick follows the weighted pass rate with an incumbent prior, never volume or pick share. *(client)* (A8; spec §47.1 item seven)

**R3.36** A client shows every live entry of a route, not only the default, with the default first. An entry with fewer than {{ranking.unverified_uses:n}} counted uses (R5.18) is tagged unverified. An entry off the ranking (R7.12) is shown as unavailable and is not called. An entry ended by a fraud proof (R6.16), or on a route its site has delisted (R4.17), is not live and is not shown as callable. *(client)* (spec §61)

**R3.37** An agent MAY call an unverified entry by naming it, or on a retry after the default failed. A client calls an unverified entry that changes state (R1.25) only when the agent names it, never as an exploration pick or a retry. Like every entry, an unverified one is called only under R2.28: a call that needs a sign-in goes only to hosts bound to the site (R2.27). Evidence from these uses counts under R5.18 like any other. *(client)* (spec §61)

*Informative.* An agent gains from a route only when `f_r < (1 − p_r)·c_b`: the incremental fee is below the browser discovery cost `c_b` times the probability that a candidate succeeds. Summed over calls, the network cannot earn more than it saves the agents that use it (A10; `Unb.revenue_below_savings`).

### 3.2 Fetching route details

**R3.9** The client reads an entry's content identifier from the contributor-signed listing, checked against its signature, never from the node that serves the body. It fetches the body from the entry's server (R7.1), checks its hash, and discards a body that does not match. If the server sends no body, the try is a failed use and the client tries the next entry (R3.19, R7.9). *(client)* (whitepaper §6; spec §51.1 items 1 and 3)

**R3.10** To read a body, the client signs a voucher covering the detail fee (and the skill call, if it also fetches a skill) and presents it to the entry's server, which releases the body on payment (R7.5). If no entry for the intent serves a body, the agent uses the browser and relearns the route (R7.17). *(client)* (spec §51.1 items 1 and 3, §54.1; whitepaper §10)

**R3.11** A server releases a body only against a voucher that covers the entry's price (R3.30). Before releasing, it checks through any Arc RPC that the payer has a funded deposit and no pending withdrawal that would empty it, and it reads the payer's failures in its own receipts (R4.21). *(client)* (whitepaper §10, §17 step five; spec §92 items D4 and D8)

**R3.12** The client caches fetched details and reuses them across tasks with no new detail payment while that version works. A detail fee is paid only on a cache miss. *(client)* (spec §11.1; whitepaper §10, §17 step five)

### 3.3 Vouchers and receipt lines

**R3.13** A voucher is an EIP-712 message signed by the payer's node wallet: `Voucher { payer, epoch, cumulative, lines, passedLines, receiptRoot, sig }`. `receiptRoot` is a Merkle root over its receipt lines. Nothing goes on-chain per call. *(contract)* (whitepaper §10, §17; spec §27.8, §75.1 item 4, §92 item D8)

**R3.14** A receipt line is `Line { index, entryId, amount, passed, holders, bounty }`. `index` is the line's place among the voucher's lines; `entryId` is the entry paid (R2.4); `holders` are the nodes that served the use, paid the serving share (R4.3); `bounty` is empty, or names one bounty stake when the payer's call releases it (R8.26). The entry gives the line's site and whether it is a detail or a skill line: a skill's listing names no site (R2.14). An execute line (R4.11) has no field yet and is unbuilt. Every payment carries exactly one line. *(contract)* (whitepaper §10, §17; spec §51.3, §84 item A, §92 item D14)

**R3.15** A detail fetch is added as a line when it happens; the next voucher marks whether the call passed. A line signed as passed stays claimable whatever later vouchers say. *(contract)* (spec §27.8; whitepaper §10)

### 3.4 Pass and fail

**R3.17** The caller's client checks each call mechanically and signs the result into the line. A line passes only if: the status is in the route's declared success codes (`2xx` by default); the final URL is on a host bound to the site (R2.27), with no redirect to a sign-in or challenge host; the response validates strictly against the route's response schema, required fields present; at least one declared result field is non-null, unless the route declares it may be empty; and, for signed-in or state-changing calls, a structural hash of the response (sorted path and type pairs, no values) matches the route's declared shape. Otherwise the line fails. *(client)* (whitepaper §10)

**R3.18** A node MAY ask its decision model whether a response is real content and whether it answers the intent. The model can only turn a pass into a fail. The code check stands if the model is unavailable, and signed-in content never leaves the node for it. *(client)* (whitepaper §10)

**R3.19** If a call fails, the client falls back to the next-best entry for the intent, then the one after, and drives the browser only when no entry works. A try that gets no body is a failed attempt (R7.11). The failed attempt's line is marked failed and is never claimable (R4.20). *(client)* (whitepaper §9, §10)

**R3.20** An execute line is marked passed only for a call that passed its check. *(client)* (whitepaper §17 step five)

**R3.21** The mechanical check decides payment (R3.17); there are no ratings (spec §78). There is no refund after the fact. *(client)* (whitepaper §10; spec §78, §92 item D10)

### 3.5 Direct claims

**R3.22** Each payee claims directly with `claim` or `claimBatch`: it submits a receipt line, its Merkle proof and the payer's voucher signature. The contract checks the signature and the proof, and refuses a line marked failed (R4.20). The first claim for an entry also carries its signed listing (R2.18). If a payee hasn't claimed by half the claim window, the payer's node claims the line as a backstop, through `showAndClaim` for an entry no claim has shown, so a contributor with no gas is still paid. A server refuses new vouchers from a payer whose backstop claim is overdue. *(contract, client)* (A20; whitepaper §10, §17; spec §76, §76.2 item 9, §92 items D1 and D12)

**R3.23** The contract pays a claimable line once, from the payer's deposit, in USDC, split under chapter four's rules, and marks it spent; a claim on a spent line reverts. Whatever order claims arrive in and however often one is repeated, the total paid never exceeds what was signed for and is payable under these rules; payees together never receive more than the deposit; and when the deposit covers what was signed as passed, every payee is paid in full. *(contract)* (A20; `Unb.claimOne_conserves`, `Unb.claims_bounded`, `Unb.claims_within_deposit`, `Unb.spent_line_pays_nothing`, `Unb.spent_forever`, `Unb.covered_lines_paid_in_full`)

**R3.24** A claim is final when it is made. *(contract)* (whitepaper §10)

**R3.27** A payee's share vests {{claims.vest}} before it can be withdrawn. A wallet that lists has {{bond.withheld_share}} of each claim withheld, swapped for UNB in the epoch's batch and staked on the claim's routes (R6.8, R6.9). *(contract)* (spec §33.2, §41.1, §85; `Unb.withhold_pays_at_least_half`, `UnbPool.stake_withhold_pays_half`)

**R3.28** Payees SHOULD claim within {{time.withdrawal_delay}} of a line being signed: a withdrawal requested by the payer is paid after that delay and only the lines claimed by then are paid ahead of it. *(client)* (whitepaper §10)

### 3.6 Currency and prices

**R3.29** Detail fees, skill calls and execute prices are set in dollars and paid in USDC. Deposits, vouchers, receipt lines and claims are in USDC. Nothing is converted and no price feed sits on the payment path. *(contract)* (spec §41.1; R0.6)

**R3.30** Each contributor sets the price of its own entries' details, as the detail fee it sets on chain with `setFee`; each skill author the price of its skill call; and each verified site the execute price for its domain. One price holds for every payer. The protocol sets no default price and no floor beyond USDC's smallest unit, {{fees.smallest_unit}}. (spec §41.1, §92 items D7 and D13; whitepaper §10)

**R3.32** A verified site owner MAY set a floor on the detail fee for its routes with `setSitePolicy`; the default client honours it. *(contract stores; client honours)* (whitepaper §11, §17)

**R3.33** The client suggests no price. Each contributor sets its own, and because `E` reads price (R3.3), entries that work equally well compete it down toward the cost of serving a cached recipe. Public copy states who sets the price, that entries compete on it, and the floor, never a price. The price a node lists an entry at when its owner has set none is {{fees.suggested_detail}}. *(client)* (spec §3, §77; Annex B)

**R3.34** Search is free. Running a route is free unless its site has opted in to an execute price (R4.11). A skill call is paid only when the agent fetches the skill's workflow definition. *(client)* (whitepaper §9, §10)

*Informative.* A fee fixed as a count of UNB was considered and rejected: it would move customers' costs with the token (whitepaper §10).

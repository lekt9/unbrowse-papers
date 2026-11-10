## 3. Calling and paying

### 3.1 Finding an entry

**R3.1** *(client†)* An agent with an intent tries, in order: its own cache and its own routes; the listings for the intent's site, found through the hash table (R7.21), or an index node when the intent names no site, through candidate selection (R3.2); and its own browser, through the node. A route learned in the browser is listed as a new entry (R2.15).

**R3.2** *(client†)* Candidate selection runs in four stages: scope (domain or URL match), recall (BM25 and embeddings, merged by reciprocal rank fusion), rank and tie-break (a judge model, only when the top candidates are close). Candidates below a confidence threshold are dropped. The ranking function is part of this specification and is versioned, so two clients holding the same registry and the same intent rank the same way.

*Note:* R3.2's rank stage named the energy score of A9; under the chosen design the pick follows `rank.score` (`rank.pick`). Recall no longer covers skills (`skills.none`).

**R3.3** *(client†)* A client considers only candidates whose price fits the agent's budget `p̄`, and never pays more than the agent's maximum price ({{agent.max_fetch}} by default).

*Note:* R3.3's pick `r* = argmin E(x, r)` contradicts `rank.pick`, which picks in proportion to rank; the budget filter is kept and the pick is `rank.pick`.

**R3.4** *(client†)* On every intent, whether or not a working entry exists, an exploration share `ε` of picks ({{ranking.exploration_share}}) goes to unverified entries (R3.36), in proportion to their contributor's reputation. Exploration picks are made only for payers within the free-failure cap (R4.20), so a failed one costs the payer nothing, and never on an entry that changes state (R1.25) or needs a sign-in. When an intent has no unverified entry, every pick follows `rank.pick`.

**R3.6** *(client†)* An entry whose wallet has reached its capacity (R6.12) is skipped for paid picks until the next epoch, and the next candidate is chosen.

**R3.7** *(client†)* A client that queries an index node treats it as untrusted: every candidate MUST come with its signed listing and its proof against a posted root, and the client re-ranks the top candidates itself from what it reads. Querying a second index node, or checking a root's leaf list, catches omissions. The same holds for a site's providers (R7.21).

**R3.36** *(client†)* A client shows every live entry of a route, not only the default, with the default first. An entry with fewer than {{ranking.unverified_uses:n}} counted uses (R5.18) is tagged unverified. An entry off the ranking (R7.12) is shown as unavailable and is not called. An entry on a route its site has delisted (R4.17) is not live and is not shown as callable.

**R3.37** *(client†)* An agent MAY call an unverified entry by naming it, or on a retry after the default failed. A client calls an unverified entry that changes state (R1.25) only when the agent names it, never as an exploration pick or a retry. Like every entry, an unverified one is called only under R2.28: a call that needs a sign-in goes only to hosts bound to the site (R2.27). Evidence from these uses counts under R5.18 like any other.

### 3.2 Fetching a body

**R3.9** *(client†)* The client reads an entry's content identifier from the contributor-signed listing, checked against a posted root, never from the node that serves the body. It fetches the body from the entry's server (R7.1), checks its hash, and discards a body that does not match. If the server sends no body, the try is a failed use and the client tries the next entry (R3.19, R7.9).

**R3.10** *(client†)* To read a body, the client signs a voucher covering the detail fee and presents it to the entry's server, which releases the body on payment (R7.5). If no entry for the intent serves a body, the agent uses the browser and relearns the route (R7.17).

**R3.11** *(client†)* A server releases a body only against a voucher that covers the fee at the price the entry's schedule gives that payer. Before releasing, it checks through any Arc RPC that the payer has a funded deposit, no pending withdrawal that would empty it, and an authorised, unexpired, unrevoked agent key, and whether the payer is within the free-failure cap (R4.21).

**R3.12** *(client†)* The client caches fetched details and reuses them across tasks with no new detail payment while that version works. A detail fee is paid only on a cache miss.

### 3.3 Vouchers and lines

**R3.13** *(contract)* A voucher is an EIP-712 message signed by the agent key, or by the wallet itself when it signs its own vouchers (R1.20): `Voucher { payer, agent, epoch, cumulative, lines, passedLines, receiptRoot, sig }`. `receiptRoot` is a Merkle root over its receipt lines. `lines` and `passedLines` make each payer's failure rate public. Nothing goes on chain per call.

**R3.14** *(contract)* A receipt line is `Line { entry, kind, amount, passed, author, domainHash, server, unanswered, bounty }`. `kind` is always detail (`execute.none`, `skills.none`). `server` names the node that served the use; `unanswered` marks a request the entry's server did not answer (R7.11). Every payment carries exactly one line.

*Note:* R3.14's `bounty` field named one bounty stake and one report (R8.26, superseded by `coin.bounty-launch`). The graph does not say what the field holds under `coin.bounty-by-use` (Annex B).

**R3.15** *(contract)* A detail fetch is added as a line when it happens; the next voucher marks whether the call passed. A line signed as passed stays claimable whatever later vouchers say.

**R3.16** How the epoch commit-reveal of pass/fail reports (R5.7) applies to the `passed` flag of a receipt line, which a payee must present to claim, is open (Lewis).

### 3.4 Checking a call

**R3.17** *(client†)* The caller's client checks each call mechanically and signs the result into the line. A line passes only if: the status is in the route's declared success codes (`2xx` by default); the final URL is on a host bound to the site (R2.27), with no redirect to a sign-in or challenge host; the response validates strictly against the route's response schema, required fields present; at least one declared result field is non-null, unless the route declares it may be empty; and, for signed-in or state-changing calls, a structural hash of the response (sorted path and type pairs, no values) matches the route's declared shape. Otherwise the line fails.

**R3.18** *(client†)* A node MAY ask its decision model whether a response is real content and whether it answers the intent. The model can only turn a pass into a fail. The code check stands if the model is unavailable, and signed-in content never leaves the node for it.

**R3.19** *(client†)* If a call fails, the client falls back to the next-best entry for the intent, then the one after, and drives the browser only when no entry works. A try that gets no body is a failed attempt (R7.11). The failed attempt's line is marked failed and pays under R4.22.

**R3.21** *(client†)* The mechanical check decides payment (R3.17); there are no ratings. For a state-changing route, the caller's client runs the read-back after a delay (R5.6); there is no refund after the fact.

### 3.5 Claims

**R3.22** *(both)* Each payee claims directly with `claim` or `claimBatch`: it submits a receipt line, its Merkle proof and the payer's voucher signature. The contract checks the signature, the agent key's cap and expiry (R1.22) and the proof. A claim also carries the entry's signed listing and its proof of inclusion in a posted root (R2.18). If a payee hasn't claimed by half the claim window, the payer's node claims the line as a backstop, through `showAndClaim` for an entry no claim has shown, so a contributor with no gas is still paid. A server refuses new vouchers from a payer whose backstop claim is overdue.

**R3.23** *(contract)* The contract pays a claimable line once, from the payer's deposit, in USDC, split under chapter four's rules and `coin.fetch-pays`, and marks it spent; a claim on a spent line reverts. Whatever order claims arrive in and however often one is repeated, the total paid never exceeds what was signed for and is payable under these rules; payees together never receive more than the deposit; and when the deposit covers what was signed as passed, every payee is paid in full.

**R3.24** *(contract)* A claim is final when it is made.

**R3.25** *(contract)* Each claim updates the payer's record (lines, failed lines, sites, first epoch) and the entry's served and unanswered counts (R7.11).

**R3.28** *(client†)* Payees SHOULD claim within {{time.withdrawal_delay}} of a line being signed: a withdrawal requested by the payer is paid after that delay, and only the lines claimed by then are paid ahead of it.

### 3.6 Prices

**R3.29** *(contract)* Detail fees are set in dollars and paid in USDC. Deposits, agent caps, vouchers, receipt lines and claims are in USDC. No price feed sits on the payment path.

**R3.30** Each contributor sets the price of its own entry's details. The protocol sets no default price and no floor beyond USDC's smallest unit, {{fees.smallest_unit}}.

**R3.31** *(client†)* An entry's price schedule is published with its listing and MAY depend on the payer's public record: its age and its failure rate. Clients rank on the price the schedule gives them; servers release bodies at that price or refuse the payer.

**R3.32** *(both)* A verified site owner MAY set a floor on the detail fee for its routes with `setSitePolicy`; the default client honours it.

**R3.33** *(client†)* The client suggests no price. Each contributor sets its own, and entries that work equally well compete on it. Public copy states who sets the price, that entries compete on it, and the floor, never a price. The price a node lists an entry at when its owner has set none is {{fees.suggested_detail}}.

**R3.34** *(client†)* Search is free. Running a route is free (`execute.none`).

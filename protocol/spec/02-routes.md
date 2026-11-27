## 2. Routes, credentials and listings

*Informative:* A route turns a brittle browser session into a deterministic, content-addressed HTTP recipe. Because routes are learned from real browsing that often involves logged-in accounts, credential isolation and host boundaries are enforced inside the node before any bytes can be listed or executed.

### 2.1 Route entries and content addressing

**R2.1** A route entry is the tuple `e = (d, m, u, θ, a, v, h, j)`: target domain `d`, HTTP method `m`, endpoint template `u`, input schema `θ`, required session type `a`, version `v`, canonical body hash `h`, and lister `j`. The body committed by `h` specifies header templates, strict response schemas, extraction paths and script derivations (R2.9). A route encodes *how* to perform a request, never a cached response payload.

**R2.2** *(client†)* Session field `a` declares only the *kind* of authentication a call needs (none, cookie session, bearer header). An entry MUST NOT contain any secret value: cookies, tokens, passwords and account secrets become typed vault placeholders filled locally from the caller's own OS Keychain at execution time.

**R2.3** Abstract route identity is `id(e) = H(d ∥ m ∥ u ∥ σ)`, where `σ` is the output shape. Requests hitting the same endpoint and returning the same structure share one route identity regardless of query values. Nobody owns a route identity; any number of entries from any contributors compete freely to serve it.

**R2.4** Each entry is uniquely addressed by its content identifier: the cryptographic hash of its canonical body bytes prefixed with the hash algorithm identifier. Identical bodies produce the exact same entry identifier and credit the earliest listing (R2.18), while any modification produces a new entry that competes on its own coin (`coin.per-entry`).

**R2.5** *(both)* The content identifier hashes the exact canonical byte sequence published and served, ensuring formatting or key-order differences cannot create duplicate hashes for identical logic. Clients verify every served body against this digest before payment or execution (R7.19).

*Note:* Zero-knowledge on-chain leak takedowns (formerly R6.15) retired alongside `fraud.none` in favour of R2.11 and `credential.never`.

**R2.6** Published entries are immutable. Updating a broken route produces a new entry with a fresh content identifier (optionally noting the prior version it supersedes), allowing callers' local caches to retain working versions indefinitely.

**R2.7** *(client†)* Route bodies are declarative data, never executable code. Clients reject bodies containing arbitrary code and restrict outgoing requests and session cookies strictly to hosts bound to the site named in the caller's intent (R2.27, R2.28, R3.2).

**R2.9** *(client†)* A route body represents a request dependency graph. During capture, the node traces every outgoing parameter or token back to its source: a prior HTTP response, a cookie, a caller input, a fresh timestamp/nonce, or a pure JavaScript/WebAssembly derivation referencing the site's script URL, content hash and entry function for local sandboxed replay. Only steps requiring genuine browser interaction fall back to the user's local browser.

### 2.2 Passive learning

**R2.8** *(client†)* Nodes learn routes exclusively from their owner's normal browsing and local agent walks under the owner's own sessions; there is no remote scraping fleet or shared credential pool. Owners MAY pause capture or exclude domains at any time. Routes captured while peer networking is switched off (R1.35) stay permanently local. Once peer networking is active, proven routes list by default (R2.14a) after an initial disclosure showing the owner which routes will share and how to mark any route private.

**R2.10** *(client†)* Prior to compilation, the node strips cookies, bearer tokens and authorisation headers, replaces concrete literals with schema types, parameterises account-specific identifiers, and discards raw response bodies.

**R2.11** *(client†)* An open-source deterministic compiler builds the canonical route body from the raw trace so any party can reproduce and audit compilation, rejecting any trace containing unsourced credentials (`credential.never`).

**R2.12** *(client†)* Before listing a public route, the node replays and verifies it in a clean cookieless context over public HTTPS hosts only, blocking loopback and private IP ranges, honouring `robots.txt` rules, and enforcing per-site rate limits.

**R2.13** *(client†)* Signed-in and state-changing routes list on the peer network under the same rules as public routes once scrubbed of secrets (R2.8); every caller executes them using its own local session.

### 2.3 Preventing credential leaks by construction

**credential.never** *(client)* A credential never reaches a published recipe. Secret inputs MUST map to local vault placeholders, and the node refuses to compile any recipe supplying a literal value for a secret field. Before signing a listing, the node scans the exact canonical bytes with the pinned credential detector ({{fraud.detector}}) and blocks publication if any header token or unsourced credential-like string appears. Session cookies come exclusively from each caller's local jar. Every fetching peer runs the identical detector scan upon receipt and refuses to execute, cache, seed or pay for a flagged body.
*Why a peer follows it:* Both checks directly protect the peer running them: a publishing node prevents leaking its own owner's live credentials, and a fetching node protects its owner's sessions and machine from tainted inputs.

### 2.4 Signed listings and zero-gas publication

**R2.14** *(contract)* A listing is an off-chain record signed directly by the contributor's wallet key (never by a delegated spending key, R1.20), committing to `Listing { routeId, contentId, agentId, version, terms, sig }`, where `terms` binds the description, output shape and USDC price (a price schedule is optional, R3.31). Keeping listing signatures on the root wallet key ensures a compromised spending key can at most spend up to its USDC cap and cannot publish rogue routes.

*Note:* Fraud-evidence attachments (R6.15) and skill listings retired under `fraud.none` and `skills.none`.

**R2.14a** *(client†)* Active network nodes share proven routes by default unless the owner opts out globally, per domain, or per route. In default `used` mode, a route lists once it passes across {{sharing.days:n}} distinct days or {{sharing.runs:n}} total runs, paced to at most {{sharing.list_per_day:n}} automatic listings per day (or after one pass up to {{sharing.list_per_day_all:n}} per day in opt-in `all` mode). Disabling future sharing leaves existing listings untouched; removing a live listing requires a signed withdrawal (R2.16).

**R2.15** *(client†)* Publishing a listing costs zero gas, locks zero bond, and deploys no coin (`coin.launch`). Signed listings propagate peer to peer across the domain-keyed hash table (R7.9, R7.21); the blockchain records only batched Merkle roots (R2.17) and learns of an individual listing lazily upon its first payment claim (R2.18). Clients verify every listing signature against its ERC-8004 identity and discard unrooted or invalidly signed records.

**R2.16** *(both)* Registry history is append-only; nobody overwrites another contributor's entry or claims exclusive ownership of a route. A listing remains live until its signer publishes a withdrawal or the target website delists its domain (R4.17). Withdrawing a listing removes only that signer's offer: peers that already hold the bytes continue seeding them, and the entry's coin and stakers remain unaffected (`decide.delist-not-a-power`).

**R2.21** *(client†)* Because identical recipe bytes share one content identifier, re-listing an exact copy points to the existing entry whose credited first publisher set its listing terms.

### 2.5 Merkle roots and first-publisher credit

**R2.17** *(contract)* Any wallet MAY call `postRoot` at any time with zero bond to anchor the Merkle root `R_t` of a batch of listing hashes at block `t`, publishing the corresponding leaf list to peers.

**R2.18** *(contract)* For any content identifier `c`, the **credited listing** is whichever valid listing of `c` appears in the earliest-block root `R_t` (ties broken by leaf index). The contract records credit lazily when the first claim for `c` presents the signed listing and Merkle proof. The correction window opens once payers outside the contributor's own party have paid {{listing.credit_open}} for the entry's use, or when a correction first moves its credit, so a copier cannot start the clock with dust. For {{listing.credit_final}} after it opens, anyone MAY call `correctCredit` with a proof from an earlier root to reassign future credit; after that, credit is permanent (`decide.match-plan-answers`). The credited contributor holds the right to execute a lister coin launch (`coin.launch`), receives the lister half of a confirming bounty (`coin.bounty-launch`), and collects USDC route shares prior to verified coin staking (`coin.split`).

**R2.19** *(client†)* To prevent copycats from front-running credit before a listing spreads, a contributor's node anchors its listing hash in an on-chain root before gossiping the recipe body, either by paying gas for an immediate `postRoot` or, once the reserve's contract is built, by submitting its leaf hash for free to the reserve's batch poster (R2.20).

**R2.20** *(client†)* Until the rewards reserve's contract is built after the route-coin deployment (R1.9, `decide.match-plan-answers`), any node MAY post a batched listing root and pays its own gas. From then the reserve repays the gas of one root every {{listing.reserve_root_interval}}, bounding zero-gas listing latency to at most {{listing.reserve_root_interval}}.

### 2.6 Descriptions, embeddings and prompt-injection safety

**R2.22** *(client†)* Route descriptions and sample inputs are generated by the contributor's local agent and treated strictly as untrusted search hints for candidate recall; selection relies solely on on-chain stake and verified calls (R3.17, `rank.score`).

**R2.23** *(client)* A listing's description is at most {{routes.description_max}} characters. The node refuses to sign a longer one, and refuses to show one it receives (`decide.match-plan-answers`).
*Why a peer follows it:* a description is untrusted text that an agent reads, and a long one leaves more room for instructions aimed at that agent, so a node that refuses one protects its own owner.

**R2.24** *(client†)* Contributors never upload raw embedding vectors, preventing adversarial vector poisoning. Indexers and nodes compute embeddings locally from canonical descriptions and response field names using a pinned open weights model.

**R2.25** *(client†)* Whenever a client passes untrusted listing text to a language model, it MUST wrap the text strictly as quoted data to prevent indirect prompt injection.

**R2.26** *(client†)* Indexers or archival nodes wanting the full global registry MAY bootstrap from a snapshot published by any peer, provided every entry is verified against on-chain roots and leaf lists; ordinary nodes look up sites on demand (R7.21) without snapshots.

### 2.7 Host binding and session isolation

**R2.27** *(client†)* To prevent a route listed under one site from exfiltrating cookies or inputs to an unrelated server, a target host is **bound** to a site only when at least one of the following holds:

- (a) **Same registrable domain:** The host shares the site's registrable domain under the pinned Public Suffix List (including private suffixes, isolating multi-tenant hosts such as `app.herokuapp.com`).
- (b) **Site-declared API host:** The verified domain owner lists the exact host in its on-chain site policy (R4.17), in `/.well-known/related-website-set.json`, or in an exact HTTPS `Content-Security-Policy` `connect-src` entry (wildcards and bare schemes never bind).
- (c) **Observed first-party browser provenance:** The client's own browser loads a top-level page of the site and observes a successful request from the main frame to the host. Public calls accept any main-frame request; **signed-in calls** bind only if the site's own first-party script initiated the call (requests triggered by third-party ad, analytics, bot-check or widget scripts bind for public calls only). Browser-observed bindings cache for {{routes.binding_window}} and re-verify upon expiry, call failure, or script hash change, scoping multi-tenant hosts to the exact observed path prefix.

Target CORS headers (`Access-Control-Allow-Origin`) and third-party peers' claims never bind a host, as the target server cannot vouch for its own authority over the site's session.

**R2.28** *(client†)* Clients MUST block any signed-in call targeting a host not bound for signed-in use, and forward only the specific cookies observed for kind-(c) hosts. Unbound public hosts may be called only if explicitly named by the agent, stripped of sessions and sensitive inputs, and flagged `"host not verified"`. Refused calls abort locally without creating a voucher line. Every hop, including redirects and script-derivation fetches (R2.9), enforces HTTPS, re-checks R2.27, and blocks private, loopback, link-local and cloud-metadata IP resolutions.

**R2.29** *(client†)* Headless environments running without a local browser validate host bindings using rules (a) and (b), plus signed sibling-node certificates from the same owner (R1.18), never trusting bindings asserted by strangers.

### 2.8 Natural replacement instead of in-place repair

**route.replace** *(both)* Broken routes are never patched or repaired in place. When a site changes and an entry stops passing, failing paid calls withdraw callers' stake from its counted collateral (`rank.counted-stake`) and zero fee yield prompts holders to sell. Any node that learns a working updated recipe publishes it as a new content-addressed entry with its own coin (`coin.launch`), overtaking the stale entry as callers fetch it.
*Why a peer follows it:* Callers naturally route traffic to whichever entry returns valid data, and stakers naturally move capital from non-earning broken coins to working ones.

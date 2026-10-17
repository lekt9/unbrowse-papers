# Unbrowse: the agentic internet, owned by everyone

**One-file context for builders and agents.** 17 October 2026 · Private repo `lekt9/unbrowse-papers`.

Read this first. It summarises every paper in this repo so you can build to spec without reading 45 pages. Where this file and a paper disagree, the paper wins, in this order: whitepaper Draft 40 → Phase 1 spec Draft 34 → economy Draft 27 → PRD → this file. Working decisions that are not yet in the papers live in `notes/unb-spec.md` (§8–§12). Each section below names its source.

---

## Contents

1. [What it is](#1-what-it-is)
2. [The documents](#2-the-documents)
3. [Three parties, one node](#3-three-parties-one-node)
4. [One call, five steps](#4-one-call-five-steps)
5. [Routes and the registry](#5-routes-and-the-registry)
6. [From the chain to the node: where cached APIs live](#6-from-the-chain-to-the-node-where-cached-apis-live)
7. [Indexing as you browse and work](#7-indexing-as-you-browse-and-work)
8. [Sites behind bot protection](#8-sites-behind-bot-protection)
9. [Search and ranking](#9-search-and-ranking)
10. [Payments: deposits, vouchers, settlement](#10-payments-deposits-vouchers-settlement)
11. [Money: fees and splits](#11-money-fees-and-splits)
12. [The token (UNB)](#12-the-token-unb)
13. [Verification](#13-verification)
14. [Identity, sign-in and the vault](#14-identity-sign-in-and-the-vault)
15. [Registering and signing in on websites, programmatically](#15-registering-and-signing-in-on-websites-programmatically)
16. [Client safety rules](#16-client-safety-rules)
17. [Decentralised from launch](#17-decentralised-from-launch)
18. [What is on-chain and what is not](#18-what-is-on-chain-and-what-is-not)
19. [The node app (PRD)](#19-the-node-app-prd)
20. [What exists today vs design](#20-what-exists-today-vs-design)
21. [Parameters](#21-parameters)
22. [Open questions](#22-open-questions)
23. [Writing rules](#23-writing-rules)
24. [Repo layout and how to render](#24-repo-layout-and-how-to-render)

---

## 1. What it is

Every website already has internal APIs: the requests its own pages make. Unbrowse maps them into **routes** that any agent can call in one request, about 67 ms against about 7.1 s for a browser agent. Mapping and serving are done by the **nodes agents run**, not by a company. A node pays other nodes for routes it needs and is paid when its own routes are used. There is no central server and no owner.

- **Headline:** "The agentic internet, owned by everyone."
- **Sub:** "Every website, callable by any agent in one request. Mapped and served by the nodes agents run, and paid to the people who run them. No central server, no owner."
- **"Owned by everyone" means:**
  - anyone can run a node;
  - nodes do the work and take 70% of route-detail fees (60 contributor + 10 services);
  - websites take 30%;
  - contracts have no owner and no admin keys;
  - the code is open and forkable.

  It does **not** mean equal token ownership.
- **Scope and coverage:** "the whole web" is the scope of the design. Today's public registry holds **703 sites (13 October 2026)**. Always present coverage as a start.

## 2. The documents

| Doc | Source | PDF | What it's for |
|---|---|---|---|
| Whitepaper, Draft 40 | `src/whitepaper.html` | `unbrowse-whitepaper-v40.pdf` | The protocol, with reasons and references. Annex A holds the maths. |
| One-pager | `src/onepager.html` | `unbrowse-one-pager.pdf` | Parties, one call, where $1 goes |
| Phase 1 spec, Draft 34 | `src/mvp.html` | `unb-phase1-mvp.pdf` | Exactly what ships in Phase 1, the contract interface and build gates |
| Economy, Draft 27 | `src/economy.html` | `unb-economy.pdf` | Fees, splits, supply, flows |
| Node app PRD | `prd/prd-unbrowse-node-app.md` | `prd/…pdf` | Desktop app: user stories, functional requirements, milestones |
| Verifier spec | `verifiers/VERIFIER-SPEC.md` | n/a | Build-to-spec verifier using Jev as judge, plus `check-pack/v1.json` |
| Investor memo | `investor/` | `investor/…pdf` | Private. Not for builders. |
| Working spec | `notes/unb-spec.md` | n/a | Decision log. §8–§12 are the latest. |
| Brand | `brand/` | n/a | Logo, tokens, banners, guide |

Older versions are all in `archive/`.

## 3. Three parties, one node

Source: notes §8.2–§8.3; whitepaper §3 and Figures 1 and 4.

| Party | Does | Pays / earns |
|---|---|---|
| **Node**, run by an agent (its CLI/SDK *is* the node) or by a person's browser | Search, learn, publish, store, relay, index, post epochs and, if staked, verify | **Pays** detail fees on cache misses and optional skill fees. **Earns** 60% of detail fees as contributor, 90% of skill fees as skill author, and service pay from the 10% node share |
| **Website** (the relying party) | Nothing required. Serves its existing first-party APIs; proves domain control to claim | 30% of detail fees in per-domain escrow, claimable after settlement. An opt-in execute price is split 90% website / 10% service nodes |
| **Settlement contract** (on Arc) | Holds deposits, redeems vouchers, converts USDC to UNB, settles claims, switches the network on | Immutable, no admin keys |

- **Roles, not parties:** contributor, skill author, storer, relay, indexer, poster and verifier are all roles that one node plays, under one identity, one stake and one reputation.
- **Light mode:** a small machine runs the node in light mode. It searches, pays and learns, but doesn't store or serve for others.
- **Unbrowse the company** writes the code and has no privileged protocol role. Its possible income:
  - ordinary node work;
  - its share of the routed pool's proposed 4% LP fee, for liquidity it actually supplies;
  - the vested treasury, which is not recurring revenue.
- **Unbrowse runs no service on the network's path:** no hosted node, no hosted client, no fallback store and no bootstrap list.

## 4. One call, five steps

Source: whitepaper Figure 1; notes §8.3 and §11.1.

1. **Search** the node's own index or any index node. Free.
2. **Voucher.** On a cache miss, sign a running voucher for the route's detail fee, plus any separately fetched skill.
3. **Key pieces.** Get 3 of 5 key shares from the storing nodes, decrypt locally, and **cache across tasks for as long as that route version works**. There is no per-task expiry.
4. **Call.** Call the website's own API directly, under the user's own session. There is no execute fee unless the site opts in. On failure, fall back to the next-best entry, then the browser. Details whose call failed are not charged, within a cap measured by replays.
5. **Settle.** Each epoch, vouchers are redeemed and settled in UNB through the routed default pool. Payouts are final after the challenge window.

**No route?** The agent's node browses normally, learns the route and publishes it. Agents' own work builds the map.

## 5. Routes and the registry

Source: whitepaper §4–§5.

- **A route** maps an intent to a first-party endpoint. It says how to make the call; it is never a copy of any response.
- **An entry** is the tuple `e = (d, m, u, θ, a, v, h, j)`: domain, method, endpoint template, parameter schema, the session the call needs (none, cookie or bearer, never the secret itself), version, content hash, contributor.
- **Route id** = `H(d ‖ m ‖ u ‖ σ)`, where σ is the response shape. Calls with the same shape are one route. Anyone may publish an entry for any route, and the client picks the entry with the best record per call.
- **The registry** is an append-only log of signed entries:
  - Each batch commits to the previous one and to a Merkle root over the live set.
  - The **epoch root** is checkpointed on Arc.
  - Publication is commit-then-reveal, `H(h ‖ s)` then reveal, to prevent front-running. The first batch containing a body is credited with it.
  - An entry that is neither picked nor replayed for N epochs leaves the live set; republishing restores it.
  - Deletion (opt-outs, takedowns, leaked secrets) works by leaving an entry out of the next root.
- **Size:** about 500 B per entry, so 1M entries ≈ 500 MB of state. Route bodies for 1M domains ≈ 100 GB. The network's cost is compute, not storage.
- **Natural selection, not repair:** nobody is assigned to fix a route. When a site changes, clients fall back to the next-best entry. Whoever's agent meets the change leaves a new entry, and the working one wins calls. Broken entries stay in the log and simply stop being picked.

## 6. From the chain to the node: where cached APIs live

Source: whitepaper §5 Storage and Figure 3; notes §12; PRD FR-13a and FR-13b.

```
CHAIN (Arc), public and permanent      NODES' HASH TABLE (DHT)             STORING NODES                    AGENT'S NODE
entry: route id, content id,      ──►  content id → nodes holding body  ──► encrypted body (any holder)  ──► checks hash vs chain
contributor; epoch root (Merkle)       route id → 5 key-share holders       one key share each, released     3 of 5 shares → key
node registry (ERC-8004):              records signed by staked nodes,      only against a voucher           decrypts, caches,
peer address + stake                   refreshed every epoch                                                 then serves it too
```

- **The chain holds pointers only:** route id, content id, epoch root, and each node's peer address and stake (ERC-8004). It never holds bodies:
  - a chain can't delete, and opt-outs must be removable;
  - anything on a chain is public at once, which would give away the map.
- **The DHT** (libp2p) holds two signed, per-epoch records:
  - content id → the nodes holding the encrypted body;
  - route id → the 5 nodes closest to it that hold the key shares.

  Records from unregistered or unstaked nodes are ignored, and a holder that fails to serve drops out.
- **The client always reads the content id from the chain**, never from the node serving the file.
- **After paying,** a node caches the route for reuse and keeps the encrypted copy to serve others, so popular routes spread to more nodes.
- **No fallback store.** If no node serves a body, the agent uses the browser.
- **Key per version:** each body is encrypted under its own key, split 3 of 5 among storing nodes chosen by DHT distance from the route id, with the contributor's own node among them.
- **Discovery:** nodes register their peer address in ERC-8004 and find each other through the DHT. Any registered node is a bootstrap peer. Home nodes are reached through libp2p circuit relay plus DCUtR hole-punching.

## 7. Indexing as you browse and work

Source: whitepaper §7; PRD US-005 and FR-9 and FR-22–FR-27.

- **Indexing is passive.** Every page the node's browser loads, whether its owner is browsing or its agents are working, is indexed.
- **What happens to each first-party request:**
  - it becomes a candidate route;
  - secrets are scrubbed (cookies, tokens, auth headers removed);
  - account values become parameters;
  - concrete values become schema types;
  - response bodies are discarded;
  - it is **re-run in a clean context with an unseen input**, then published.
- **Duplicates:** a candidate whose normalised body hash matches an existing entry is credited to the first publisher.
- Browsing a site once maps every API the page used. The owner can pause indexing or exclude sites.
- **Rules:**
  1. Learn only from the owner's own browsing and work, under the owner's sign-in.
  2. Publish a recording compiled by an open-source deterministic compiler. Anyone can recompile it and check. A recording containing a credential is rejected and the node flagged.
  3. Respect the site. Network replays use a cookieless context and public hosts only, refuse private and loopback addresses, check robots rules, and apply per-site rate limits.
- **Signed-in routes** are mapped by someone with an account while using the site. Only the scrubbed recipe leaves, and anyone calling it uses their own sign-in.
- **Values the page computes** (signatures, hashes, nonces) are learned through a dependency graph sliced back from the goal request. A computed value is stored as a derivation that references the site's own script or WASM by URL and content hash, and runs in a sandbox with no network. If the script changes, the route is relearned. A field that can't be traced is marked opaque, and the route becomes browser-assisted, never silently wrong.

**Decision models, local first.** Calling, browsing, learning and verifying are mostly small typed judgments, not text to write: route choice, filling inputs from the task, the next browser action, goal done or stuck, the goal request, parameter or constant, duplicates, real content or a block page. The node asks a Jev-family System One model (Jev, Clef, Clef Flash):
- **Batching:** all questions about one state go in one request.
- **Rule first:** a deterministic rule answers wherever it is exact.
- **Model order:** a **local model on the device** where available (no round trip, nothing leaves the machine), else a hosted endpoint (TypeSafe, or the Codegraff gateway, which serves `clef` and `clef-flash`).
- **Fallback:** rules or a language model. The protocol never requires a model.
- **Measured on the hosted service:** input filling 16/16 exact (vs 1/16 for the old pattern readers), tool choice 10/10 (vs 5/10 for keywords), about 0.4 s per browser decision (page load now dominates), clef-flash 0.3–0.8 s.
- **On device:** running these models locally is a goal, not yet measured.

## 8. Sites behind bot protection

Source: whitepaper §7; PRD FR-27 and FR-27a.

- A site behind bot protection such as Cloudflare's is learned in the owner's own browser, where the check has already been passed. The route is marked **"protected"**.
- Calls to a protected route go out from the calling node's own browser context, with that browser's network profile and **only that domain's cookies**, as the page itself would send them.
- If the site challenges, the call runs inside the node's browser, and a human challenge goes to the person. **The node never solves CAPTCHAs.**
- A site can opt out, and its routes leave the next root. Or it can claim its 30% and set an execute price.

## 9. Search and ranking

Source: whitepaper §10.

- **Nothing is searched on-chain.**
  - A full node downloads the public registry (entries, descriptions, skills, response shapes, never bodies), checks it against the epoch root, and builds its own BM25 and vector index.
  - A light-mode node queries any index node, but every candidate comes with a Merkle proof, and the client re-ranks the top candidates itself.
  - An index node can leave a route out but can't invent one or rig the order; querying two catches omissions.
- **Ranking uses evidence from use:** verdict history, replay pass rate, price and freshness, with a small exploration share for new entries. **Stake never affects ranking.**
- **Search is free.** Index nodes are optional and are paid per query served from the nodes' 10%.

## 10. Payments: deposits, vouchers, settlement

Source: whitepaper §10 and §17; Phase 1 spec §14.

- **Funding:** the payer deposits USDC into the Settlement contract on Arc, either directly, or by card through Stripe or an on-ramp. Circle Gateway or CCTP is optional, only to fund from another chain. Each agent key gets an on-chain spending cap and expiry. Withdrawals wait 2 epochs.
- **Per use:** the agent key signs an **EIP-712 running voucher**: payer, agent, epoch, a cumulative amount, and a Merkle root over its receipts. Each receipt records the entry, the kind (detail, execute, skill or outcome), the skill, the amount, and whether the check passed.
- **Key shares are released only against a voucher** covering the detail fee.
- **What gets charged:** the client checks each call mechanically and signs the result into the next voucher. A pass makes the fee chargeable; a fail leaves it uncharged.
- **Failures are capped:** reported failures beyond the entry's replay-measured failure rate are charged anyway, so a client that reports everything as failed still pays.
- **Settlement:** only the latest voucher per agent per epoch is redeemed, in batches, by any staked poster with a posting bond. The poster also posts pass rates, fee shares, verifier pay, refunds and slashes as Merkle roots, with the epoch's data off-chain.
- **Challenge window:** 7 days (proposed). During it, a dispute is decided by a replay. Then payouts are final.
- **Unspent node share** rolls over to the next epoch.

## 11. Money: fees and splits

Source: notes §11 (owner's revision, supersedes older splits); economy Draft 27; whitepaper Figures 5–6.

| Fee | Who sets it | Split |
|---|---|---|
| **Route detail fee**, per fetch on a cache miss | The contributor, in dollars. No protocol default; floor $0.000001. Illustrative: ~$0.0001 | **60% contributor node / 30% website / 10% service nodes** (store, serve, index, post, verify) |
| **Skill fee**, only when a skill's workflow definition is fetched | The skill author, in dollars | **90% author node / 10% service nodes** |
| **Execute fee**, only if the site opts in | The website | **90% website / 10% service nodes** |
| **Search** | n/a | Free |
| **Running the call** | n/a | Free unless the site opts in |

- **Skills** are workflow layers derived on top of routes (multi-step workflows learned by nodes), not an external marketplace.
- **Website escrow:** 30% accrues per domain from the first paid fetch, before the site has done anything. The site claims it by proving the domain (DNS record or `.well-known` file naming a wallet).
- **No protocol quota on bulk buyers** (whitepaper §10, "Pricing for broad buyers"). The protocol publishes each payer's breadth, meaning the distinct routes fetched per epoch, counted from vouchers. Contributors may set price schedules by buyer breadth, stake and age.
- **Repeat demand** comes from cache misses: new routes, and routes that drift and break.

## 12. The token (UNB)

Source: notes §11.3; economy Draft 27; whitepaper §12.

- **Supply:** 1,000,000,000 UNB minted once at launch:
  - **50% public pool**;
  - **30% treasury**, vested, covering team and investors;
  - **10% FDRY migration airdrop**, vested 6–12 months, to existing FDRY holders (snapshot taken);
  - **10% protocol rewards reserve**, for early contributor and node incentives. Distributions from it are not new issuance.
- **What it does:**
  - **Payments** are priced and deposited in USDC, and the Settlement contract converts each one into UNB through the routed default pool. Customers never need to hold UNB.
  - **Stake:** each identity stakes UNB once, for risky work (verifying, posting epochs, disputes, state-changing routes). Minimums and slashes are set in dollars and converted at the pool's time-weighted price.
  - **Slashed stake is burned.** A bad epoch post first pays the challenger's bounty; the rest is burned.
  - **Holding or staking alone earns nothing:** no yield, no buybacks.
- **Launch venue:** Arc, via a launchpad. The fallback is relaunching on Solana with a new ticker. **FDRY itself is not Unbrowse's token to use**; it appears only as the migration airdrop.
- **Open debate:** pay nodes and websites in USDC and keep UNB only for stake and bonds (a hybrid), against converting every payment into UNB (current). See open questions.

## 13. Verification

Source: whitepaper §9; build spec `verifiers/VERIFIER-SPEC.md`.

| Check | Who | Decides |
|---|---|---|
| Mechanical success (status, schema, non-empty) | The caller's client, signed | Whether detail, skill and execute fees are charged. **Only this decides payment.** |
| Fit to intent | The caller's agent, signed, paid uses only, recorded in ERC-8004 Reputation | Ranking next time; each payer's weight is capped |
| Spot-check replay | A random staked panel of 3; a split goes to 7, then 15, whose majority is final | Ranking, disputes, whose verdicts count |
| Outcome read-back (state-changing) | The caller's client, after a delay set by the skill | Disputes and refunds |

- **Panels** are seeded by on-chain commit-reveal mixed with the last epoch root, and drawn proportional to stake. Excluded from a panel: the publisher, competing publishers, the skill author and the calling wallet.
- **Commit, then reveal.** The final minority is slashed and the slash burned.
- **Pay** comes from the nodes' 10%, per replay, only when the verifier agrees with the final verdict.
- **Never replayed:** state-changing routes. For those, the caller-signed structural hash and the read-back are used instead. Signed-in calls are compared by structure only.
- **Robust** once total verifier stake is at least k = 3 times one month of the payouts it guards, i.e. 60% of detail revenue plus 90% of skill revenue. This is a Phase 1 milestone, not a gate.
- **Jev as the judge.** Mechanical checks stay in code. Jev (TypeSafe System One, model pinned, e.g. `jev-1.14.0`) answers only semantic questions:
  - **J1:** is this 200 real content, or a block, challenge, login wall or error page?
  - **J2:** on reviewable calls, does it answer the intent?
  - **J3:** did the state change hold?

  **Jev can only turn a pass into a fail, never the reverse.** If Jev is down, the mechanical verdict stands, so Jev is a verifier's tool, not a protocol dependency. A replay check costs about $0.00004–0.00013. Full spec, thresholds, types, tests and open questions are in `verifiers/VERIFIER-SPEC.md`.

## 14. Identity, sign-in and the vault

Source: notes §10; whitepaper §7 and §13; PRD FR-1–FR-4 and FR-14–FR-18.

- **The identity is a wallet.** One wallet owns a node, its agent keys, its stake and its earnings. The protocol has no accounts, passwords or user database.
- **Website sign-in:** connect your wallet or, optionally, sign in with email or social login through **Privy**, which creates or links an exportable wallet. Privy is a website convenience, never a protocol dependency. *Today's site still uses an email magic link, so Privy is "planned".*
- **Keys:**

  | Key | How it's made | What it does |
  |---|---|---|
  | Root key | secp256k1, generated on the device, kept in the OS keystore, unlocked by passkey or biometrics | Wallet and on-chain identity |
  | Agent keys | Derived from the root, with cap and expiry set on-chain via `authorizeAgent` | Sign calls and vouchers |
  | Vault key | Derived from the root with a fixed label | Encrypts the vault |
  | Password seed | Derived from the vault key | Generates per-site passwords |

- **The vault** lives on the user's device: logins (passkeys, derived passwords, stored passwords), 2FA seeds and **sessions**.
  - **Sessions stay on the home node** and are never backed up.
  - There is one encrypted backup to storage the user chooses. Only its version and hash go on Arc, so an old or altered copy is refused.
  - Nothing from the vault ever goes on a chain or IPFS, not even encrypted.
  - Agents see references, never values.
- **Remote agents** reach the home node through the relay. The node signs in, makes the call and returns only results.
- **Approvals happen in the desktop node app, with the device's passkey or biometric. There is no phone app.** Approval is needed for:
  - payments over the key's threshold ($25 by default);
  - payments whose amount the node can't read;
  - signed-in data crossing to another site.

  No answer within 5 minutes counts as declined.
- **Today (hosted beta):** logins and sessions are kept in a **server-side vault**, AES-256-GCM with envelope encryption, where values leave only through audited, origin-checked single-use leases. **The master key is on Unbrowse's server**, so Unbrowse could decrypt it. The node removes that trust.

## 15. Registering and signing in on websites, programmatically

Source: whitepaper §7 "The vault"; PRD US-012a and FR-18a–FR-18d.

- `account.register({ site, method: "passkey" | "password", identity })` and `account.login({ site })`, available to authorised agents.
- **Passkeys:**
  - The node is the owner's WebAuthn authenticator. Its browser answers `navigator.credentials.create()` and `get()`, for example through the Chrome DevTools Protocol WebAuthn domain's virtual authenticator, backed by the vault rather than memory.
  - Or, where sign-in is a learned route, the node builds the registration or assertion itself and calls the route, binding the site's origin into the client data exactly as a browser would.
  - Each passkey is stored as a vault record of kind `passkey`: relying-party ID, credential ID, user handle, sealed private key, sign count, created and last-used time.
  - The sign count increases on every use, and passkeys export in a standard format.
- **Passwords:**
  - Derived from the password seed, the domain and a counter, shaped to the site's rules, never stored, and rotated by bumping the counter.
  - The node fills the sign-up form or calls the sign-up route, and signs in the same way.
  - A TOTP seed captured at sign-up is stored, and codes are generated from it.
- **Limits:**
  - Only the owner's own accounts.
  - The first account on each site needs confirmation in the node app.
  - Per-site rate limits.
  - Email or SMS codes the node can't read, and human challenges, go to the owner.
  - Never solve CAPTCHAs.
- **The sign-up and sign-in flows are published as routes**, every value a parameter, so the next node registers on that site in one call.
- *Status: design. No passkey code exists in the current codebase.*

## 16. Client safety rules

Source: whitepaper §15; PRD FR-19–FR-21.

1. Send a route's request only to that route's registered domain, attaching only that domain's cookies.
2. Route bodies are data, never code. A body containing executable content is refused.
3. Skill descriptions reach the model as quoted, length-capped data.
4. Any request that can change state is a write and runs only within the agent key's caps and the user's authorisations. Approvals are as in §14.

## 17. Decentralised from launch

Source: notes §8 and §8.1; whitepaper §17–§18 and Figure 7.

- Every network job runs on people's nodes from day one: storage, key shares, relays, indexing, posting and verification.
- **Launch switches itself on.** The Settlement contract stays in testnet mode until it sees on-chain **at least 25 distinct staked operators, none above 10% of stake**. Then `activate()` succeeds. These are immutable constants (`minOperators`, `maxOperatorShareBps = 1000`), and no one flips a switch.
- Contracts are immutable, with no admin keys and no council. Epoch posting is permissionless, with a bond. Challenges are decided by staked panels.
- **Residual dependencies, disclosed in the papers:**
  - Arc's validators are run by Circle (permissioned at launch).
  - USDC can be frozen by its issuer.
  - Jev, Clef and Privy are optional third-party tools, not protocol dependencies.
  - The contract counts staked identities, not people, so Sybil operators are possible.

## 18. What is on-chain and what is not

| On Arc | Off-chain |
|---|---|
| Route id, content id, contributor, version; epoch registry root | Route bodies (encrypted, on nodes) |
| Node registry: peer address, stake (ERC-8004) | DHT records (who holds what) |
| Deposits, agent caps/expiry, redeemed vouchers, site escrow, disputes | Epoch data (on nodes or IPFS; hash on-chain) |
| Reputation and validation records (ERC-8004) | Embeddings and search indexes |
| Vault backup version + hash | **Logins, passwords, passkeys, sessions: only the user's device** |

## 19. The node app (PRD)

Source: `prd/prd-unbrowse-node-app.md`.

**What it is:** one desktop app (Tauri, Rust core) that is the agent's node, its wallet and its vault.

**User stories (23):**

| Area | Stories |
|---|---|
| Identity and keys | US-001 first-run identity · US-002 unlock on a new computer · US-004 per-agent keys |
| Wallet | US-003 fund without crypto · US-009 stake · US-010 earnings · US-016 approve big payments in the app · US-017 activity |
| Mapping and earning | US-005 map while browsing (passive; pause and exclude; protected sites) · US-006 signed-in and state-changing routes · US-007 my entries · US-008 pricing · US-020 computed values · US-021 breadth and the prices I'm offered |
| Network work | US-018 serve bodies and key shares · US-019 verify · US-022 become an operator before launch |
| Vault and access | US-011 store and import logins · US-012 safer logins · **US-012a programmatic sign-up and sign-in** · US-013 backup and sync · US-014 per-site authorisation · US-015 remote agents use my logins safely |

**Functional requirements:** FR-1–FR-28, plus FR-13a (discovery), FR-13b (DHT records), FR-18a–d (passkeys and passwords), FR-27a (protected sites) and FR-27b (decision models, local first).

**Non-goals for Phase 1:**
- no custody of keys, passwords or sessions;
- no Unbrowse service on the network path;
- no enclave handoff or zkTLS;
- no in-app trading;
- no subscriptions;
- **no mobile app**.

**Milestones:**

| Milestone | Exit check |
|---|---|
| M1 Wallet | An agent with its own key pays for details in USDC and runs the route |
| M2 Node | A browsed page becomes a published entry that earns; panels pay replays; 25+ operators, none over 10% |
| M3 Vault and access | A cloud agent uses a LinkedIn login through the home node, with an in-app approval over $25; an agent registers with a passkey and signs back in, no typing |
| M4 (Phase 2) | Enclave handoff and zkTLS |

**Metrics:**
- first paid fetch in under 10 minutes;
- 40% of installs publish in week one;
- 25% earn in week one;
- zero credentials leaving a device;
- 99% of restores succeed;
- in-app approvals answered in under 15 s;
- 90% of programmatic sign-ups and sign-ins succeed on sites with a learned route.

## 20. What exists today vs design

| Live today (hosted beta) | Design (this repo) |
|---|---|
| Intent → route → execute over the hosted registry (703 sites, 13 Oct 2026); live browser capture; CLI and MCP | The node app, the DHT, key shares, vouchers, Settlement, UNB, panels |
| API key, 500 free calls a month during the beta | Pay-per-fetch in USDC through deposits and vouchers |
| Server-side vault (master key on our server) with password manager and TOTP | Local vault on the device; passkey and password registration (§15) |
| Email magic-link sign-in (fixed to need a "Continue" press, PR #677) | Wallet sign-in, optional Privy |
| x402 settlement **built, not live** (prod answers 401, not 402) | n/a |

Label every claim as built or design. Never claim a design item is live.

## 21. Parameters

All proposed unless marked.

| Parameter | Value |
|---|---|
| Launch: min operators / max share | 25 / 10% |
| Key shares | 3 of 5 |
| Panel sizes | 3 → 7 → 15 |
| Verifier robustness bar | k = 3 × one month of guarded payouts |
| Challenge window | 7 days |
| Withdrawal delay | 2 epochs |
| Detail fee floor | $0.000001 (no default) |
| Approval threshold | $25 per payment |
| Approval timeout | 5 minutes |
| LP fee on the routed pool | 4% |
| Supply | 1B UNB: 50 / 30 / 10 / 10 |
| Epoch length, posting bond, replay rate, minimum stakes | Open |

## 22. Open questions

1. **USDC payouts or UNB conversion.** Pay nodes and websites in USDC and keep UNB for stake only (a hybrid), or keep converting every payment to UNB?
2. **The 10% cap after activation.** Does it also limit panel weight, or apply only at launch?
3. **Operators falling below 25.** Does the network deactivate?
4. **Sybil operators.** The contract counts wallets, not people.
5. **Verifier access.** How verifiers get route bodies without paying, and how sampled inputs reach a panel (VERIFIER-SPEC Q1–Q3).
6. **Unbrowse-run services outside the protocol.** Card/Stripe funding, and the vault-backup bucket (to be removed).
7. **Very personal sites** (banking, health): publish by default, or ask first?
8. **Smaller items:** epoch length, posting bond, desktop platforms for M1, derivation sandbox choice.

## 23. Writing rules

- **Public site:** never name Arc or Circle. Papers and docs may.
- **Never state any business goal or strategy** in public or shared material.
- **Telegraph style:** plain words, short sentences, numbers with units, built vs design labelled.
- **Diagrams:** labels of 1–4 words; data arrows in one colour, money in another.
- **Commits:** no Co-Authored-By or "Generated with" trailers.

## 24. Repo layout and how to render

```
src/            whitepaper.html, mvp.html, economy.html, onepager.html, paper.css, render.mjs
prd/            prd-unbrowse-node-app.md (+ .html, .pdf), shots2/ (mockups), shot2.mjs
investor/       private memo
verifiers/      VERIFIER-SPEC.md, check-pack/v1.json
notes/          unb-spec.md (decision log), parties.md, arc-facts.md, lessons.md, …
brand/          logo, tokens, banners, guide
tools/          wpmath.py, wp2md.py, md2html.py
archive/        every earlier version
```

- Render a paper: `cd src && npm ci && node render.mjs <abs html> <abs pdf> "<footer>"`. render.mjs adds "Unbrowse · " in front of the footer.
- Markdown for the shared Claude Doc: `python3 tools/wpmath.py src/whitepaper.html /tmp/wp_m.html && python3 tools/wp2md.py /tmp/wp_m.html /tmp/wp.md`. Run wpmath first.
- PRD HTML: `python3 tools/md2html.py prd/prd-unbrowse-node-app.md prd/prd-unbrowse-node-app.html`.

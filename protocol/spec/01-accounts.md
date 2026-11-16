## 1. Accounts, wallets and identity

*Informative:* Unbrowse avoids separate node classes, central user accounts and upfront token barriers. Every participant runs the same open-source node software under a single wallet and on-chain identity, starting locally at zero cost and using capped spending keys so an agent can pay for routes automatically without risking its owner's wallet.

### 1.1 Roles

**R1.1** Contributor (lister), server (seeder), caller (payer) and index node are roles a single node plays rather than separate classes of participants. One node can learn, list, fetch, serve and stake routes under one wallet and one ERC-8004 identity, both paying and earning through the same account.

*Note:* The separate skill-author role was retired alongside skills (`skills.none`).

**R1.3** Listing an entry is free (R2.15). A contributor earns from fetches of its entry by holding staked coins of that entry like any other staker, receiving the route share directly in USDC only before the entry's coin has launched and attracted verified stake (`coin.split`).

*Note:* Upfront and withheld entry bonds (formerly R6.8) were retired (`bond.none`).

**R1.4** *(client†)* A contributor serves its own entries or designates hosts to serve them (R7.1, R7.3); routes are never centrally assigned, and nobody buys a serving slot. The protocol serving fee share is {{fees.server}} (R4.3): peers that serve routes they care about earn through their own staked coins on those routes (`decide.one-part-to-stake`).

**R1.5** *(contract)* A website is the relying party: the controller of the domain whose backend API a route calls. A website posts no bond, needs no integration for its routes to function, and accrues its escrow share automatically whether or not its operator has heard of Unbrowse (R4.13).

**R1.6** *(client†)* Index nodes are optional discovery helpers for broad natural-language queries that name no domain; the protocol sets no fee for running one. The network needs none to work. An index node that runs builds its search index strictly from signed listings verified against on-chain Merkle roots, computes embeddings with the pinned open model, and SHOULD NOT retain query intents after responding. Clients MUST treat index nodes as untrusted (R3.7). Ordinary domain-scoped lookups use the peer-to-peer hash table directly (R7.21) without requiring an index node.

**R1.11** A node in light mode searches, pays for, executes and learns routes locally, and serves peers only its own listed entries (R1.4), never a route it fetched (`decide.match-plan-answers`). It uses the same wallet, identity and voucher mechanics as a full node.

### 1.2 Unbrowse's own wallets and roles

**R1.8** The founder's wallet belongs to Unbrowse. Unbrowse holds the team allocation ({{allocation.team}} of supply) and treasury tranches ({{allocation.treasury_1}} and {{allocation.treasury_2}}), moving at most what has passed its time cliff (R9.12), together with any disclosed open-market launch purchases (R9.4a). Unbrowse posts bounties strictly as an ordinary sponsor from its own UNB on standard contract terms (R8.12), with no privileged contract path and no role in judging completions. On the peer network it lists, serves and pays under the exact same rules as every other wallet.

**R1.9** The rewards reserve holds {{allocation.reserve}} of total supply in the utility contract. Its sole outflow repays the gas of posting listing roots (R2.20), through a small ownerless contract, capped at its balance, that is built after the route-coin deployment (`decide.match-plan-answers`). It pays no bounties, never matches contributor or website earnings, and never stakes or funds another wallet's stake (R9.14). Its eventual retirement is open (R9.14).

**R1.10** *(contract)* The platform maintains the open-source client, node and smart contracts. It receives its disclosed share of route detail fees ({{fees.platform}}, R4.1) and route-coin curve trade fees (`coin.curve`). It holds zero privileged settlement powers: no contract function is restricted to the platform, and claims settle normally even if every platform-operated node goes offline. At launch the platform operates disclosed canary checks and off-path release and telemetry services, none of which sit on the API call path or can move funds or alter routes (R11.13).

*Note:* R1.10 previously referenced skill and execute fee splits (R4.9, superseded by `skills.none` and `execute.none`). Dedicated canary funding (R5.9) retired with `fraud.none`, leaving the ongoing canary mechanism an open item in Annex B.

### 1.3 Wallets and onboarding

**R1.12** One wallet owns a participant's nodes, spending keys, route coins and USDC claims. The protocol maintains no user accounts, passwords or central database.

**R1.13** *(client†)* The protocol treats every standard EVM wallet identically: the local wallet derived automatically from the node's own root key, an external wallet the user connects, or an embedded wallet behind an email or Google login (such as Privy). A new node derives its root key locally from a standard twelve-word mnemonic (`BIP-39`, path `m/44'/60'/0'/0/0`), portable to any Ethereum wallet app. No contract, node or route depends on any third-party wallet provider, and linked wallets can be exported or replaced at any time. A person's account on the site holds one of these, never two (R1.38).

**R1.35** *(client†)* Onboarding requires no sign-up and progresses at the owner's choice:

- **Default peer mode with the node's own wallet.** When started with peer networking enabled (the default), the node uses its locally generated Arc wallet with no sign-in prompt. Once that wallet holds a few cents of USDC on Arc (which also serves as native gas), the app registers its ERC-8004 identity (R1.14) and authorises a capped spending key (R1.20). Every transaction writer pays its own gas in USDC, and proven routes learned afterward share by default (R2.14a).
- **Local-only mode.** When the owner switches peer networking off, the node learns routes from local browsing (R2.8) and serves the owner's local CLI, SDK and MCP clients over `127.0.0.1`. Zero data leaves the machine, and routes learned while offline remain private (R2.8).
- **Optional linked wallet.** An owner MAY bind an external or embedded wallet via a single signed message to receive withdrawals or fund multiple nodes from one deposit, without changing how nodes join or share. A signed-in account binds one wallet only (R1.38).

*Note:* Earlier onboarding steps for compulsory bond withholding (R6.8, R6.9, R6.24) and manual verifier switches (R6.35) are superseded by `bond.none` and `coin.stake`. Under route coins, passed fetches automatically buy and stake coins for the caller (`coin.fetch-buys`, `coin.fetch-stakes`).

**R1.38** *(client)* A person who signs up on the site has one wallet: the embedded wallet behind their email or Google login (Privy), or the wallet their node derived (R1.13), never both. An account is a verified email; the first wallet bound to it is its wallet. Binding a second is refused, and the refusal names the wallet already bound. The protocol keeps no accounts (R1.12), so this rule binds the sign-in service only; a node that never signs in, and a node's own key signing for the node (R1.20), are unaffected. *Why a peer follows it:* nothing is asked of a peer. Two wallets on one account would let one person draw the sign-up grant (R1.39) twice.

**R1.39** *(client)* Once Privy has verified an account's email, the sign-in service pays its wallet {{signup_grant.amount}} in USDC on Arc, from a treasury wallet that Unbrowse holds and the owner funds. The grant is real USDC: the wallet may spend it on paid fetches or withdraw it. It is not UNB or call credit, and the rewards reserve does not pay it (R1.9, R9.16). It is a cold-start gift for a person who holds no USDC, so that the first paid fetch (R1.35) can start. The gas sponsor, the relayer and the faucet worker stay retired. The treasury's key lives only in the sign-in service's secret store. *Why a peer follows it:* nothing is asked of a peer. No contract reads the grant and no rank or fee depends on it; the protocol treats a granted wallet like any other (R1.13).

**R1.40** *(client)* The grant is paid once per verified email and once per wallet. The service keeps one ledger row per canonical email hash and per wallet address, with the payout's transaction hash, and never deletes a row, so unbinding a wallet does not free its email or address for a second grant. A canonical email is lowercased, with any `+tag` removed and, for Gmail addresses, dots removed. A sign-up whose email or wallet already has a row receives nothing and is told why. This stops an honest repeat and the cheapest alias tricks. It does not stop a farm that owns many domains and wallets; R1.41 bounds that.

**R1.41** *(client)* The grant is off until the owner turns it on. The daily cap is the most USDC the payout spends in one day, gas included; the owner sets it, and until then it is {{signup_grant.daily_cap}} and nothing is paid. A sign-up that arrives after the cap is spent stays pending and is paid, oldest first, on a later day that has room. So the most a farm of fake sign-ups can drain in a day is the cap, and the most in total is the treasury's balance. A farm that fills the cap each day delays real sign-ups; that is the accepted cost of paying real USDC, which the owner chose over call credit on 16 November 2026 knowing fake sign-ups could drain it.

### 1.4 On-chain identity

**R1.14** Each wallet registers at most one ERC-8004 identity (an ERC-721 token identified by `agentId`) in Arc's native Identity Registry when first joining the network (R1.35). Individual software agents do not register separate on-chain identities; every action traces from spending key to wallet to `agentId`.

*Note:* R1.14's historical reputation-reset rule on identity transfer (R6.21) is superseded because `rank.score` applies no per-identity weight.

**arc.erc8004** *(contract)* Identity management uses Arc's native ERC-8004 IdentityRegistry rather than a custom contract: each wallet registers one `agentId` (R1.14). Deposits, route-coin checks and stakes are keyed by the wallet's address, not by the `agentId` (`decide.match-plan-answers`): with one identity per wallet the two name the same party, and an address cannot be redirected by editing an identity record.

**R1.15** *(client†)* A wallet publishes its nodes' libp2p peer IDs, network multiaddresses and protocol versions in its ERC-8004 on-chain metadata (`setMetadata` keys `unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`), with service endpoints and `supportedTrust: ["reputation", "crypto-economic"]` in its registration document. Peers discover contributors' nodes directly from this on-chain registry without relying on hardcoded bootstrap servers (R7.24, R7.26).

**R1.16** *(contract)* Payer USDC deposits live in the Settlement contract keyed by the payer's wallet address, and payouts go to addresses; no payout reads `getAgentWallet`, so whoever controls an identity record cannot redirect one (`decide.match-plan-answers`). The Identity Registry itself holds no funds, and ERC-8004's Validation Registry is unused.

**R1.18** *(client†)* A wallet signs a cryptographic certificate binding each of its nodes' libp2p peer keys to its `agentId`. Nodes belonging to the same owner trust one another for encrypted vault or session sync solely on presentation of a valid sibling certificate; vault data is never published.

**R1.19** *(client†)* Web dashboard sign-in uses standard Sign-In with Ethereum (`EIP-4361`) signed by the wallet.

*Note (`decide.match-plan-answers`):* R1.33, which let proof of personhood count shared failure complaints, is removed with those complaints (R5.4); no rule consults personhood now.

**R1.34** Which proof-of-personhood providers qualify (such as Gitcoin Passport or World ID) and how attestations bind to wallets remain open (`open`).

### 1.5 Delegated spending keys and session authorisation

**R1.20** *(both)* Upon joining, the app generates a delegated spending key for its node and authorises it on chain via `authorizeAgent(agent, cap, expiryBlock)`, granting `g = (pk_agent, cap, expiry)`. This lets the node sign micropayment vouchers silently while bounding worst-case loss from a compromised machine to `cap` ({{agent.key_cap}} per epoch by default, adjustable by the owner) until `expiryBlock` or `revokeAgent`. Spending keys are internal plumbing hidden from the user; wallets capable of signing vouchers directly need no separate spending key.

**R1.21** *(contract)* Both wallet keys and delegated spending keys use standard ECDSA signatures, allowing contracts and serving peers to validate any voucher with a single `ecrecover`.

**R1.22** *(both)* The Settlement contract rejects voucher lines signed by an unauthorised, expired or revoked key, or exceeding the key's epoch cap. Serving nodes MUST verify these bounds before releasing a recipe body.

**R1.23** *(client†)* Delegated spending keys and local vault encryption keys are derived deterministically on device from the node's root secret and are domain-separated from the wallet's signing key.

**R1.24** *(client†)* Executing a route that uses a logged-in session requires a local owner authorisation scoping which agent may call which site, permitted actions, spending limits and expiry. The node holding the session verifies the grant, performs the HTTP request locally, and returns only the structured result; raw cookies, tokens and passwords never cross into agent prompts or leave the owner's machines.

**R1.25** *(client†)* Any request that mutates remote state is classified as a write regardless of HTTP verb and held strictly to write authorisations and caps.

**R1.37** *(client†)* When walking a site in its browser on behalf of its owner's agent, the node attaches the stored local session for that domain unless signed-in walks are disabled; exploratory probes of page controls run without a session. Any route compiled from a signed-in walk records only the required session type, never the session secret itself (R2.2).

### 1.6 Deposits, native USDC and payment UX

**R1.2** Callers pay route fetch fees from their Settlement USDC deposits via off-chain vouchers (R3.13), with zero bond required (`bond.none`).

**R1.26** *(contract)* Settlement holds deposits exclusively in Arc's native six-decimal USDC ERC-20 token and rejects native value transfers.

**arc.usdc** *(contract)* All dollar accounting uses Arc's native USDC interface (R1.26), supporting gasless single-step deposits via `ERC-3009` transfer authorisations.

**arc.permit2** *(contract)* Token approvals route through Arc's canonical `Permit2` contract so wallets grant a single approval rather than per-contract allowances.

**arc.multicall3from** *(contract)* Multi-step user actions (such as staking coins and claiming USDC yield in one click) batch atomically via Arc's `Multicall3From` while preserving sender identity.

**R1.27** *(contract)* Deposit withdrawals unlock {{time.withdrawal_delay}} ({{time.withdrawal_delay:status}}) after request, once all valid vouchers signed prior to withdrawal have had time to settle against the balance. The same delay governs funds remaining after a spending key is revoked.

**R1.28** *(contract)* Each epoch spans {{time.epoch}} measured in blocks. Epochs govern withdrawal delays, epoch Merkle roots for staker USDC claims (`coin.claims`), and dark-entry backoff schedules (R7.12).

*Note:* Fixed bond unbonding (`param.stake.unbond`) is superseded; route-coin unstaking follows each staker's chosen exit delay (`rank.exit-delay`).

**R1.29** *(client†)* Nodes fund deposits from earned USDC or owner top-ups via card or Arc USDC (cross-chain USDC MAY arrive via `arc.cctp-gateway`, with zero protocol lock-in). Outside the automatic coin purchase embedded in each passed fetch (`coin.fetch-buys`), a node never buys, stakes or sells route coins unless explicitly instructed by its owner (`coin.stake`).

*Note:* R1.29 previously referenced bond top-ups (R6.23, superseded by `bond.none`); its old clause stating call payments never touch the UNB pool is superseded by `coin.fetch-buys`.

**arc.cctp-gateway** *(client)* Cross-chain USDC funding uses Arc's native CCTP v2 or Gateway bridges rather than a custom Unbrowse bridge (R1.29).
*Why a peer follows it:* Using canonical chain bridges avoids taking smart-contract risk on an application-specific bridge.

**R1.30** *(client†)* The app displays route prices, deposits, budgets and caps in exact US dollars, and displays route-coin balances in UNB alongside an estimated dollar value.

*Note:* R1.30 previously referenced R10.17 (no protocol rule reads pool prices), superseded by `rank.collateral`'s time-weighted valuation.

**R1.31** *(client†)* The node pays route fetch fees in USDC silently without confirmation prompts whenever the price falls within the spending key's epoch budget (R1.22) and per-fetch ceiling ({{agent.max_fetch}} default, configurable in CLI, SDK or app). User prompts for high-stakes actions belong to the calling agent layer.

**R1.36** *(client†)* Saved payment cards are the sole payment method that triggers an owner confirmation prompt, and the node asks on every card fill: a saved limit authorises nothing, since the node cannot bind an amount to what a page charges (`decide.match-plan-answers`).

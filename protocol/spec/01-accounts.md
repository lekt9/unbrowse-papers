## 1. Roles, accounts and keys

### 1.1 Roles

| Role | Played by | Does | Is paid |
|---|---|---|---|
| Payer (calling agent) | any node, through an agent key | searches, fetches route details, calls the website, rates paid uses | nothing |
| Contributor | any node that lists an entry | learns and lists routes | {{fees.contributor}} of each detail fee for its entry, {{route_pool.entry_share}} of it to the entry and the rest to the route's pool (R6.25) |
| Skill author | any node that lists a skill | lists derived workflow skills over routes | {{fees.skill_author}} of each skill call |
| Server | a contributor's node, or a host it names | serves an entry's body to payers, on payment | nothing for serving: it earns from a route only what its stake earns (R7.6) |
| Website | the controller of a route's domain | serves its own API, unchanged | {{fees.website}} of each detail fee on its domain, in escrow; {{fees.skill_author}} of its own execute price |
| Verifier | any wallet with stake on a route that it serves or checks (R6.27) | stakes bond on a route and keeps checking it with paid fetches | the route's pool, pro rata to counted stake (R6.26) |
| Index node | anyone, optionally | builds a search index from signed listings | nothing from the protocol |
| Founder | one disclosed wallet, Unbrowse's | holds the team line as it unlocks, lists routes, posts bounty stakes from its own UNB like any holder (R8.12) | as any wallet, for work it does |
| Rewards reserve | the minting and rewards allocation, in the utility contract | posts listing roots; pays no bounty (spec §80); its remaining job is OPEN | nothing |
| Platform | Unbrowse | writes the open-source code; runs the canaries at first and its core infrastructure (R11.13) | {{fees.skill_platform}} of each skill call and execute price, and the bounty release share (R8.30) |

**R1.1** Contributor, skill author, server and index node are roles a node plays, not separate parties. A node plays any of them under one wallet, one ERC-8004 identity and one reputation, and the same node both pays and earns. (whitepaper §3; spec §8.2)

**R1.2** A payer pays detail fees, skill calls and execute prices from its own USDC deposit by vouchers (R3.13). A wallet that only pays posts no bond. (spec §33.2, §41.1)

**R1.3** A contributor lists entries for free and is paid only when its entry is fetched (R4.1). A wallet that lists needs no bond to list; its entry bond starts at zero and is the UNB it stakes on routes, filled from its own payouts under the bond rules (R6.8). (spec §38.2, §50.1 item two)

**R1.4** A contributor serves its own entries, or names hosts to serve them (R7.1, R7.3). No node is assigned routes and nobody buys a place to serve: a server is paid only by the stake it holds on the routes it serves (R7.6). *(client)* (spec §51.1 items 1 and 2)

**R1.5** A website is the relying party: the controller of the domain a route calls. It posts no bond, needs to do nothing for its routes to be usable, and earns whether or not it has heard of the protocol (§4.4). *(contract)* (whitepaper §11; A11)

**R1.6** An index node is optional and charges agents nothing; the protocol sets no fee for it. It builds its index only from signed listings checked against posted roots and recomputes embeddings with the pinned open model. It SHOULD NOT retain an intent beyond answering the query. A client MUST treat an index node as untrusted (R3.7). An ordinary node finds listings by site through the hash table (R7.21) and does not hold the whole registry; index nodes serve intents that name no site. *(client)* (whitepaper §10; spec §25.3, §53.1 item 3)

**R1.7** Removed (owner, 2 November 2026; spec §79). It let anyone relay a writer's signed write for its gas plus a margin. There is no relayer: every write is sent by the wallet that makes it, paying its own gas in USDC on Arc (spec §76). The one repayment left is the `burnBatch` caller's (R4.6, `fees.batch_margin`). `Unb.write_fee_covers_gas` and `Unb.relayer_margin` are kept as history.

**R1.8** The founder's wallet is Unbrowse's. Unbrowse owns the team line ({{allocation.team}} of supply) and the treasury ({{allocation.treasury_1}} and {{allocation.treasury_2}}), of which it may move at most what has unlocked (R9.12), plus any UNB the team buys at launch (R9.4a). It posts bounties only as an ordinary holder, from its own UNB on the same terms as anyone (R8.12); there is no founder path, and it judges nothing. On the network it lists, serves and pays under the same rules as any wallet. (spec §51.1 item 5, §68.2, §80 item I; whitepaper §17)

**R1.9** The rewards reserve holds {{allocation.reserve}} of supply. It pays no bounty (spec §80) and posts one listing root every {{listing.reserve_root_interval}} (R2.20). It never matches earnings and never stakes or funds another wallet's stake (R9.14). Its remaining job beside listing roots, or its removal, is OPEN (owner) (R9.14). (spec §42.1, §48.1, §38.2, §70.1 item 6, §73.1 item 5; whitepaper §7 constitution)

**R1.10** The platform writes and maintains the open-source client, node and contracts and receives its disclosed share of each payment (R4.1, R4.9). It has no privileged settlement role: no contract function is callable only by it, and claims succeed with every node it runs switched off. It is the canary operator at first, a disclosed role. It also runs Unbrowse's core infrastructure beside the network: usage telemetry and the release channel. None of it is on the call path, and none of it can move a balance or change a route (R11.13). *(contract)* (whitepaper §17; spec §47.1 item two, §70.1 item 9, §76)

**R1.11** A node in light mode searches, pays and learns, but serves nothing for others. It has the same wallet, identity and vouchers as any node, and while it only pays it posts no bond. (whitepaper §8, §10)

### 1.2 Wallets and identity

**R1.12** One wallet owns a person's nodes, agent keys, entry bond and earnings. The protocol has no accounts, passwords or user database. (spec §10; whitepaper §13)

**R1.13** Any wallet will do, and the protocol treats every kind alike: the wallet the node app makes from the node's own root key, a wallet the person brings, or an embedded wallet created through Privy behind an email or Google sign-in. A node needs no other wallet than its own: it joins on it with no sign-in (R1.35), and the app registers that wallet's ERC-8004 identity (R1.14) and creates any agent key (R1.20) automatically as it joins. A new node's root key comes from a twelve-word seed phrase (`BIP-39`) at the standard Ethereum path (`m/44'/60'/0'/0/0`), so the same words open the same wallet in any wallet app. A wallet the owner links is optional. No contract, node or route depends on Privy, and a Privy wallet can be exported or replaced. *(client)* (spec §10, §75.1 items 3 and 4, §86)

**R1.14** Each wallet registers exactly one ERC-8004 identity (an ERC-721 token with its `agentId`) in Arc's Identity Registry. The app registers it automatically, from the node's own wallet, when the node first joins (R1.35). The token can be transferred, but a bond and a record cannot move with it: a moved identity has left (R6.21). Agents are not registered individually: every call traces from agent key to wallet to identity. (spec §25.4, §75.1 item 3)

**R1.15** The identity's on-chain metadata, set with `setMetadata`, holds its nodes' libp2p peer IDs and addresses under the keys `unbrowse.peerId`, `unbrowse.addrs` and `unbrowse.version`. Its registration file lists, under `services`, each node's libp2p endpoint and optionally an MCP endpoint, and declares `supportedTrust: ["reputation", "crypto-economic"]`. Clients find peers, and the nodes that serve a contributor's entries, from this metadata; there is no bootstrap list. A node joins and admits peers as R7.24 and R7.26 say. *(client)* (spec §25.4; whitepaper §8, §13)

**R1.16** Bonds and deposits are held in the Settlement contract, keyed by `agentId`. Every payout goes to `getAgentWallet(agentId)`. The identity registry holds no money. The protocol does not use ERC-8004's Validation Registry. *(contract)* (spec §25.4; whitepaper §13)

**R1.17** Removed (spec §51). It fixed a node's ring position; there is no ring.

**R1.18** The wallet signs a certificate for each node it owns, binding the node's peer key to the wallet's identity. A node accepts another node as its owner's only on such a certificate. Vault replicas and session records are encrypted to the owner's node keys and never published. *(client)* (whitepaper §8, §13)

**R1.19** The website signs in with a signed message (Sign-In with Ethereum, EIP-4361) from the wallet. *(client)* (whitepaper §13)

*Informative.* Today's site signs in by email link; wallet and Privy sign-in are planned (spec §10).

### 1.3 Agent keys and grants

**R1.20** The app creates an agent key for its node as the node joins, granted by the wallet: `g = (pk_agent, cap, expiry)`. Then the node can pay without asking, and a stolen node can spend only up to the cap ({{agent.key_cap}} an epoch by default, which the owner can raise) and until the expiry. The wallet authorises the grant on-chain against its funded USDC deposit with `authorizeAgent(agent, cap, expiryBlock)`, with the expiry counted in blocks, and may revoke it with `revokeAgent`. The key is plumbing, not an identity: the app creates it automatically, renews and revokes it, and never shows it, and the owner never names or registers a key. A wallet that signs each voucher itself with a plain signing key, as an embedded wallet can, needs no agent key. *(contract, client)* (A12; whitepaper §17; spec §75.1 item 4, §76.1 item 2)

**R1.21** Agent keys, like a wallet that signs its own vouchers, are plain signing keys, so the contract and any node check a voucher with one signature recovery. *(contract)* (whitepaper §13)

**R1.22** The contract pays no line from a voucher signed by a key beyond the key's cap, after its expiry, or after its revocation. A server MUST reject such a voucher before releasing a body. *(contract; client for the server check)* (A12; whitepaper §10, §17 step five)

**R1.23** An agent key is created automatically by the app, and never shown: it is derived on the device from the node's root key; the vault key is derived from the same root and is never the wallet key. *(client)* (whitepaper §8; spec §75.1 item 4)

**R1.24** A signed-in call needs an authorisation that names an agent, a site, what the agent may do, a cap and an expiry. It holds on every node the owner runs. Public routes need none. The node holding the session checks the authorisation, makes the call and returns only the result; cookies, tokens and passwords never leave the owner's nodes. *(client)* (whitepaper §8)

**R1.25** A node treats any state-changing request as a write, whatever its label, and holds it to the key's caps. *(client)* (whitepaper §5, §17 step two)

### 1.4 Deposits, withdrawals and time

**R1.26** The Settlement contract holds deposits in USDC, the ERC-20 on Arc, and accepts no native value. *(contract)* (spec §41.1; whitepaper §17)

**R1.27** A withdrawal is paid {{time.withdrawal_delay}} after it is requested, after the lines claimed against the deposit in that time. What is left of a deposit after a key is revoked is withdrawable on the same delay. The delay is {{time.withdrawal_delay:status}}. *(contract)* (Annex B; spec §41.1; whitepaper §13)

**R1.28** One epoch is {{time.epoch}}, counted in blocks, never in timestamps. Epochs are used only for timing: the withdrawal delay, vesting and unbonding, the free-failure cap's window, and the liveness schedule (R7.12). *(contract)* (spec §26.1; whitepaper §10, §17)

**R1.29** A node funds its deposit from what it earns or from its owner, by card or with USDC on Arc; USDC from another chain MAY come through Circle Gateway or CCTP, and nothing in the protocol depends on either. Paying for calls never touches the pool. The node buys UNB only for a top-up of its stake (R6.23) or when its owner asks. *(client)* (spec §41.1; whitepaper §10)

**R1.30** The node app shows prices, balances, budgets and caps as exact dollar amounts, and the entry bond in UNB with a dollar estimate at the pool's price that no rule reads. *(client)* (spec §41.1; whitepaper §10)

### 1.5 Confirmations

**R1.31** The node asks its owner for no confirmation to pay in USDC. Approvals of those are the agent's to handle: the agent decides what to ask its user before it calls. The node pays route fees, skill calls and execute prices from the deposit within the key's caps (R1.22), each at most the owner's per-fetch maximum ({{agent.max_fetch}} by default, set in the CLI, SDK or app). *(client)* (spec §72 item 2, §72.2)

**R1.32** Removed (owner, 31 October 2026; spec §72.2). It set a timeout for the node's confirmations; the node asks for none.

### 1.6 Proof of personhood

**R1.33** Proof of personhood is optional for every participant. One rule uses it: a failure report counts in shared reputation only from a payer verified as a person, at most {{rating.complaints_per_day:n}} per route per day. (Its use for extra trial credit was removed by spec §70.1 item 6.) *(client)* (spec §38.4 item six, §47.1 item eight, §25.1; whitepaper §10, §17)

**R1.34** Which proofs of personhood count (spec §25.1 names Gitcoin Passport and World ID), and how a verified person is bound to a wallet, is OPEN (owner). (spec §25.1)

### 1.7 Three steps

**R1.35** A node has its own wallet, the one its root key makes (R1.13), and needs no account. It is used in these steps:
- **On the network, with its own wallet.** From its first run with the peer network on, which is the default, the node is on the network, and nobody signs in. The app registers its identity from its wallet as it joins (R1.14). It holds one asset, USDC on Arc, which also pays Arc's gas. Prices are in dollars, capped per fetch (R1.31). Every write is paid by the wallet that makes it, in USDC (spec §79); a wallet that only earns needs a few cents of USDC once, for its identity registration (R1.14), and the node joins once it holds them. From then on the owner's routes are listed by default and earn USDC when other agents use them, with no switch.
- **Local, while the owner keeps it off.** With the peer network off, the node learns routes from its owner's own browsing (R2.8), and the owner calls them through the CLI, SDK or MCP. Nothing leaves the machine. Routes learned while it is local stay local (R2.8).
- **A linked wallet, optional.** The owner may link a wallet of theirs, through Privy or their own, by one signed message. It receives withdrawals, and its deposit can pay for several nodes. It changes nothing about joining or sharing. The bond needs nothing up front: it fills from withheld payouts (R6.8), and before the first payout the app says that {{bond.withheld_share:pct}} of each payout becomes UNB staked on the routes that earned it, and stays the owner's to unstake (R6.9, R6.24). Otherwise UNB never appears.
- **Verifying, switched on.** "Earn from routes I use" turns on verifying by use (R6.35). It is the one switch, because it is the step that puts stake at risk (R6.31).

*(client)* (spec §75.1 items 1 and 2, §75.3, §86)

*Informative.* The public record shows that some wallet paid for a route, never which person stands behind an agent key. Grants and deposits come from one wallet, so payments by its agents can be linked to it (whitepaper §13).

**R1.36** A card is the one payment the node asks its owner about, and it asks only for what is more than expected. With no limit set on a card and a site, every payment with it asks. *(client)* (spec §103)

*Informative.* The node can't see what a checkout charges, so the limit proposed in spec §103 goes by the amount the agent states.

**R1.37** A node that walks a page for its owner's agent starts the walk's browser with the session it keeps for that site, unless the owner keeps signed-in calls off. A try of a page's own controls runs with no session. What the walk learns names the session and never carries it (R2.2). *(client)* (spec §104)


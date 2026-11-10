## 1. Accounts and identity

### 1.1 Roles

**R1.1** Contributor, server and index node are roles a node plays, not separate parties. A node plays any of them under one wallet, one ERC-8004 identity and one reputation, and the same node both pays and earns.

*Note:* the skill author role went with skills (`skills.none`).

**R1.3** A contributor lists entries for free (R2.15). It earns from fetches of its entry as a staker of the entry's coin, like any staker, and is paid the route's part of a line only while no coin is staked and checked (`coin.split`).

*Note:* the entry bond (R6.8) is gone (`bond.none`).

**R1.4** *(client†)* A contributor serves its own entries, or names hosts to serve them (R7.1, R7.3). No node is assigned routes and nobody buys a place to serve. The serving share is {{fees.server}} (R4.3): a node that serves a route is paid through its own stake in that route (`decide.one-part-to-stake`).

**R1.5** *(contract)* A website is the relying party: the controller of the domain a route calls. It posts no bond, needs to do nothing for its routes to be usable, and earns its share whether or not it has heard of the protocol (R4.13).

**R1.6** *(client†)* An index node is optional and charges agents nothing; the protocol sets no fee for it. It builds its index only from signed listings checked against posted roots and recomputes embeddings with the pinned open model. It SHOULD NOT retain an intent beyond answering the query. A client MUST treat an index node as untrusted (R3.7). An ordinary node finds listings by site through the hash table (R7.21) and does not hold the whole registry; index nodes serve intents that name no site.

**R1.11** A node in light mode searches, pays and learns, but serves nothing for others. It has the same wallet, identity and vouchers as any node.

### 1.2 Unbrowse's own wallets

**R1.8** The founder's wallet is Unbrowse's. Unbrowse owns the team line ({{allocation.team}} of supply) and the treasury ({{allocation.treasury_1}} and {{allocation.treasury_2}}), of which it may move at most what has unlocked (R9.12), plus any UNB the team buys at launch (R9.4a). It posts bounties only as an ordinary poster, from its own UNB on the same terms as anyone (R8.12); there is no founder path, and it judges nothing. On the network it lists, serves and pays under the same rules as any wallet.

**R1.9** The rewards reserve holds {{allocation.reserve}} of supply. It pays no bounty and posts one listing root every {{listing.reserve_root_interval}} (R2.20). It never matches earnings and never stakes or funds another wallet's stake (R9.14). Its remaining job beside listing roots, or its removal, is open (Lewis) (R9.14).

**R1.10** *(contract)* The platform writes and maintains the open-source client, node and contracts. It receives its disclosed share of each detail fee ({{fees.platform}}, R4.1) and each curve trade's fee (`coin.curve`). It has no privileged settlement role: no contract function is callable only by it, and claims succeed with every node it runs switched off. It is the canary operator at first, a disclosed role. It also runs Unbrowse's core infrastructure beside the network: usage telemetry and the release channel. None of it is on the call path, and none of it can move a balance or change a route (R11.13).

*Note:* R1.10 rested on R4.9 (skill and execute splits), superseded by `skills.none` and `execute.none`. The canary funding of R5.9 went with `fraud.none`, so what the canary role now does is a gap (Annex B).

### 1.3 Wallets

**R1.12** One wallet owns a person's nodes, agent keys, coins and earnings. The protocol has no accounts, passwords or user database.

**R1.13** *(client†)* Any wallet will do, and the protocol treats every kind alike: the wallet the node app makes from the node's own root key, a wallet the person brings, or an embedded wallet created through Privy behind an email or Google sign-in. A node needs no other wallet than its own: it joins on it with no sign-in (R1.35), and the app registers that wallet's ERC-8004 identity (R1.14) and creates any agent key (R1.20) as it joins. A new node's root key comes from a twelve-word seed phrase (`BIP-39`) at the standard Ethereum path (`m/44'/60'/0'/0/0`), so the same words open the same wallet in any wallet app. A wallet the owner links is optional. No contract, node or route depends on Privy, and a Privy wallet can be exported or replaced.

**R1.35** *(client†)* A node has its own wallet, the one its root key makes (R1.13), and needs no account. It is used in these steps:

- **On the network, with its own wallet.** From its first run with the peer network on, which is the default, the node is on the network, and nobody signs in. The app registers its identity from its wallet as it joins (R1.14). It holds one asset, USDC on Arc, which also pays Arc's gas. Prices are in dollars, capped per fetch (R1.31). Every write is paid by the wallet that makes it, in USDC; a wallet that only earns needs a few cents of USDC once, for its identity registration (R1.14), and the node joins once it holds them. From then on the owner's routes are listed by default (R2.14a).
- **Local, while the owner keeps it off.** With the peer network off, the node learns routes from its owner's own browsing (R2.8), and the owner calls them through the CLI, SDK or MCP. Nothing leaves the machine. Routes learned while it is local stay local (R2.8).
- **A linked wallet, optional.** The owner may link a wallet of theirs, through Privy or their own, by one signed message. It receives withdrawals, and its deposit can pay for several nodes. It changes nothing about joining or sharing.

*Note:* R1.35's bond step (withheld payouts, R6.8, R6.9, R6.24) and its verifying switch (R6.35) are superseded by `bond.none` and `coin.stake`. Under the chosen design a paid fetch buys and stakes the entry's coin for the payer (`coin.fetch-buys`, `coin.fetch-stakes`); the graph does not say how the app tells the owner.

### 1.4 Identity

**R1.14** Each wallet registers exactly one ERC-8004 identity (an ERC-721 token with its `agentId`) in Arc's Identity Registry. The app registers it, from the node's own wallet, when the node first joins (R1.35). Agents are not registered individually: every call traces from agent key to wallet to identity.

*Note:* R1.14's clause that a moved identity has left (R6.21) is superseded; the chosen rank reads no identity weight (`rank.score`).

**arc.erc8004** *(contract)* Identity is Arc's ERC-8004 IdentityRegistry: each wallet registers one identity (R1.14), and route coins' checks and counted stake are kept per identity. Unbrowse deploys no identity contract.

**R1.15** *(client†)* The identity's on-chain metadata, set with `setMetadata`, holds its nodes' libp2p peer IDs and addresses under the keys `unbrowse.peerId`, `unbrowse.addrs` and `unbrowse.version`. Its registration file lists, under `services`, each node's libp2p endpoint and optionally an MCP endpoint, and declares `supportedTrust: ["reputation", "crypto-economic"]`. Clients find peers, and the nodes that serve a contributor's entries, from this metadata; there is no bootstrap list. A node joins and admits peers as R7.24 and R7.26 say.

**R1.16** *(contract)* Deposits are held in the Settlement contract, keyed by `agentId`. Every payout goes to `getAgentWallet(agentId)`. The identity registry holds no money. The protocol does not use ERC-8004's Validation Registry.

**R1.18** *(client†)* The wallet signs a certificate for each node it owns, binding the node's peer key to the wallet's identity. A node accepts another node as its owner's only on such a certificate. Vault replicas and session records are encrypted to the owner's node keys and never published.

**R1.19** *(client†)* The website signs in with a signed message (Sign-In with Ethereum, EIP-4361) from the wallet.

**R1.33** *(client†)* Proof of personhood is optional for every participant. One rule uses it: a failure report counts in shared reputation only from a payer verified as a person, at most {{rating.complaints_per_day:n}} per route per day (R5.4).

**R1.34** Which proofs of personhood count (spec §25.1 names Gitcoin Passport and World ID), and how a verified person is bound to a wallet, is open (Lewis).

### 1.5 Agent keys

**R1.20** *(both)* The app creates an agent key for its node as the node joins, granted by the wallet: `g = (pk_agent, cap, expiry)`. The node can then pay without asking, and a stolen node can spend only up to the cap ({{agent.key_cap}} an epoch by default, which the owner can raise) and until the expiry. The wallet authorises the grant on chain against its funded USDC deposit with `authorizeAgent(agent, cap, expiryBlock)`, with the expiry counted in blocks, and may revoke it with `revokeAgent`. The key is plumbing, not an identity: the app creates, renews and revokes it and never shows it, and the owner never names or registers a key. A wallet that signs each voucher itself with a plain signing key, as an embedded wallet can, needs no agent key.

**R1.21** *(contract)* Agent keys, like a wallet that signs its own vouchers, are plain signing keys, so the contract and any node check a voucher with one signature recovery.

**R1.22** *(both)* The contract pays no line from a voucher signed by a key beyond the key's cap, after its expiry, or after its revocation. A server MUST reject such a voucher before releasing a body.

**R1.23** *(client†)* The app derives an agent key on the device from the node's root key and never shows it. The vault key is derived from the same root and is never the wallet key.

**R1.24** *(client†)* A signed-in call needs an authorisation that names an agent, a site, what the agent may do, a cap and an expiry. It holds on every node the owner runs. Public routes need none. The node holding the session checks the authorisation, makes the call and returns only the result; cookies, tokens and passwords never leave the owner's nodes.

**R1.25** *(client†)* A node treats any state-changing request as a write, whatever its label, and holds it to the key's caps.

**R1.37** *(client†)* A node that walks a page for its owner's agent starts the walk's browser with the session it keeps for that site, unless the owner keeps signed-in calls off. A try of a page's own controls runs with no session. What the walk learns names the session and never carries it (R2.2).

### 1.6 Deposits and money

**R1.2** A payer pays detail fees from its own USDC deposit by vouchers (R3.13). No wallet posts a bond (`bond.none`).

**R1.26** *(contract)* The Settlement contract holds deposits in USDC, the ERC-20 on Arc, and accepts no native value.

**arc.usdc** *(contract)* Money is Arc's native USDC through its six-decimal ERC-20 interface (R1.26). A deposit or payment that needs no separate approval uses USDC's ERC-3009 authorisations.

**arc.permit2** *(contract)* Token approvals go through Arc's Permit2, so a wallet signs one approval rather than an approve per contract.

**arc.multicall3from** *(contract)* A wallet's batched writes, such as staking a coin and claiming its earnings in one transaction, go through Arc's Multicall3From as the same sender.

**R1.27** *(contract)* A withdrawal is paid {{time.withdrawal_delay}} after it is requested, after the lines claimed against the deposit in that time. What is left of a deposit after a key is revoked is withdrawable on the same delay. The delay is {{time.withdrawal_delay:status}}.

**R1.28** *(contract)* One epoch is {{time.epoch}}, counted in blocks, never in timestamps. Epochs are used only for timing: the withdrawal delay, the free-failure cap's window ({{refund.window}}), the epoch roots of holders' claims (`coin.claims`), and the liveness schedule (R7.12).

*Note:* R1.28 also named unbonding (`param.stake.unbond`, superseded); unstaking is now set by each staker's exit delay (`rank.exit-delay`).

**R1.29** *(client†)* A node funds its deposit from what it earns or from its owner, by card or with USDC on Arc. USDC from another chain MAY come through CCTP or Gateway (`arc.cctp-gateway`), and nothing in the protocol depends on either. Beyond what a fetch buys for its payer (`coin.fetch-buys`), a node buys, stakes or sells a coin only when its owner asks (`coin.stake`).

*Note:* R1.29 rested on R6.23 (stake top-ups), superseded by `bond.none`. Its clause "paying for calls never touches the pool" contradicts `coin.fetch-buys`, which swaps the route's part of each fee to UNB; it is left out.

**arc.cctp-gateway** *(client)* USDC from another chain reaches a deposit through CCTP v2 or Gateway, with no bridge of Unbrowse's own (R1.29). No route-coin rule moves USDC across chains.
*Why a peer follows it:* a node funding its deposit from another chain gains by using the bridge Arc already runs rather than trusting a new one.

**R1.30** *(client†)* The node app shows prices, balances, budgets and caps as exact dollar amounts, and coin holdings in UNB with a dollar estimate.

*Note:* R1.30 rested on R10.17 (no rule reads the pool's price), superseded by `rank.collateral`, which values stake at a time-weighted price.

**R1.31** *(client†)* The node asks its owner for no confirmation to pay in USDC. Approvals are the agent's to handle: the agent decides what to ask its user before it calls. The node pays route fees from the deposit within the key's caps (R1.22), each at most the owner's per-fetch maximum ({{agent.max_fetch}} by default, set in the CLI, SDK or app).

**R1.36** *(client†)* A card is the one payment the node asks its owner about, and it asks only for what is more than expected. With no limit set on a card and a site, every payment with it asks.

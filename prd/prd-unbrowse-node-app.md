# PRD: Unbrowse Node app (node, wallet and vault)

Draft 1 · 15 October 2026, updated 24 October 2026 · Lewis Tham · Status: for review

Built on whitepaper Draft 55; Phase 1 spec Draft 46; economy Draft 42; the identity design note; and the decisions in `notes/unb-spec.md` §8–§37, which win where they differ. §33 (24 October 2026) overrides §27 and §30 on the split, the pool fee, the treasury, the reserve and staking: a detail fee splits 60/30/5/5 (contributor, site escrow, buy-and-burn, platform) and no share pays holders; skill calls and opt-in execute prices split 90/5/5; one refundable entry bond per agent, priced by the network, replaces the per-route listing and holding pledges; the pool fee is 4%, falling to 3% at 20,000 daily agents. Prices are a free market in dollars, set by each contributor, skill author or opted-in site, with no protocol default; the client suggests $0.01 a fetch, and every payment settles in UNB (spec §33, whitepaper §10). §32 discloses that the reference implementation can pass bot challenges without a person. §27, the lean design (20 October 2026), still gives the shape: the whole protocol is six steps (post one refundable entry bond and list; find, ranked on reputation, price and speed; buy per fetch, paying only for uses that passed; rate, with each rating bound to its paid receipt; get paid by claiming directly from receipts; bad actors lose reputation, and only provable fraud forfeits the bond and unvested earnings). It keeps dollar funding with automatic UNB purchase, on-chain writes paid in UNB through relayers, onboarding that can be used but never sold (sponsored first writes, trial call credits, and entry bonds lent only to named, disclosed partners), the registry in chain logs, ERC-8004 identity and reputation, and a 24-hour epoch used only for timing. The lean design removed checking panels and replays, verifier stake, disputes, epoch posting and its bonds and challenges, the cost floor and reserve top-ups, availability challenges, the failed-call cap, the published breadth signal and delegation (spec §27); §33 removed the per-route pledges, the holders' share, the starter pledge and the withheld half-claims. Stories and requirements that implemented them are kept as one-line "Removed" notes so that numbers stay stable. Screens are mockups generated for this document; numbers in them are illustrative. The mockups were drawn before the entry bond and before payments in UNB, so they may show per-entry stake, dollar-first amounts and a phone approval step; where a mockup and this text differ, the text wins.

## 1. Introduction

Every agent runs a node: the Unbrowse CLI or SDK an agent uses is its node. This app is that node, with a window for the person who owns it. It is three products in one window:

- **The node** learns routes while the user's agents browse, publishes them, holds and serves the encrypted bodies and key shares of the routes its owner opts in to hold, relays for other nodes if it has a public address, and runs the user's own signed-in calls.
- **The wallet** holds the user's on-chain identity on Arc and a UNB deposit in the Settlement contract. It pays, in UNB from that deposit, the detail fees and skill calls of the user's agents (and the execute price at any site that has opted in to one), only for uses that passed. The UNB is what the node earned, or what the node bought automatically through the pool from the owner's dollar balance (card or USDC). It receives what the user's entries and skills earn, in UNB, claimed directly from the signed receipts (the app claims automatically; spec §27.1); each claim vests for 14 epochs before it can be withdrawn. It holds the agent's one refundable **entry bond**, needed only to list routes or skills or to hold and serve them: priced by the network in dollars at the pool's time-weighted price (proposed start $10, floor $2), rising with the join rate and with proven fraud (spec §33, whitepaper §9). The bond never ranks an entry and never changes what the node earns; provable fraud forfeits the bond and every unvested earning, burned. Every on-chain write is paid with a small UNB write fee to the relayer that submits it. A new node starts with its first writes gas-sponsored and trial credits for its first calls (spec §25, §27.6, §33).
- **The vault** is a password manager. It keeps logins and live sessions on the user's machine, and lets agents anywhere use them without ever seeing them.

Today the hosted Unbrowse service does all of this centrally. It sees every call, holds credentials, and pays nobody for mapping. The app moves each of those jobs to the user's machine. The protocol then relies only on nodes and the Arc chain. Unbrowse writes the software and is not a party; the network runs on the nodes agents and people run. Unbrowse runs no service on the network's path and has no special role in the contracts. The CLI, the SDK and this app are the same node, and the client, node and contracts are 100% free and open source: "free" means the software; using a route another node learned costs a little UNB. The node works on every website: a site with no route is learned with a browser on first use, and every agent after skips the browser (measured browserless success on a fresh site is 42 of 100, September 2026). On a machine with little disk or uptime the node runs in light mode: it searches, pays and learns, but does not store or serve, and it is still a node.

**One party, many roles.** The network has three parties: nodes, websites and the Settlement contract. This app is a node, so its users are the node's two sides:

- **The owner:** the person or deployer who runs the node. Funds it, sets caps, authorises agents, chooses which services to run, and sees what the node pays and earns.
- **The agent:** acts through the node. It searches, pays, calls, and, when no node has a route, uses a normal browser, learns the route and publishes it.

Contributor, skill author, holder, relay and indexer are roles the node plays under one identity, not separate users. A node pays, in UNB, a detail fee when its agent fetches a route another node learned and a skill call when its agent fetches a skill, and pays only for uses that passed. It earns, in UNB, 60% of the detail fee when a route it learned is used and 90% of each skill call on its skill; the website earns 30% of the detail fee, 5% is bought and burned and 5% goes to the platform. Holding routes for others is not paid separately; how holding is paid is open (spec §33, whitepaper §18). **Stake prices an identity; it is never a ranking weight and never takes earnings** (spec §33): an agent that lists entries or skills, or holds routes, posts one refundable entry bond, however many entries it lists; a call-only node and a website need no bond. Capacity grows with a clean record: an agent's entries take paid calls up to $2 a day in fees plus 0.2 times its clean fees. Everything earned is the earner's once it vests (14 epochs); only provable fraud forfeits the bond and unvested earnings. Every agent runs a node; nodes pay each other for routes and are paid when theirs are used. The user stories below name the owner and, where it matters, the role.

**The app is what makes the network.** The Settlement contract is active from deployment: no operator threshold and no contract-gated testnet mode (spec §23). Nothing in the contracts guarantees a spread-out operator set at launch; one operator, the founder included, may list and hold most routes until others join. Getting independent people to install the app, post a bond and turn on its services is what spreads that out. A closed testnet pilot with a test token comes first, as an operational choice (spec §18, `notes/pilot-plan.md`); the lean contract (spec §27.7) lets it start sooner.

**The conversion gap it closes.** Two things are missing today:

- A node's owner has no simple way to get the UNB its agents pay with, other than going to an exchange.
- A node's owner cannot see what the node earns in each role.

The app fixes both. It makes the user's browser part of the network: it indexes routes as the user browses, stores the encrypted details, and serves them to agents, with no central servers in the middle. It funds agents' payments as a UNB deposit in the Settlement contract on Arc, from UNB the node earned or from dollars: the owner funds by card or USDC and the node buys the UNB it needs automatically through the pool, so the owner never buys the token by hand (decided, spec §20.1). Prices are set in dollars by each contributor, skill author or opted-in site (a free market with no protocol default; the client suggests $0.01 a fetch) and settle in UNB, so a call's dollar cost does not move with UNB; the number of UNB it takes does. UNB balances and earnings show as dollar estimates at the pool's time-weighted price, labelled as estimates. It shows each entry's earnings in real time, in UNB with a dollar estimate, and makes the moment an agent has to drive the browser itself, because no route fits, the place where mapping starts earning: the node maps the route on the fly as the agent works.

## 2. Goals

- A new user goes from install to their first agent paying for a route's details and running the route in **under 10 minutes**, funding in dollars by card or USDC inside the app while the node buys the UNB automatically, never on an exchange.
- A user who browses with an agent sees their **first published entry within one session**, and their first earnings within 24 hours of it being picked.
- Independent operators running the app's network services: proven first in the closed testnet pilot, then growing after launch so that no one operator, the founder included, lists and holds most routes for long. The contracts don't enforce this (spec §23); it is tracked and published.
- **No credential, cookie or session ever leaves the user's machine** unless the user opts in to an enclave handoff for a site.
- A user can unlock everything on a new device with **one passkey tap**, or recover with a backup key.
- Every detail fetch and execute the user's agents make is visible, with its result (passed or failed), what it paid and the rating the app signed for it. Search and running the route are free unless the site opts in, and details whose call failed are never charged.

## 3. Screens

![Overview](shots2/overview.png)

**Figure 1. Node.** Today's earnings, calls served, entries ranked best, and bodies served. Below that, a feed of routes learned while browsing, showing each one's state: published, waiting for the bond (listing paused until the agent's entry bond is posted, spec §33), over capacity (the agent's entries already took their daily capacity; further calls go to the next entry), duplicate, or updated. Toggles on the right control what the node does.

![Routes](shots2/routes.png)

**Figure 2. My routes.** Each of the user's entries, with:

- its rank among competing entries for the same route;
- its rating, from ratings bound to paid receipts (spec §27.1);
- its pass rate and detail fetches in the last 24 hours;
- its detail fee in dollars (with the UNB it takes, as an estimate), beside the market range of competing entries' fees, and its pricing mode;
- its status: best, losing ground, competing or broken;
- whether it is live under the agent's entry bond, and the share of the agent's daily capacity it used (spec §33; not yet in the mockup).

![Wallet](shots2/wallet.png)

**Figure 3. Wallet.**

- UNB held and claimed, and the UNB deposit in the Settlement contract with any pending withdrawal and its date. Each shows an estimated dollar value at the pool's time-weighted price, labelled as an estimate.
- Agent keys, each with an on-chain spending cap and expiry.
- Where today's earnings came from.
- The agent's entry bond: posted or not, its amount in UNB with a dollar estimate, and the release date if it is unbonding; the agent's capacity (today's paid calls against $2 a day plus 0.2 × clean fees); and claims still vesting (14 epochs), with the date each becomes withdrawable (spec §33; the mockup was drawn before the bond). Everything earned is the earner's once vested; no payout is refused for stake (spec §22, §33). For a newcomer, the trial-credit balance (spec §25, §27.6; not yet in the mockup); for a named partner's agent, a bond lent by the reserve ("Lent to <partner> by the network"). Recovery status.
- The identity's failure rate as a payer: the share of its paid uses its receipts marked failed, public to every contributor and holder (spec §27.3).

![Vault](shots2/vault.png)

**Figure 4. Vault.**

- Logins by type: website passkey, derived password, or stored password.
- Live sessions, held only on the node where you signed in.
- Encrypted backup, with its hash checked against Arc.
- A prompt to upgrade stored passwords to passkeys.

![Agent access](shots2/access.png)

**Figure 5. Agent access.**

- Per-site authorisations that let agents use the user's logins, with approval rules.
- How a remote agent's request is handled.
- What happens when this node is offline.

![Activity](shots2/activity.png)

**Figure 6. Activity.** Every detail fetch, skill call and execute the user's agents made: the site, what it did, what it paid in UNB, its result (passed or failed) and the rating the app signed for it. Every on-chain write the node made, with its UNB write fee, and every claim (spec §24, §27; not yet in the mockup).


## 4. User stories

Phase 1 unless marked otherwise. "Verify against Figure N" means the built screen matches the mockup's content and states. Pixel-exact matching is not required.

### US-001: Create an identity on first run

**Description:** As a new node owner, I want the app to create my wallet and identity without a seed-phrase ritual, so that I can start in a minute.

**Acceptance criteria:**

- [ ] First run generates a secp256k1 root key on the device. The key is stored encrypted in the OS keystore and unlocked by the device's passkey or biometrics.
- [ ] The app creates the user's on-chain wallet as a Circle Modular Wallet on Arc whose signer is the same passkey, with gas sponsored through Circle Gas Station, registers its ERC-8004 identity in Arc's Identity Registry, and shows its number. There is one ERC-8004 identity per wallet, not per agent or per node (spec §25). Registering is one of a new identity's first writes, gas-sponsored within the network's budget (US-028); later writes go through a relayer for a UNB write fee (US-027), funded by auto-buy (US-003).
- [ ] Registration publishes the node's libp2p peer ID, addresses and software version as on-chain metadata (`unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`) and a registration file whose `services` list the node's libp2p endpoint and, if the owner turns it on, an MCP endpoint, with `supportedTrust: ["reputation", "crypto-economic"]` (FR-48).
- [ ] The app shows a backup key once, and asks the user to confirm they have saved it before continuing. The confirmation can be skipped but is shown as "not set" under Recovery.
- [ ] No key material is sent to any server. A network capture during first run shows only Arc RPC calls and the app's update check.
- [ ] Verify against Figure 3 (Recovery card).

**Sign-in (wallet-based, any wallet):** the identity is the wallet, and it can come three ways, treated alike by the protocol:
1. **Default:** the passkey smart wallet the app creates on first run (above).
2. **Bring your own:** a browser or hardware wallet connected with WalletConnect; the app then runs under that wallet.
3. **Privy (website, optional):** email or a Google, Apple or X account creates an embedded wallet. Privy manages that key for recovery; the owner can export it or switch to their own wallet at any time.

The website signs in with Sign-In with Ethereum (EIP-4361). Whichever wallet it is signs each node's certificate, authorises agent keys on-chain and posts the entry bond. The protocol never depends on Privy. Today's site uses an email link; wallet and Privy sign-in are planned.

### US-002: Unlock on a new device

**Description:** As a node owner returning on a new computer, I want one tap to bring back my wallet and vault, so that switching devices is painless.

**Acceptance criteria:**

- [ ] On a device where the passkey is synced, unlocking decrypts the root key from its own encrypted backup (encrypted to the passkey) and shows the wallet balance and vault version.
- [ ] The app checks the vault's version and hash against Arc. If the copy it pulled is older or does not match, it refuses to load it and says why.
- [ ] Recovery with the backup key works on a device with no synced passkey.
- [ ] Live sessions are not copied to the new device. The screen says sessions stay on the node where you signed in.
- [ ] Unlocking on a new computer uses that computer's passkey or biometric prompt; there is no phone step.

### US-003: Fund agents in dollars; the node buys UNB

**Description:** As a node owner whose agent pays for routes, I want to fund my agents in dollars, by card or USDC, and have the node buy the UNB they need automatically (or use UNB my node earned), so that my agents can pay for route details and skill calls without me ever buying the token by hand. (Decided, spec §20.1.)

**Acceptance criteria:**

- [ ] "Add funds" takes dollars: card and bank transfer through Stripe (or an on-ramp partner such as MoonPay), USDC sent directly on Arc, or, as an option, USDC from another chain through Circle Gateway or CCTP. The owner never has to buy UNB by hand.
- [ ] **Auto-buy:** the node buys the UNB its agents need through the routed pool (4% pool fee, falling to 3% at 20,000 daily agents) and puts it in the user's UNB deposit in the Settlement contract on Arc, keeping the deposit above a level the owner sets. The owner can see every purchase in Activity and switch auto-buy off.
- [ ] Claimable UNB the node earned can be moved into the deposit in one tap ("Use for my agents"), and is used before any purchase.
- [ ] Agents pay detail fees, skill calls and execute prices from the deposit in UNB. Prices are set in dollars and settle in UNB: each is converted to UNB at the pool's time-weighted price when it is paid.
- [ ] Balances, the deposit, prices and budgets show a dollar estimate at the pool's time-weighted price, labelled as an estimate, with the UNB amount beside it. A budget or level entered in dollars is converted to UNB when set.
- [ ] Before the first funding, and on the funding screen, the app states plainly: prices are set in dollars, so a call's dollar cost does not move with UNB, but the number of UNB it takes does; UNB balances and earnings shown in dollars are estimates and move with UNB's price. It never claims UNB holds a stable dollar value.
- [ ] Gas on Arc is USDC, but the owner never holds it for protocol writes: each write is relayed and paid with a UNB write fee from the deposit (US-027, spec §24). Wallet creation and a new identity's first writes (registering its node, its first deposit) are gas-sponsored (US-028).
- [ ] Auto-buy also funds the entry bond and write fees (US-026, US-027), so a newcomer never handles UNB by hand.
- [ ] A withdrawal completes two epochs after it is requested, so no payer can leave ahead of what its agents signed; the screen shows the date the funds become available.
- [ ] Verify against Figure 3.

### US-004: Give an agent its own key

**Description:** As a node owner, I want each agent to have its own key with a spending cap and expiry, so that a misbehaving agent can't drain my wallet.

**Acceptance criteria:**

- [ ] "New agent key" asks for a name, a daily cap in UNB (it may be entered as a dollar estimate, converted at the pool's time-weighted price when set), an expiry date, and the payment size above which it asks for approval ($25 by default).
- [ ] The app derives a secp256k1 agent key from the root key, sets its cap and expiry on-chain through the Settlement contract's `authorizeAgent`, and shows the agent a one-time setup string or QR code. The root key is never exported.
- [ ] Revoking a key is an on-chain transaction. Vouchers it signed before revocation can still be claimed; the contract honours nothing it signs afterwards.
- [ ] Spending past the cap is rejected by the client before signing, and by the Settlement contract at claim.
- [ ] Verify against Figure 3 (Agent keys).

### US-005: Map routes while browsing

**Description:** As a node owner, in the contributor role, I want my node to learn routes passively from every page my browser loads, whether I am browsing or my agents are working, so that ordinary browsing, and the moments my agents drive the browser because no route fits, earn UNB instead of being wasted.

**Acceptance criteria:**

- [ ] With "Map while browsing" on, every first-party request the node's browser makes, from my own browsing or my agents' work, is a candidate route.
- [ ] I can pause mapping, or exclude a site, in one tap.
- [ ] A site behind bot protection (such as Cloudflare) is learned in my own browser, where the check is already passed, and its routes are marked "protected".
- [ ] Before anything is published, the node:
  - removes cookies, tokens and authorisation headers;
  - turns values tied to the user's account into parameters;
  - replaces concrete values with schema types;
  - discards response bodies.
- [ ] The node re-runs a candidate in a clean context, with an input not seen before, before publishing it.
- [ ] A candidate whose normalised body hash matches an existing entry is not published. It shows as "Duplicate · credited to its first publisher".
- [ ] Publishing needs the agent's entry bond to be posted (US-026; one bond covers every entry the agent lists), auto-bought from the dollar balance if the deposit is short, and pays the commit and reveal write fees (US-027).
- [ ] Each published entry appears in the feed with its state. Verify against Figure 1.

### US-006: Publish routes behind a sign-in and routes that change state

**Description:** As a node owner, in the contributor role, I want routes learned behind my sign-in, and routes that change things, to be shared like any other, so that the map covers what agents actually need.

**Acceptance criteria:**

- [ ] A signed-in route is published with account identifiers turned into parameters. Its body contains no value from the user's session.
- [ ] A route that changes state is labelled as a write. It lists under the agent's entry bond like any entry, and callers' approval rules (US-016) apply whenever it runs.
- [ ] A scanner checks every submission for secrets. A submission containing one is blocked, with the field named.
- [ ] Verify against Figure 1 (LinkedIn row).

### US-007: See my entries

**Description:** As a node owner, in the contributor role, I want to see how each of my entries is doing against competing entries, so that I can see what they earn. I never have to maintain them.

**Acceptance criteria:**

- [ ] For each entry, the table shows:
  - rank on its route ("1 of 3");
  - pass rate over 7 days;
  - detail fetches in the last 24 hours;
  - detail fee in dollars (with the UNB it takes, as an estimate), beside the market range (the lowest and highest detail fees of competing working entries for the same route), and pricing mode;
  - status: Best, Competing, Losing ground or Broken;
  - its rating, weighted by each rater's record (spec §27.1);
  - whether it is live, and the share of the agent's daily capacity it used (US-026).
- [ ] A broken entry needs nothing from the user: it is rated down, stops being picked, callers fall back to the next-best entry, and it keeps what it earned. There is no "update" or "withdraw" step; the node publishes a new entry on its own the next time its agents use the site. When an entry leaves the live set, it stops taking calls; the agent's bond stays posted while it lists other entries. Breakage is not fraud and never forfeits the bond or unvested earnings.
- [ ] Rank, pass rate and rating come from claimed receipts and the ERC-8004 ratings bound to them. The values can be cross-checked against a public explorer.
- [ ] Verify against Figure 2.

### US-008: Price my entries

**Description:** As a node owner, in the contributor role, I want to set my entries' detail fees by hand or let them adjust, so that I stay competitive.

**Acceptance criteria:**

- [ ] The contributor sets each entry's detail fee in dollars, free-market; there is no protocol default. The client suggests $0.01 a fetch, shown as a suggestion and not a protocol rule. The price schedule is published with the entry, and key-share holders release shares against it. Wherever the fee is set, the screen shows the market range for that route (the lowest and highest detail fees of competing working entries) and the UNB the fee takes at the pool's time-weighted price, labelled as an estimate.
- [ ] Each dollar price is converted to UNB at the pool's time-weighted price when it settles. The only protocol floor is UNB's smallest unit at settlement. A fee below a verified site owner's floor is rejected with the floor named.
- [ ] Search and running the route are never priced by the contributor.
- [ ] Each entry has a pricing mode for its detail fee:
  - **Manual:** a fixed dollar fee.
  - **Beat competitors:** the fee tracks the cheapest working competing entry, within a floor and a ceiling the contributor sets in dollars.
- [ ] The dollar-target mode was removed: every fee is a dollar price already (spec §33).
- [ ] Automatic fees update at most once per epoch, and never go below a verified site owner's floor.
- [ ] A skill author sets each skill's skill-call price in dollars the same way, with the same modes and floor; a site that opts in sets its execute price in dollars the same way.
- [ ] The contributor can charge payers more above a failure rate it sets, or refuse them, alongside the base fee and the market range (US-021, spec §27.3).
- [ ] Verify against Figure 2 (Price column).

### US-009: Post my entry bond

**Description:** As a node owner, I want my agent to post one refundable entry bond, so that it can list entries and skills and hold routes for others. The bond prices my agent's identity; it never ranks my entries and never changes what I earn (spec §33, whitepaper §9).

**Acceptance criteria:**

- [ ] The wallet shows whether the agent's entry bond is posted, its amount in UNB with a dollar estimate, and the price a new bond pays today. One bond covers every entry and skill the agent lists and every route it holds.
- [ ] The bond is priced by the network in dollars and converted to UNB at the pool's time-weighted price: proposed start $10 and floor $2. Each join pays max($2, B · (1 + α · (n + 10f − J̄) / J̄)) with α = 0.125, never below the epoch's opening price B, so the price rises with the join rate and with proven fraud and falls at most 12.5% a day when quiet (whitepaper §9, A18; values proposed, set in the pilot).
- [ ] The screen states that no bond is needed to call routes (a call-only node needs none, and websites bond nothing), that holding or bonding UNB earns nothing by itself, that a bigger bond buys neither ranking nor capacity, and that the bond is forfeited only for provable fraud (spec §33).
- [ ] The bond is released 30 epochs after the agent stops listing and holding (unbonding), longer than the 14-epoch vesting, so a fraud found late still finds it. A forfeit takes the bond and every unvested earning, burned; the screen shows the entry, the epoch and the proof.
- [ ] Verify against Figure 3 (the mockup was drawn before the bond).

### US-010: See earnings and payouts

**Description:** As a node owner, I want to see what my node earned in each role and when it becomes final, so that I trust the payouts.

**Acceptance criteria:**

- [ ] Earnings are in UNB and split into: entries (60% of every detail fee for the entry) and skills (90% of each skill call on the user's skill; no skill call means no skill earnings). Holding routes earns nothing separately; how holding is paid is open (US-018).
- [ ] Each amount shows a dollar estimate at the pool's time-weighted price, labelled as an estimate, beside the UNB amount paid. The screen states that earnings carry UNB's price risk until the owner spends them on their agents' calls or cashes them out, and never presents earnings as a fixed dollar income.
- [ ] Claimable UNB can be kept, moved into the deposit to pay for the owner's own agents' calls ("Use for my agents"), or cashed out to USDC through the pool (4% pool fee, 3% at 20,000 daily agents).
- [ ] Earnings are claimed directly from the Settlement contract with each passed receipt line, its Merkle proof and the payer's voucher signature (spec §27.1). The app claims automatically, batching lines to keep write fees low, and always within the payer's two-epoch withdrawal delay. There are no epochs to settle and no challenge window: a claimed payout is final. An entry that breaks because the site changed keeps what it earned. Each claim vests for 14 epochs before it can be withdrawn, and the screen shows the date; vested earnings are never clawed back.
- [ ] Each payout links to its on-chain claim transaction and the receipt lines it paid. A line already claimed, or marked failed, is shown as such and never claimed again.
- [ ] There is no earning cap and no lapse date (spec §22). Stake never takes earnings: the only hold is the 14-epoch vesting, and only provable fraud forfeits unvested earnings (spec §33).
- [ ] Planned (design): with Privy on the website, the owner can have earnings sent to an email address; the Privy wallet for that email holds them until the owner signs in, and can be exported or swapped for the owner's own wallet. Identity stays the wallet.
- [ ] Verify against Figure 3.

### US-010a: Removed (spec §22)

The earning-cap story was removed with the cap (spec §22). Earnings are shown in US-010; other stories keep their numbers.

### US-011: Store and import logins

**Description:** As a node owner, I want my logins in the vault, so that my agents can use the sites I use without me pasting passwords.

**Acceptance criteria:**

- [ ] The user can add a login by hand, or import from Chrome, Safari, Firefox or a CSV export.
- [ ] Each login shows its type (website passkey, derived password, stored password) and its session state.
- [ ] Agents only ever receive a reference to a login, never its value. A test agent that asks for the value gets an error.
- [ ] Verify against Figure 4.

### US-012: Safer logins by default

**Description:** As a node owner, I want new accounts to use generated passwords or passkeys, so that a leak at one site can't hurt me elsewhere.

**Acceptance criteria:**

- [ ] For a new or reset account, the node generates a password from the vault key, the domain and a counter, shaped to the site's password rules. The password is never stored, and rotating it bumps the counter.
- [ ] Where a site supports passkeys, the node creates a website passkey and stores it in the vault.
- [ ] The vault lists stored passwords that could be upgraded, with a one-click upgrade per site.
- [ ] Verify against Figure 4.

### US-012a: Register and sign in to websites programmatically

**Description:** As a node owner, I want my authorised agents to create accounts and sign in on websites by themselves, with a passkey where the site supports one and a generated password otherwise, so that an agent can start using a new site without me typing anything.

**Acceptance criteria:**

- [ ] `account.register({ site, method: "passkey" | "password", identity })` creates an account for the owner. For a passkey, the node's browser answers the site's WebAuthn `navigator.credentials.create()` with a key pair the node generates. For a password, the node derives one shaped to the site's rules and fills the sign-up form or calls the learned sign-up route.
- [ ] `account.login({ site })` signs in. The node answers `navigator.credentials.get()` with the stored passkey, or builds the WebAuthn assertion itself and calls the learned sign-in route; for a password, it fills or calls the sign-in route and adds a TOTP code from a stored seed when asked.
- [ ] Passkey private keys are stored sealed in the vault under the site's relying-party ID, with credential ID, user handle and sign count. They never leave the device; agents get only a reference.
- [ ] The first account on any site needs the owner's confirmation in the node app; later sign-ins on that site run within the agent's authorisation.
- [ ] Email or SMS verification codes the node can't read go to the owner. Bot challenges may be passed without a person (disclosed, spec §32).
- [ ] The sign-up and sign-in flows are published as routes with every value a parameter, so another node can register on that site in one call with its own owner's values.

### US-013: Back up and sync the vault

**Description:** As a node owner, I want an encrypted backup that I control, so that losing a device doesn't lose my logins.

**Acceptance criteria:**

- [ ] The vault is backed up as one encrypted file to the user's iCloud Drive or Google Drive, or any storage they choose (another of their own nodes counts). Unbrowse offers no backup storage.
- [ ] Each backup records its version and hash on Arc under the user's identity.
- [ ] Live sessions are excluded from backups by default.
- [ ] If two devices change the same entry, the newer change wins and the older one is kept in history.
- [ ] Verify against Figure 4 (Backup card).

### US-014: Authorise an agent for a site

**Description:** As a node owner, I want to choose which agents may use which of my logins, so that a research agent can't place orders.

**Acceptance criteria:**

- [ ] An authorisation names an agent key, a site, what the agent may do, an optional cap per action, and an expiry.
- [ ] Without an authorisation, a request to use the user's login on that site is refused, and the refusal is logged.
- [ ] Authorisations apply only to the user's own logins. Public routes stay usable by any of the user's agents.
- [ ] Verify against Figure 5.

### US-015: Let remote agents use my logins safely

**Description:** As a node owner whose agents run in the cloud, I want them to work on my signed-in sites without holding my passwords, so that a compromised agent leaks nothing.

**Acceptance criteria:**

- [ ] A remote agent's request reaches the owner's nodes peer to peer (libp2p, encrypted, relayed or hole-punched as needed) and goes to the node holding a live session for that site; if none, to a node holding the login, which signs in.
- [ ] The node checks the authorisation, injects the session, makes the call, and returns only the result.
- [ ] Packet captures on the agent's machine contain no cookie, token or password for the site.
- [ ] If no node holding a session is online, another of the owner's nodes with the login serves the request. Otherwise the agent gets "home node offline".
- [ ] Verify against Figure 5.

### US-016: Approve big payments in the node app

**Description:** As a node owner, I want payments over my threshold, and signed-in data moving to another site, to wait for my confirmation in the node app, so that no big purchase happens without me.

**Acceptance criteria:**

- [ ] Any payment over the agent key's threshold ($25 by default), any payment whose amount the node can't read, and any cross-site transfer of signed-in data shows a confirmation in the node app (and a desktop notification) and waits up to 5 minutes. No answer counts as declined. Other writes, such as sending a message, run without approval.
- [ ] The confirmation shows the site, the action, the amount, the cap, and the read-back that will confirm the change.
- [ ] Confirming requires the device's passkey or biometric (Touch ID, Windows Hello, or the OS keyring prompt).
- [ ] There is no phone app; an owner away from the computer misses the window and the payment is declined.

### US-017: See every detail fetch, skill call and execute my agents made

**Description:** As a node owner, I want a log of my agents' detail fetches, skill calls and executes with what each one cost, so that I can audit spending.

**Acceptance criteria:**

- [ ] Each row is a detail fetch, a skill call or an execute, and shows the time, agent, site, action, kind, amount paid in UNB (with an estimated dollar value), and result (passed or failed).
- [ ] A detail fetch shows its detail fee; reuse of the same details across tasks while that version works adds no row and no fee. A skill call shows the skill's price; it is never added to a route's detail fee. An execute shows "free" unless the site has opted in, when it shows the site's execute price.
- [ ] For each paid use, the app signs a rating bound to that receipt and records it as ERC-8004 feedback (FR-49), from the agent's own check of the result; the owner can see and correct it before it is posted. Ratings without a paid receipt behind them count for nothing, so the app never rates routes its agents did not pay for.
- [ ] Each automatic UNB purchase (US-003) shows as its own row: dollars spent, UNB bought, pool price and fee.
- [ ] Each on-chain write shows as its own row with its UNB write fee (US-027); the entry bond posted and released shows as its own row (US-026).
- [ ] A detail fetch or execute whose call failed shows "not charged".
- [ ] When a call fell back, each failed attempt's detail fetch shows "not charged", and the log shows which entry, or the browser, finally served it.
- [ ] Rows link to the row's entry in the agent's signed voucher and to its signed receipt (kind detail or execute) and, once claimed, to the on-chain claim that paid it.
- [ ] The log exports as CSV.
- [ ] Verify against Figure 6.

### US-018: Hold routes for the network

**Description:** As a node owner, in the holder and relay roles, I want to opt in to hold routes for the network and see what my node holds and serves, so that the network doesn't depend on one server. Holding is not paid separately; how holding is paid is open (spec §33, whitepaper §18). (Spec §27.2.)

**Acceptance criteria:**

- [ ] With "Hold routes" on, the owner chooses which routes to hold (by site, by suggestion from routes that lack holders, or automatically within a storage cap). Holders must be bonded agents: the node announces a route only once the agent's entry bond is posted (US-009), since other nodes ignore records from nodes without one.
- [ ] A route version's key is split 3 of 5 among the five bonded holders nearest to H(route id ∥ version); they also store the body. When the node is one of the five, it receives its key share and the body. When a holder leaves, the next-nearest bonded node takes its place, and the key is re-dealt only when the set changes.
- [ ] The node releases a share only to a client presenting a voucher that covers the detail fee, after checking on Arc that the payer has a funded deposit and an authorised key. It may refuse payers whose public failure rate is above a limit the owner sets (spec §27.3).
- [ ] The node never holds a whole key to a body the user hasn't paid for: one share cannot decrypt it, so it cannot read them.
- [ ] A "What I hold" list shows each route held, fetches served, shares released and the node's rating as a holder. It states that holding earns nothing separately today (open) and shows no projected earnings. A holder that doesn't serve is rated down and skipped by clients; there are no on-chain availability challenges (spec §27.5), and nothing is forfeited for silence.
- [ ] If the node has a public address, "Relay for others" relays traffic for nodes behind home routers.
- [ ] Bandwidth, storage, shares released and relay traffic are shown. Turning a toggle off stops that service within one minute.
- [ ] Verify against Figure 1.

### US-019: Removed (spec §27)

Checking panels were removed with the lean design; callers' own checks and ratings bound to paid receipts take their place (US-017). Other stories keep their numbers.

### US-020: Learn routes whose values the page computes

**Description:** As a node owner, in the contributor role, I want my node to work out how the page builds its signed headers and sensor values, so that routes on protected sites run over plain HTTP instead of falling back to the browser.

**Acceptance criteria:**

- [ ] Every varying field in a learned route resolves to a source node, or is listed as opaque with its name; the route shows the count.
- [ ] A header built by a site script runs over plain HTTP: the node fetches the script from the site, checks its hash and recomputes the value in the sandbox.
- [ ] A value built by a WebAssembly module recomputes by calling the module's export in the sandbox, with inputs taken from the graph.
- [ ] A value that needs a real browser runs only that step in the user's own browser; the route shows "browser-assisted, 1 step".
- [ ] When the site's script or module hash changes, the route is marked stale within one call and re-learned.
- [ ] Pixel beacons and analytics outside the goal's slice are not re-sent.
- [ ] Verify against section 9 (the dependency graph).

### US-021: See my failure rate and the prices I'm offered

**Description:** As a node owner whose agent pays for routes, I want to see my own failure rate as other nodes see it and what each candidate entry would charge me, so that I know why a price is higher or a route refuses me. (Spec §27.3; the published breadth signal is removed.)

Each payer's failure rate, the share of its paid uses its receipts marked failed, is public. Contributors and holders may charge high-failure payers more or refuse them, as merchants drop customers with too many chargebacks. There is no protocol cap.

**Acceptance criteria:**

- [ ] The wallet shows the identity's failure rate, computed from its receipts as anyone can, over the last 30 epochs and all time, with a note that contributors and holders may price by it or refuse high-failure payers.
- [ ] Before fetching, the client shows the price each candidate entry gives this payer and whether any of its holders refuse it, and ranks candidates on reputation, price and speed, giving a small share of picks to newcomers (spec §27.1).
- [ ] A contributor's pricing screen (US-008) and a holder's settings (US-018) let them set a failure-rate limit above which they charge more or refuse. The rule is published with the entry.
- [ ] The detail fee added to the voucher is the price the entry gives this payer, in dollars converted to UNB at the pool's time-weighted price, the amount against which key-share holders release shares.
- [ ] Verify against Figure 3.

### US-022: Become an operator

**Description:** As a node owner, joining in the closed testnet pilot or after launch, I want one guided step to post the entry bond and turn on every network service, so that my node does network work from the first epoch.

**Acceptance criteria:**

- [ ] "Run for the network" turns on holding routes (US-018), relaying (if the node has a public address) and indexing, each within the user's caps. The screen shows the bond needed (US-009), auto-bought from the dollar balance, and states that holding routes is not paid separately today (open, US-018).
- [ ] Peers are found from ERC-8004 identities on Arc, whose on-chain metadata carries each node's peer ID and addresses, and the libp2p DHT; the node publishes its own as metadata (FR-48). There is no bootstrap list to configure.
- [ ] The entry bond is held in the Settlement contract under the node's ERC-8004 identity, and payouts go to the identity's verified wallet (`getAgentWallet`); the ERC-8004 registry itself holds no stake (spec §25).
- [ ] The screen shows how spread out the network is, read from on-chain bonds and entries: the number of distinct bonded operators listing and holding routes and the largest operator's share of listed and held routes. It states that the contracts set no minimum or maximum (spec §23).
- [ ] During the testnet pilot, the screen says the node is on testnet with a test token.
- [ ] Verify against Figure 1 and Figure 3.

### US-023: See the contributor leaderboard

**Description:** As a node owner or a newcomer, I want to see who contributes routes and what they earn from them, so that I can see the network working and know what contributing is worth. (Advisor recommendation, 19 October 2026; spec §18.)

**Acceptance criteria:**

- [ ] A leaderboard lists identities by routes they learned that agents paid for, with this month's and all-time detail-fee earnings in UNB, routes picked, recent pass rate and sites covered.
- [ ] Every number is computed from on-chain claims and the receipts behind them, so anyone can recompute it. It shows real data only: no seeded, sample or projected rows.
- [ ] Ranking uses paid uses that passed only. Stake and token holdings never appear in the ranking or as a column.
- [ ] Each identity shows its wallet address or an ERC-8004 name it chose; the owner can hide a display name but not their on-chain record.
- [ ] Earnings are shown as past amounts only, never as projected returns, with a dollar estimate labelled as an estimate.
- [ ] The owner's own node is highlighted, with a link to its routes (Figure 2). There is no mockup yet; the board follows the routes table's style.
- [ ] During the testnet pilot, the board shows test-token amounts and says so.

### US-024: Removed (spec §27)

Delegation inside the protocol was removed with the lean design (spec §27.5). Anyone may build "back a node for a share of its earnings" on top, outside the protocol and this app. Other stories keep their numbers.

### US-025: Removed (spec §27)

Accepting delegated stake was removed with delegation (spec §27.5). Other stories keep their numbers.

### US-026: See my bond, capacity and vesting

**Description:** As a node owner, in the contributor, skill author and holder roles, I want to see my agent's entry bond, the capacity its entries have earned and the claims still vesting, and have the node fund the bond from my dollar balance, so that my node can list and hold and I know when earnings become withdrawable. (Decided, spec §33; values proposed, set from the pilot.)

**Acceptance criteria:**

- [ ] My routes (Figure 2) shows the agent's capacity: the dollar value of paid calls its entries may take today, $2 a day in fees plus 0.2 × its clean fees (fees from payers an audit cannot link to it, on uses that passed and finished vesting with no fraud), and how much it has used. Over the cap, calls go to the next entry; the screen says so and shows how capacity grows with a clean record (about doubling every 8 days for an agent always at its cap).
- [ ] The wallet shows the entry bond (posted or not, amount in UNB with a dollar estimate) and every claim still vesting, with the date each becomes withdrawable (14 epochs after the claim).
- [ ] When the bond is needed, the node uses free UNB first, then auto-buys from the dollar balance (US-003), within the owner's limits. The owner can switch auto-buy for the bond off.
- [ ] When the bond can't be posted and auto-buy can't cover it, the app warns plainly: new listings and holdings wait until it is posted. Calling routes is never blocked. **Earnings are never confiscated for stake:** everything earned is the owner's once vested.
- [ ] When the agent stops listing and holding, the bond starts unbonding, and the screen shows the release date (30 epochs).
- [ ] The bond and unvested earnings are forfeited only for provable fraud: two conflicting signed statements, or a published body that contains a credential (spec §27.1, §33). Breakage and slow serving are not fraud; they cost reputation, not the bond. Any forfeit shows with the entry, the epoch and the reason, and is burned.
- [ ] The screen states that the bond prices the agent's identity: it never buys ranking or capacity, and splitting into many agents gains nothing, since each pays its own bond and starts at the same capacity.
- [ ] A call-only node (light mode) shows that it needs no bond.

### US-027: See what each on-chain write costs

**Description:** As a node owner, I want every on-chain write my node makes to be paid in UNB from my deposit, through a relayer, and shown in Activity, so that I never need USDC for gas and can see what writing costs. (Decided, spec §24; margin size open.)

**Acceptance criteria:**

- [ ] Every protocol write (registering the node, committing and revealing routes, claiming payouts, posting and releasing the entry bond, ratings) is signed by the node as an EIP-712 request and submitted by a relayer node, which pays the USDC gas.
- [ ] The node pays the relayer a write fee in UNB from the deposit: gas at the pool's time-weighted price plus a margin whose size is open (spec §33); competition among relayers can only lower it. No part is burned.
- [ ] Before a write, the app shows the expected write fee in UNB with a dollar estimate; for routine writes (commits, reveals, claims, ratings) it applies an owner-set limit instead of asking each time.
- [ ] Activity (Figure 6) shows each write as a row: time, kind, transaction, relayer, gas, write fee in UNB and dollar estimate.
- [ ] Relaying is permissionless; the node picks among competing relayers by quoted fee. The owner never needs to hold USDC for protocol writes.
- [ ] Auto-buy (US-003) tops up the deposit for write fees like any other spending.
- [ ] A new identity's first writes (registering its node, setting its metadata, its first deposit) are gas-sponsored instead (US-028), and Activity labels them "sponsored".

### US-028: Start as a newcomer with sponsored setup and trial credits

**Description:** As a new node owner, I want my first setup to cost me no gas and a few free calls to try, so that I can see the network work before I fund anything. Nothing I'm given can be sold. (Decided, spec §25, §27.6 and §33; the pilot may tune the values.)

**Acceptance criteria:**

- [ ] Creating the wallet and the identity's first 3 writes (registering the node's ERC-8004 identity, setting its metadata, the first deposit; about $0.02 of gas in all) are gas-sponsored: through Circle Gas Station for the default passkey wallet, and with EIP-7702 batching approve-and-deposit into one sponsored call for a plain wallet. The owner sees no gas prompt. Sponsorship draws on a network-wide budget of $50 a day (one epoch is 24 hours); if today's budget is used up, the screen says so and offers the next epoch or a relayed write paid in UNB (US-027).
- [ ] The wallet shows a **trial credits** balance, worth $0.10 per identity (ten fetches at the suggested $0.01), from a network-wide budget of $20 a day: non-transferable, usable only to pay route calls, never withdrawable or sent elsewhere. Credits are spent before the deposit.
- [ ] Activity labels every call paid with credits "Trial credit: pays nobody", and the first-run screen explains why: a call paid with credits is a free sample that pays no contributor, website, burn or platform share; the contributor serves it unpaid and may decline. No share of the split pays holders, so calling your own routes with free credits earns nothing (whitepaper A19).
- [ ] Eligibility for trial credits is a registered ERC-8004 identity plus an eligibility deposit of $5, which stays the owner's as the node's own call deposit.
- [ ] An optional proof of personhood (Gitcoin Passport or World ID) unlocks five times the trial amount ($0.50). It is never required to use the app.
- [ ] If more identities qualify than today's budget covers, the rest wait for the next epoch's budget, and the screen shows the owner's place.
- [ ] Removed (spec §33): the starter pledge, since a bond lent to anyone would make fake agents free. The reserve lends entry bonds only to named partners, under an agreement disclosed before it starts, with the partner liable for any forfeit. A lent bond stays the reserve's UNB: the agent cannot sell, transfer or withdraw it, and it is recalled if the agent claims nothing for 14 epochs. At most 30% of the reserve is out as lent bonds at any time. The wallet shows a lent bond on its own line, "Lent to <partner> by the network", apart from the owner's own UNB.
- [ ] There is no airdrop of liquid UNB, and the app never presents any of these as a reward or a return.

## 5. Functional requirements

**Identity and keys**

- FR-1: The root key must be a secp256k1 key generated on the device, stored encrypted in the OS keystore (macOS Keychain, Windows DPAPI or TPM, Linux Secret Service), and unlocked by the device's passkey or biometrics.
- FR-1a: The app must accept three kinds of owner wallet and treat them alike: the default passkey smart wallet it creates, a wallet the owner brings through WalletConnect, or a Privy embedded wallet from the website. The owner wallet must sign an EIP-712 node certificate (node peer ID, device key, wallet, expiry) before a node joins the owner's other nodes, after which the vault key is delivered to the new node encrypted to its device key, peer to peer. Revoking a certificate removes the node from the owner's nodes.
- FR-1b: Website sign-in must use Sign-In with Ethereum (EIP-4361) for any of these wallets; Privy's email or social login is optional, its wallet must be exportable, and no protocol function may require Privy.
- FR-2: Agent keys must be secp256k1 keys derived from the root key. The wallet sets each key's cap and expiry on-chain through the Settlement contract's `authorizeAgent`, and revokes keys on-chain. The client enforces cap and expiry before signing, the contract enforces them at claim, and each authorisation's validity window also bounds the key's use.
- FR-3: The vault key must be derived from the root key with a fixed label, and the password seed from the vault key.
- FR-4: The app must never transmit the root key, the vault key, passwords, cookies or session tokens off the device. The only exception is the opt-in enclave handoff (Phase 2).

**Wallet and payments**

- FR-5: Agents pay detail fees, skill calls and execute prices in UNB from the user's UNB deposit in the Settlement contract on Arc. The deposit is funded with UNB the node earned, or with dollars: USDC sent directly on Arc, a card through Stripe (or an on-ramp partner such as MoonPay), or, as an option, USDC from another chain through Circle Gateway or CCTP, from which the node buys UNB through the routed pool (4% pool fee, falling to 3% at 20,000 daily agents). Gas on Arc is USDC, paid by relayers and reimbursed by UNB write fees (FR-42). A withdrawal completes two epochs (48 hours) after it is requested. Contributors, websites, skill authors and nodes are paid in UNB, and may keep it to pay for their own agents' calls or cash it out through the pool.
- FR-5a (decided, spec §20.1): the node must buy the UNB its agents need automatically through the pool from the owner's dollar balance (card or USDC), keeping the deposit above a level the owner sets, so the owner never has to buy the token by hand. Earned UNB is used first. Auto-buy also funds the entry bond and write fees (FR-41, FR-42). Every purchase must appear in Activity with its pool price and fee, and the owner can switch auto-buy off.
- FR-5b: Prices, balances, deposits, budgets and agent caps must show a dollar estimate at the pool's time-weighted price, labelled as an estimate, beside the UNB amount. Budgets and caps may be entered in dollars and are converted to UNB when set. The funding screen must state that prices are set in dollars, so a call's dollar cost does not move with UNB while the number of UNB it takes does; the app must never claim UNB holds a stable dollar value.
- FR-6: Search must be free. Every fetch of a route's details must be added to the agent key's EIP-712 running voucher in UNB (payer, agent, epoch, a cumulative amount and a Merkle root over its receipts) at the entry's detail fee, the dollar price its contributor set, converted to UNB at the pool's time-weighted price (there is no protocol default; the client suggests $0.01 a fetch; the only floor is UNB's smallest unit), with one signed call receipt binding the use to the entry (receipt kinds: detail, execute, outcome), as specified in the Phase 1 spec, §3. The client may reuse the details across tasks while that version works without paying again. Each receipt marks the use passed or failed, from the agent's own check, and the payer pays only for uses that passed. Running the route must be free, except at a site that has opted in to an execute price: there each execute is added to the voucher the same way, paid only for a call that passed, and split 90% to the site, 5% to buy and burn UNB and 5% to the platform. A detail fee splits 60% to the contributor, 30% to the website (escrow, claimed by domain proof), 5% to buy and burn UNB and 5% to the platform; no share pays holders (spec §33). Fetching a skill is its own skill call, added to the voucher at the skill author's dollar price and split 90% to the author node, 5% burned and 5% to the platform; it is never added to a route's detail fee. There is no epoch posting, cost floor or failed-call cap (spec §27.5).
- FR-6a: Contributors, skill authors and opted-in sites must set their prices in dollars, in a free market with no protocol default, and each price is published with its entry. Every payment settles in UNB at the pool's time-weighted price. The client must reject a price below a verified site owner's floor, or one that settles below UNB's smallest unit. The protocol's own dollar amounts (the entry bond, the onboarding amounts) are converted the same way.
- FR-6b: Each payee must claim directly from the Settlement contract with a passed receipt line, its Merkle proof and the payer's voucher signature (spec §27.1). The contract pays from the payer's deposit and marks the line spent, so no line is paid twice; failed lines cannot be claimed. The app must claim the owner's lines automatically, batched to keep write fees low and always within the payer's two-epoch withdrawal delay, and show each claim in Activity. Each claim vests for 14 epochs before it can be withdrawn.
- FR-7: The wallet must show UNB held and claimed, the UNB deposit in the Settlement contract and the date any pending withdrawal completes, and earnings by source (entries, skills). Every UNB amount must show an estimated dollar value at the pool's time-weighted price, labelled as an estimate; the app must never present earnings as dollar-stable.
- FR-7a: Removed (spec §22: the earning cap, free allowance and held earnings are gone; everything earned can be claimed).
- FR-7b (planned, design): with Privy on the website, earnings and website escrow can be sent to an email address; the Privy wallet for that email holds them until the owner signs in, and must be exportable or swappable for the owner's own wallet. Identity stays a wallet, and no protocol function may require Privy.

**Calling routes**

- FR-8: On a failed call, the client must automatically try the next-best entry for the same intent; when none works, the agent drives the browser itself through the node, and the route is mapped on the fly. The user never pays for details whose call failed: each failed attempt is marked failed in the voucher, and only the attempt that passed is charged.

**Node**

- FR-9: Route learning must scrub secrets, turn account values into parameters, re-verify in a clean context, and detect duplicates by normalised body hash before publishing.
- FR-10: A state-changing route must be labelled as a write when published and lists under the agent's entry bond like any entry (FR-39); the owner's approval rules (FR-17) apply whenever an agent runs it.
- FR-11: Entries must show rank on their route, rating, pass rate, detail fetches, detail fee and status, computed from claimed receipts and the ratings bound to them.
- FR-12: Each entry's detail fee must be set by its contributor in dollars, with no protocol default (the client suggests $0.01 a fetch, not a protocol rule), and settled in UNB. Every screen that shows or sets a fee must show the route's market range and the UNB it takes at the pool's time-weighted price, labelled as an estimate. Pricing must support manual and beat-competitors modes, updated at most once per epoch and respecting site floors.
- FR-13: Holding routes is opt-in, route by route (spec §27.2). Holding bodies and key shares and relaying must respect the user's storage and bandwidth caps. A key share must be released only against a voucher covering the detail fee, after an on-chain check of the payer's deposit and agent key. The node must show each route it holds, fetches served and shares released; holding is not paid separately (open, spec §33).
- FR-13a: The node must find peers from ERC-8004 identities on Arc (peer ID and addresses in on-chain metadata, FR-48) and the libp2p DHT, and publish its own peer ID and addresses as metadata; it must not depend on any bootstrap list or service run by Unbrowse. If no peer can serve a route's details, the client falls back to the browser.
- FR-13b: The node must publish signed hash-table records for the encrypted bodies it holds (keyed by content identifier) and the key shares it holds (keyed by route identifier), covered by the agent's entry bond (FR-40), valid for 2 epochs and refreshed every epoch (after the go-libp2p Kademlia defaults), return up to 20 providers (k = 20) per lookup, rate-limit `GET_PROVIDERS` per peer with libp2p's resource manager, read every content identifier from the chain rather than from the serving node, and, after paying for a body, keep the encrypted copy and announce itself as a holder.
- FR-13c: To fetch a share or body, the client must compute the route's 5 key-share holders from chain data (the five bonded holders nearest to H(route id ∥ version); they also store the body), ask the 3 with the lowest latency in parallel, and send a hedged request to a fourth if one is slow. If fewer than 3 answer, the agent uses the browser and relearns the route. A holder that doesn't serve is rated down and skipped. The hash table is used only for extra copies of the body.

**Vault and access**

- FR-14: Logins must be stored as website passkeys, derived passwords or stored passwords, with sessions kept on the node where the owner signed in (never copied to other nodes) only.
- FR-15: The vault must back up as an encrypted file, with its version and hash recorded on Arc. A stale or mismatched copy must be refused.
- FR-16: Using a login requires an authorisation for that agent and site.
- FR-17: Payments over the agent key's threshold ($25 by default), payments of unknown amount, and cross-site transfers of signed-in data require the owner's confirmation in the node app with the device's passkey or biometric. Other writes do not.
- FR-18: Remote agents' signed-in requests must reach the owner's nodes peer to peer (relayed where needed) and return only results.
- FR-18a: The node must act as a WebAuthn authenticator for its owner: answer `navigator.credentials.create()` and `get()` in its browser (for example through the Chrome DevTools Protocol WebAuthn domain's virtual authenticator, backed by the vault rather than memory), and be able to build a registration or assertion directly for a learned sign-up or sign-in route, binding the site's origin into the client data.
- FR-18b: Passkeys must be stored as vault records of kind `passkey` (relying-party ID, credential ID, user handle, sealed private key, sign count, created and last-used time). The sign count must increase on every use, and export must produce a standard credential format the owner can move to another authenticator.
- FR-18c: Password accounts must use a password derived from the password seed, the domain and a counter, shaped to the site's rules, unless the owner imports an existing one. A TOTP seed captured at sign-up must be stored in the same record.
- FR-18d: Registration must be limited to the owner's own identities, need the owner's confirmation for the first account on each site, and be rate-limited per site. Verification codes the node cannot read, and challenges it cannot pass, go to the owner (challenge passing is disclosed in FR-27).
- FR-18e: The node must speak libp2p: Noise-encrypted, peer-authenticated connections; QUIC or TCP on desktop, WebRTC or WebTransport for a browser node; Kademlia DHT; circuit relay v2 with DCUtR hole-punching. It must not depend on any Unbrowse server.
- FR-18f: One wallet must be able to own several nodes. The wallet signs a certificate binding each node's peer ID to its on-chain identity; the owner's nodes sync vault replicas peer to peer and tell each other, in records encrypted to the owner's node keys and never published to the public DHT, which sites each holds a live session for.
- FR-18g: An authorised agent's signed request must be routed to the owner's node holding a live session for the site, else to a node holding the login (which signs in and keeps the session), else answered "owner offline". Authorisations and caps apply on every node the owner runs; cookies, tokens and passwords never leave the owner's nodes.

**Client safety rules (from the spec, §13)**

- FR-19: The node must send a route's request only to that route's registered domain, and attach only that domain's cookies.
- FR-20: Route bodies are data, never code. The node must refuse a body that contains executable content.
- FR-21: Skill descriptions must reach the agent's model as quoted, length-capped data.

**Route learning**

- FR-22: The learner must build a dependency graph over requests, responses, headers, cookies, storage, computations and environment inputs, and slice it backward from the goal request.
- FR-23: Every varying request field must resolve to a source node or be reported as opaque; a route with an opaque field is browser-assisted, never silently wrong.
- FR-24: A computed value must be stored as a derivation that references the site's own script or WebAssembly module by URL and content hash, its entry function and its inputs; route bodies carry no code.
- FR-25: Derivations must run in a sandbox with no network and no persistent storage; clock and random come from the derivation's inputs.
- FR-26: A changed script or module hash must mark the derivation stale and trigger re-learning.
- FR-27: Disclosed (spec §32): the reference implementation can also pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Sites may treat both as circumventing their access controls, and whether that is lawful is a question for counsel. A check the node cannot pass goes to the user.
- FR-27a: Calls to a route marked "protected" must go out from the calling node's own browser context with only that domain's cookies; if the site demands a browser check, the call must run inside the node's browser, and a check it cannot pass goes to the user. As implemented: the node's browser keeps a persistent per-site profile; plain-HTTP first with the minted session, browser only when the site insists; challenge passing as disclosed in FR-27.
- FR-27b: Judgments in calling, browsing, learning and checking results (route choice among candidates, filling inputs from the task's own words, the next browser action, goal done or stuck, the goal request, parameter or constant, duplicate entries, real content or block page) must go through one decision-model interface (System One: Noul, Choice, Score with probabilities). The node must answer by rule first where a rule is exact, use a local Jev-family model (Jev, Clef, Clef Flash) on the device when one is installed, a hosted endpoint otherwise, batch all questions about one state into one request, and fall back to rules or a language model if no decision model is available.
- FR-29: Route learning is mechanical: a passive capture (JSON-lines of finished requests plus the agent's actions) becomes a trace and then the dependency graph with no per-site code. Asset exchanges (stylesheets, scripts, fonts, images, media) are never value origins; a `Document` or API response is.
- FR-30: A rolling response-header token (such as `x-csrf-token`, refreshed by every response) is classified as a derived value that must be re-read after each step; each run rotates it the way the jar rotates cookies.
- FR-31: A failed call self-heals: the node's browser walks the route's root page once more with capture on, the graph is recomputed from that fresh sighting, the fresh session values join the jar, and the call is retried once. A route keeps working across site changes by tracing to the root, not by going stale.
- FR-32: Steps whose only downstream product is a session value (a cookie later steps derive from) are served from the session store and never touch the network.

**Failure rates and prices**

- FR-28: The client must show the identity's own failure rate as a payer, the share of its paid uses its receipts marked failed, computed from receipts as anyone can (spec §27.3); it is public, and there is no protocol cap. Before each fetch it must show the price each candidate entry gives this payer and whether its holders refuse it, and rank candidates on reputation, price and speed, giving a small share of picks to newcomers; stake and the entry bond must never affect ranking. The contributor's pricing screen (US-008) and the holder's settings (US-018) must let them set a failure-rate limit above which they charge more or refuse. The published breadth signal is removed (spec §27.5).

**Leaderboard**

- FR-33: The leaderboard (US-023) must be derived only from on-chain claims and the receipts behind them, rank identities by paid uses that passed, never show or rank by stake or holdings, never show projected earnings, and label test-token data during the pilot.

**Delegated stake: removed (spec §27)**

- FR-34: Removed (spec §27).
- FR-35: Removed (spec §27).
- FR-36: Removed (spec §27).
- FR-37: Removed (spec §27).
- FR-38: Removed (spec §27).

**Entry bond and write fees (spec §24, §33; values proposed, set from the pilot)**

- FR-39: Listing an entry or skill, or holding a route, must need the agent's one refundable entry bond, posted in the Settlement contract under its ERC-8004 identity; one bond covers every entry the agent lists. The bond is priced by the network in dollars and converted to UNB at the pool's time-weighted price: proposed start $10, floor $2, each join paying max($2, B · (1 + α · (n + 10f − J̄) / J̄)) with α = 0.125 and J̄ the mean joins over the last 30 epochs (at least 20), never below the epoch's opening price (whitepaper §9, A18). It must be released 30 epochs after the agent leaves, and forfeited (burned) with every unvested earning only for provable fraud: two conflicting signed statements, or a published body that contains a credential (spec §27.1); never for breakage. The bond must never affect ranking or capacity. The app must show the bond, its price today and any unbonding release date. (This replaces the per-entry listing pledge, removed in spec §33.)
- FR-40: Removed (spec §33): per-route holding pledges. Holders must be bonded agents: the node must publish hash-table records only once the agent's entry bond is posted, and must ignore records from nodes without one. A call-only node must need no stake.
- FR-41: The entry bond must be funded from free UNB first, then by auto-buy from the owner's dollar balance (FR-5a), within the owner's limits. When the bond can't be posted and auto-buy can't cover it, the app must warn and pause new listings and holdings only. It must never confiscate earnings for stake: everything earned is the earner's once vested.
- FR-42: Every protocol write (registering a node, committing and revealing routes, claiming, posting and releasing the entry bond, ratings) must be signed as an EIP-712 request and submitted by a relayer, which pays the USDC gas. The node must pay the relayer a write fee in UNB from the deposit: gas at the pool's time-weighted price plus a margin whose size is open (spec §33), with no burn. The node may choose among relayers by quoted fee; relaying is permissionless.
- FR-43: Activity must show every write as its own row with its kind, transaction, relayer, gas and UNB write fee with a dollar estimate, and the entry bond posted, released or forfeited with its epoch and reason. No payout may be refused for stake; no screen may present stake as raising earnings, ranking or capacity, or a bigger bond as extra security.

**Onboarding, ERC-8004 and the registry (spec §25; values decided in spec §26, the pilot may tune them)**

- FR-44: Creating the default wallet and a new identity's first 3 writes (registering its node, setting its metadata, its first deposit; about $0.02 of gas in all) must be gas-sponsored: Circle Gas Station for the default passkey wallet; EIP-7702 to batch approve-and-deposit into one sponsored call for a plain wallet. Sponsorship draws on a total budget of $50 per epoch (24 hours), paid in Arc's USDC gas, so the reserve converts a small amount of UNB to fund it; the app's help text must say so. When the budget is used up the app must say so and offer a relayed write paid in UNB (FR-42). Later writes go through relayers (FR-42).
- FR-45: Removed (spec §33): the starter pledge. The wallet must show a bond lent by the reserve to a named, disclosed partner's agent on its own line, "Lent to <partner> by the network", apart from the owner's own UNB, with the epochs left in the 14-epoch recall window; the app must never offer to withdraw, transfer or sell it. Lent bonds outstanding are capped at 30% of the reserve. Recall (no payment claimed for 14 epochs) and forfeiture for provable fraud (the partner is liable) must be shown when they happen.
- FR-46: The wallet must show a trial-credit balance, worth $0.10 per identity: non-transferable, usable only for route calls, spent before the deposit, funded from the rewards reserve under a budget of $20 per epoch. A credit-funded call must be marked as such in the voucher and pay nobody: no contributor, website, burn or platform share (whitepaper A19); Activity must label it "Trial credit: pays nobody". No share of the split pays holders, so credits cannot reach a farmer through any role.
- FR-47: Eligibility for trial credits is a registered ERC-8004 identity plus a $5 eligibility deposit, which the app must keep as the node's own call deposit (spent on calls like any deposit). An optional proof of personhood (Gitcoin Passport, World ID) unlocks five times the trial credit and is never required. If more identities qualify than a day's budget covers, the rest wait for the next epoch's budget, and the app must show the owner's status.
- FR-48: The node must register one ERC-8004 identity per owner wallet (agent keys are authorised by the wallet, never registered individually), publish its libp2p peer ID, addresses and version as on-chain metadata (`setMetadata` keys `unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`), and keep them current. Its registration file (`agentURI`) must list each of the owner's nodes' libp2p endpoints in `services`, plus an MCP endpoint if the owner turns one on, and `supportedTrust: ["reputation", "crypto-economic"]`. Entry bonds and deposits are held in Settlement keyed by `agentId`, and payouts go to `getAgentWallet(agentId)`; the app must show that wallet and warn that transferring the identity clears it.
- FR-49: For each paid use, the app must sign a rating bound to that receipt and record it as ERC-8004 Reputation feedback: `feedbackHash` commits to the paid voucher receipt rated, `tag1` marks it as a rating, and `tag2` is the route ID (spec §25.4, §27.1). The rating comes from the agent's own check of the result, and the owner can review it. The node's index must ignore feedback with no paid receipt behind it, and weight each rating by the rater's record: its age, its spend, and how many different routes and sites it has paid for. The ERC-8004 Validation Registry is not used (spec §27.5).
- FR-50: The node must build its search registry from chain logs: each route's reveal event carries its description and response shape (field names and types) within the description length limit. Embeddings are computed locally with the pinned open model, never downloaded. A new node must start from a registry snapshot at some block, published by any index node and checked against Settlement's `registryHead`, a running hash of registry events (proposed, spec §27.8), then read newer logs in ranges of at most 10,000 blocks (Arc's `eth_getLogs` cap).
- FR-51: Removed (spec §27). Availability challenges are gone; a holder that doesn't serve is rated down and skipped (FR-13c).

**Capacity and vesting (spec §33; values proposed, set from the pilot)**

- FR-52: The app must show the agent's capacity: the dollar value of paid calls a day its entries may take, $2 plus 0.2 × its clean fees (fees from payers an audit cannot link to it, on uses that passed and finished vesting with no fraud), and what it used today. Over the cap, the client sends calls to the next entry, and the app must say so. Capacity never depends on stake (whitepaper A18). (This replaces the withheld half-claims of spec §30, removed in spec §33.)
- FR-53: Each claim must vest for 14 epochs before it can be withdrawn; the app must show the amount vesting and the date each claim becomes withdrawable. Vested earnings are never clawed back. (This replaces the under-staked grace and demotion of spec §30, removed in spec §33.)
- FR-54: Removed (spec §33): pledge top-ups (`topUpPledge`). One bond per agent leaves nothing to top up.
- FR-55: A newcomer must need no capital up front to call routes: the first writes are sponsored (FR-44) and trial credits pay its first calls (FR-46). Listing needs the entry bond (FR-39), auto-bought from the dollar balance; the app must say plainly that the bond is refundable and what it costs today.
- FR-56: Where the bond is shown, the app must state plainly that it prices the agent's identity and is not insurance for callers: it is forfeited only for provable fraud, and callers are protected by paying only for uses that passed (whitepaper §12).

## 6. Non-goals (Phase 1)

- No custody: Unbrowse never holds users' keys, passwords or sessions.
- No service run by Unbrowse on the network's path: holding, relays, indexing and peer discovery all run on users' nodes.
- No enclave handoff or split-key TLS. Offline fallback is a standby node only.
- No zkTLS proofs.
- No trading features or charts of UNB's price. The app buys UNB automatically through the pool to fund the deposit, cashes earnings out through it, and shows estimated dollar values; nothing more.
- No subscription plans, and no advisor or investor features. No delegation (removed, spec §27); there are no projected returns, rates or yield rankings.
- No mobile app in Phase 1. Approvals and unlocking happen in the desktop node app.

## 7. Design considerations

- **One window, six areas:** Node, My routes, Wallet, Vault, Agent access, Activity, with Settings. Figures 1–7 set the content and states. The visual style is a starting point.
- **Plain language.** Use "entry", "route", "your bond" and "your agents see references, never values". Avoid "EBM", "CID" and "ERC" in primary text; on-chain identifiers may appear as secondary text.
- **Money shows as a dollar estimate, with the UNB amount beside it** (spec §20.1). Estimates use the pool's time-weighted price and are labelled as estimates. Prices are set in dollars; fees, deposits, earnings and the entry bond settle in UNB; the owner funds in dollars and the node buys UNB automatically. A call's dollar cost does not move with UNB; the number of UNB it takes does. Earnings carry UNB's price risk until spent or cashed out; never show price predictions, projected returns or a fixed dollar income.
- **Every irreversible action states its consequence before the tap:** publishing a write, listing or holding for the first time (posts the entry bond), revoking, withdrawing.
- **Status colours:** green is working or best, blue is informational or updated, amber needs attention, red is broken.

## 8. Technical considerations

- **Decision models:** a local Jev-family model (Jev, Clef, Clef Flash) when installed, else the hosted System One endpoint (TypeSafe or the Codegraff gateway), pinned by model id; targets under 0.5 s per decision and one request per state. Measured on the hosted service: input filling 16/16 exact, tool choice 10/10, about 0.4 s per browser step. Local speed is a goal, not yet measured.

- **Desktop app:** Tauri (Rust core, web UI). The core holds keys, the vault, the route learner, the body store, key shares and the relay. The web UI never touches key material.
- **Browser:** reuse the existing Unbrowse client and extension relay (built, off in production) for mapping and signed-in calls.
- **Chain:** Arc (mainnet chain ID 5042). Payments as EIP-712 running vouchers in UNB, claimed line by line against UNB deposits in the Settlement contract; UNB bought and cashed out through the routed UNB/USDC pool (4% pool fee, 3% at 20,000 daily agents); gas paid in USDC by relayers, which submit EIP-712-signed protocol writes and are reimbursed by UNB write fees (spec §24); one refundable entry bond per agent, priced by the network in dollars and converted at the pool's time-weighted price, posted and released in the Settlement contract, with each claim vesting for 14 epochs; Settlement contract and call-receipt format as in the Phase 1 spec, §3 and §14; route-detail keys split into threshold key shares (3 of 5) held by bonded holders; libp2p peer relays (circuit relay with DCUtR hole-punching); ERC-8004 registries on Arc for identity (one per wallet; peer ID and addresses as metadata) and reputation (ratings committing to paid voucher receipts), with entry bonds and deposits held in Settlement keyed by `agentId` and payouts to `getAgentWallet(agentId)` (spec §25, §27); direct claims from receipt lines with Merkle proofs (spec §27.1); route descriptions and response shapes carried in reveal-event logs, read with snapshot sync; Circle Modular Wallets for the user's wallet, with Circle Gas Station and EIP-7702 batching for sponsored first writes. Contracts built and tested with Arc Foundry. Circle Gateway is optional, for funding a deposit from another chain.
- **Epoch:** 24 hours (decided, spec §26.1), used only for timing (spec §27.6): deposit withdrawals (two epochs), the 14-epoch vesting of claims, unbonding of released bonds (30 epochs), and onboarding windows. Nothing is posted per epoch.
- **Storage:** content identifiers on Arc; encrypted bodies in a local store with peer serving. There is no fallback store: if no node serves a route's details, the agent falls back to the browser.
- **Peer discovery:** peer IDs and addresses published as ERC-8004 on-chain metadata on Arc (`unbrowse.peerId`, `unbrowse.addrs`), plus the libp2p DHT. There is no bootstrap list; any registered node is a bootstrap peer.
- **Relay:** an end-to-end encrypted transport between the agent and the owner's nodes, keyed by the agent key, carried over libp2p peer relays with DCUtR so it works behind home routers. Any node with a public address can relay.
- **Telemetry:** opt-in. It never includes request or response content, site credentials, or which person stands behind an agent key.

## 9. Route learning: the dependency graph

A route is a graph, not a request: every value a call sends is traced to where it came from, and the node re-runs only what the goal needs, including values the page's own JavaScript or WebAssembly computes.

**What runs today.** The hosted learner already builds this graph for values that come from earlier responses, cookies, user inputs and generated timestamps or IDs. It slices the graph backward from the goal request and refuses chains that are cyclic or missing a response. Anything it cannot explain is marked opaque: sensor payloads, signed headers, canvas and pixel hashes, proof-of-work answers, WebAssembly output. One opaque value sends the whole route back to the browser. Closing that gap is what the node adds.

**Figure 7. One route as a graph, sliced back from the goal.** Goal: POST /api/search. Its inputs: the session cookie (from the login response), the CSRF token (from the page HTML), the user's query, and an x-sensor header computed by the site's WebAssembly module from the clock and browser readings. A pixel beacon on the page feeds nothing the goal needs and is dropped.

The search call needs the session cookie, the CSRF token from the HTML, your input and an x-sensor header the page builds in WebAssembly from the clock and browser readings; the node reruns that module instead of opening a browser, and the pixel beacon is dropped because nothing the goal needs depends on it.

| Node | Example | How its source is found |
| --- | --- | --- |
| Request | POST /api/search | The network hook captures it |
| Response value | a listing ID, a CSRF token in the HTML | Matched by value into later requests (a data edge) |
| Cookie or storage | a session cookie, a token in localStorage | Traced to the response or script that wrote it (a session edge) |
| Header or field | x-csrf, x-signature, a sensor payload | Traced to its producer: a response, a cookie or a computation |
| Computation | a script function or WebAssembly export that builds a header | Instrumented in the node's browser, with its inputs and output recorded |
| Environment input | clock, random, user agent, screen, canvas or WebGL pixels | Recorded as an input and supplied by the node at call time |
| Effect | add to cart before checkout | Ordered by the user's actions (an effect edge) |

How the node turns an opaque value into a recomputed one:

1. **Trace.** The node's browser instruments the page: fetch, XHR and WebSocket; cookie and storage writes; crypto calls; WebAssembly instantiation and every exported call; canvas and WebGL readbacks; clock and random reads. Each outgoing field is traced back to the inputs that produced it.
2. **Slice.** From the goal request, walk the graph backward and keep only the producers the goal needs. Pixel beacons and analytics that feed nothing are dropped.
3. **Pin.** A computed value is stored as a derivation: the site's own script or WebAssembly module by URL and content hash, the entry function, and its input nodes. The route body stays data: it names the site's code and never carries code of its own (FR-20 holds).
6. **Classify.** The implemented learner sorts every varying slot into exactly one of: Constant (seen unchanged, or traced to an earlier response), Derived (traced to a response value, a Set-Cookie, or a response header, including rolling tokens), Minted (a session value the node's own browsing created — cookies and header tokens with no response origin), Computed (page code must run it; the step runs in the browser), Input (the caller supplies it), or Unconfirmed (one sighting only; a second settles it). The dependency closure walks Derived origins transitively from the goal request, so only exchanges that feed the target become steps.
4. **Recompute.** At call time the node fetches that exact script or module from the site, checks its hash, and runs it in a sandbox with no network and no storage beyond the call. Clock and random come from the derivation's inputs.
5. **Fall back narrowly.** When an input can only come from a real browser (device sensors, hardware-specific pixels), only that step runs in the user's own browser on the node; the rest of the chain stays plain HTTP. A challenge the node cannot pass goes to the user (challenge passing is disclosed in FR-27).
6. **Re-learn on rotation.** Anti-bot scripts change often. A new hash marks the derivation stale and the route is re-learned; until then it loses rank, callers fall back to the next-best entry, and other entries take the calls.

The graph and slicing are live in the hosted service; tracing computations and recomputing them in a sandbox are new in the node (Phase 1, M2).

## 10. Success metrics

- Median time from install to an agent's first paid detail fetch: under 10 minutes.
- At least 40% of installs that browse with an agent publish an entry in their first week.
- At least 25% of installs with published entries earn in their first week.
- Closed testnet pilot completed before the token launch (spec §18). After launch, the number of distinct operators listing and holding routes and the largest operator's share of listed and held routes are published each epoch; the contracts enforce neither (spec §23).
- In the pilot, ratings bound to paid receipts rank a route that returns wrong but well-formed data below a correct one within a target number of paid uses (set in the pilot plan), since nobody re-runs calls independently (spec §27.7).
- Zero incidents of credentials, cookies or sessions leaving a user's device.
- Vault restores on a new device succeed in at least 99% of attempts.
- In-app approvals median under 15 seconds from request to answer.
- At least 90% of programmatic sign-ups and sign-ins on sites with a learned route succeed without the owner, except where the site asks for a check the node cannot pass or an unreadable code.
- At least 95% of detail fetches whose call failed are shown as "not charged" with a reason.

## 11. Milestones

| Milestone | Scope | Exit check |
| --- | --- | --- |
| M1 Wallet | US-001–004, US-017, US-028 | A newcomer's wallet setup, identity registration and first deposit are gas-sponsored, and its first route call is paid with trial credits and labelled as paying nobody; the owner funds in dollars by card or USDC, the node buys UNB automatically, and an agent with its own key pays for a route's details in UNB and runs the route; the purchase, the payment and their dollar estimates are visible in Activity |
| M2 Node | US-005–010, US-018, US-020–023, US-026, US-027 | The node's ERC-8004 identity carries its peer ID and addresses as metadata and peers find it from the chain alone; the node builds its search index from chain logs after a snapshot sync; a newcomer posts its entry bond, auto-bought from the dollar balance; a browsed page becomes a published entry, its commit and reveal relayed for UNB write fees shown in Activity, that is picked and earns; the app signs a rating for each paid use, and the contributor claims its share directly from the receipts, automatically, with a repeated claim rejected and each claim vesting for 14 epochs; a node that can't post the bond has new listings paused, and an agent over its daily capacity has further calls sent to the next entry; an owner opts in to hold routes as a bonded agent and sees what it holds (holding unpaid, open), and a holder that stops serving is rated down and skipped; a payer's failure rate shows in its wallet and a contributor's failure-rate limit is applied; the closed testnet pilot runs these flows with a test token before the token launch |
| M3 Vault and access | US-011–016, US-012a | A cloud agent uses a LinkedIn login through whichever of the owner's nodes holds the session, with an in-app approval for a purchase over $25; an agent registers a new account with a passkey and signs back in without the owner typing anything |
| M4 Phase 2 | Enclave handoff, zkTLS | Enclave handoff and zkTLS proofs work end to end on a test site |

## 12. Open questions

- **Operator onboarding:** how to recruit independent operators in the pilot and after launch, so the founder's share of listed and held routes falls quickly; nothing in the contracts requires it (spec §23). The reserve's lent bonds for named partners (US-028) help partners start; they are not a recruiting plan.
- **Onboarding values: decided (spec §26.2, §27.6, §33; the pilot may tune them).** First 3 writes sponsored (about $0.02), $50 a day; $5 eligibility deposit kept as the call deposit; trial credits $0.10 (×5 with proof of personhood), $20 a day, paying nobody; bonds lent only to named, disclosed partners, at most 30% of the reserve, recalled after 14 idle epochs. Still open: how the app explains a wait when a day's budget is used up.
- **Epoch length: decided (spec §26.1):** 24 hours, used only for timing.
- **Holder lookup: decided as values (spec §26.3, §27.2), implementation open to Rach's refinement:** provider records valid 2 epochs and refreshed each epoch, k = 20, rate-limited; 3 lowest-latency of the 5 holders plus a hedged fourth; holders policed by reputation, with no availability challenges. Still open: how quickly ratings catch a holder that stops serving, and how the app suggests routes that lack holders.
- **Holding pay (open, spec §33, whitepaper §18):** no share of the split pays holders, and how nodes that hold and serve routes are paid is undecided. Until it is, holding is unpaid work a node does by choice, and a route nobody holds falls back to the browser.
- **Ratings (spec §27.1):** how a rating is weighted by the rater's age, spend and breadth; the newcomers' share of picks; how the agent's own check turns into a rating; and the exact ERC-8004 tag values.
- **Failure-rate defaults (spec §27.3):** the default failure-rate limit, if any, the app suggests to contributors and holders.
- **On-ramp partner and regions** for card funding, and whether buying UNB for owners with a card or USDC inside the app, and cashing their earnings out, needs a licence in Singapore.
- **Automatic UNB purchase (decided, FR-5a):** still open are who holds the dollar balance (the owner's own USDC on Arc, or a card charged per purchase through the on-ramp), the default deposit level and purchase size, and slippage limits on each purchase.
- **Explaining price risk:** how the wallet tells owners that UNB earnings move in dollar value until spent or cashed out, and while prices stay in dollars, without showing predictions.
- **Route listing fee: resolved (spec §24).** Discoverability needs the agent's refundable entry bond (FR-39), not a fee, and it never buys ranking.
- **Fast-growing routes facing a staked rival:** removed (spec §33) with the per-entry stake of spec §30.3; there is no demotion by stake.
- **Entry bond and write-fee values (proposed, set from the pilot; spec §33):** bond start $10, floor $2, reaction speed α = 0.125; capacity $2 a day plus 0.2 × clean fees; vesting 14 epochs; unbonding 30 epochs; the relayer margin (size open, counted as $0 company income); and the default auto-buy limits for the bond and write fees.
- **Payouts to an email (planned):** how the app shows earnings or website escrow sent to an email whose owner has not yet signed in, and when the Privy sign-in replaces today's email link (FR-7b).
- **Default caps:** for new agent keys, and the approval timeout.
- **Signed-in routes on very personal sites** (banking, health): publish by default with parameters, or ask first?
- **Duplicates:** how close must a near-copy be to count as one, given that only exact normalised matches are deduplicated?
- **Desktop platforms for M1:** macOS and Linux first? (The founder's own node runs on a Steam Deck.)

* **Derivation sandbox:** a JavaScript isolate plus a WebAssembly runtime inside the node's core, or a locked-down worker in the node's own browser.
* **How much site code to pin:** the whole script by hash, or an extracted slice of the functions the value needs.
* **Recomputing anti-bot values and the law:** where re-running a site's own checks sits against its terms and anti-circumvention rules in each market, and whether a claimed site can mark its routes browser-only.

# PRD: Unbrowse Node app (node, wallet and vault)

Draft 1 · 15 October 2026 · Lewis Tham · Status: for review

Built on whitepaper Draft 26, Phase 1 spec Draft 21, economy Draft 14, and the identity design note. Screens are mockups generated for this document; numbers in them are illustrative.

## 1. Introduction

The Unbrowse protocol needs one thing installed on each user's machine. That one app is three products in one window:

- **The node** learns routes while the user's agents browse, publishes them, serves encrypted route bodies to other nodes, and runs the user's own signed-in calls.
- **The wallet** holds the user's on-chain identity on Arc. It pays for the user's agents' calls, receives earnings from the user's entries and skills, and holds stake.
- **The vault** is a password manager. It keeps logins and live sessions on the user's machine, and lets agents anywhere use them without ever seeing them.

Today the hosted Unbrowse service does all of this centrally. It sees every call, holds credentials, and pays nobody for mapping. The app moves each of those jobs to the user's machine.

**The conversion gap it closes.** Two things are missing today:

- An agent deployer has no simple way to pay per call while staying out of crypto.
- A contributor cannot see what they earn.

The app fixes both. It funds credits in USDC or fiat, shows earnings per route in real time, and makes the browser fallback (the moment an agent has to drive the browser itself) the place where mapping starts earning.

## 2. Goals

- A new user goes from install to their first agent making a paid call in **under 10 minutes**, without buying a token by hand.
- A user who browses with an agent sees their **first published entry within one session**, and their first earnings within 24 hours of it being picked.
- **No credential, cookie or session ever leaves the user's machine** unless the user opts in to an enclave handoff for a site.
- A user can unlock everything on a new device with **one passkey tap**, or recover with a backup key.
- Every call the user's agents make is visible, with its check result and what it paid. Failed calls cost nothing.

## 3. Screens

![Node](shots/node.png)

**Figure 1. Node.** Today's earnings, calls served, entries ranked best, and bodies served. Below that, a feed of routes learned while browsing, showing each one's state: published, needs a bond, duplicate, or repaired. Toggles on the right control what the node does.

![My routes](shots/routes.png)

**Figure 2. My routes.** Each of the user's entries, with:

- its rank among competing entries for the same route;
- its pass rate and calls in the last 24 hours;
- its price and pricing mode;
- the stake behind it;
- its status: best, losing ground, competing or broken.

![Wallet](shots/wallet.png)

**Figure 3. Wallet.**

- Available, vesting and credit balances.
- Agent keys, each with a spending cap and expiry.
- Where today's earnings came from.
- Stake behind entries, verifier stake against the dollar minimum, and recovery status.

![Vault](shots/vault.png)

**Figure 4. Vault.**

- Logins by type: website passkey, derived password, or stored password.
- Live sessions, held only on the home node.
- Encrypted backup, with its hash checked against Arc.
- A prompt to upgrade stored passwords to passkeys.

![Agent access](shots/access.png)

**Figure 5. Agent access.**

- Per-site authorisations that let agents use the user's logins, with approval rules.
- How a remote agent's request is handled.
- What happens when this node is offline.

![Activity](shots/activity.png)

**Figure 6. Activity.** Every call the user's agents made: the site, what it did, what it paid, and its check result.

![Phone](shots/mobile.png)

**Figure 7. Phone companion.** Left: approving an order that an agent wants to place. Right: unlocking the wallet and vault on a new device.

## 4. User stories

Phase 1 unless marked otherwise. "Verify against Figure N" means the built screen matches the mockup's content and states. Pixel-exact matching is not required.

### US-001: Create an identity on first run
**Description:** As a new user, I want the app to create my wallet and identity without a seed-phrase ritual, so that I can start in a minute.

**Acceptance criteria:**
- [ ] First run generates a secp256k1 root key on the device. The key is stored encrypted in the OS keystore and unlocked by the device's passkey or biometrics.
- [ ] The app registers an ERC-8004 identity on Arc for the wallet, and shows its number.
- [ ] The app shows a backup key once, and asks the user to confirm they have saved it before continuing. The confirmation can be skipped but is shown as "not set" under Recovery.
- [ ] No key material is sent to any server. A network capture during first run shows only Arc RPC calls and the app's update check.
- [ ] Verify against Figure 3 (Recovery card).

### US-002: Unlock on a new device
**Description:** As a returning user on a new phone or laptop, I want one tap to bring back my wallet and vault, so that switching devices is painless.

**Acceptance criteria:**
- [ ] On a device where the passkey is synced, unlocking decrypts the root key from its own encrypted backup (encrypted to the passkey) and shows the wallet balance and vault version.
- [ ] The app checks the vault's version and hash against Arc. If the copy it pulled is older or does not match, it refuses to load it and says why.
- [ ] Recovery with the backup key works on a device with no synced passkey.
- [ ] Live sessions are not copied to the new device. The screen says the sessions stay on the home node.
- [ ] Verify against Figure 7 (right).

### US-003: Fund credits without touching crypto
**Description:** As an agent deployer, I want to add credit in USDC or by card, so that my agents can pay for calls without me buying UNB.

**Acceptance criteria:**
- [ ] "Add funds" offers USDC from a wallet, or card and bank transfer through an on-ramp partner (MoonPay).
- [ ] Credits funded in USDC show as USDC. The screen states that they are converted to UNB at settlement through the in-protocol pool, and that the swap fee goes to the network.
- [ ] A user with UNB can fund credits in UNB directly.
- [ ] Withdrawals take effect two epochs after the request. The screen shows the date.
- [ ] Verify against Figure 3.

### US-004: Give an agent its own key
**Description:** As a user, I want each agent to have its own key with a spending cap and expiry, so that a misbehaving agent can't drain my wallet.

**Acceptance criteria:**
- [ ] "New agent key" asks for a name, a daily cap in UNB, an expiry date, and whether writes need approval.
- [ ] The app derives a child key from the root key and shows the agent a one-time setup string or QR code. The root key is never exported.
- [ ] Revoking a key takes effect on-chain within one block. Calls signed by the revoked key are rejected afterwards.
- [ ] Spending past the cap is rejected by the client before signing.
- [ ] Verify against Figure 3 (Agent keys).

### US-005: Map routes while browsing
**Description:** As a contributor, I want my node to learn routes from the pages my agents open, so that the browser fallback earns money instead of being wasted.

**Acceptance criteria:**
- [ ] With "Map while browsing" on, every first-party request the agent's browser makes is a candidate route.
- [ ] Before anything is published, the node:
  - removes cookies, tokens and authorisation headers;
  - turns values tied to the user's account into parameters;
  - replaces concrete values with schema types;
  - discards response bodies.
- [ ] The node re-runs a candidate in a clean context, with an input not seen before, before publishing it.
- [ ] A candidate whose normalised body hash matches an existing entry is not published. It shows as "Duplicate · credited to its first publisher".
- [ ] Each published entry appears in the feed with its state. Verify against Figure 1.

### US-006: Publish routes behind a sign-in and routes that change state
**Description:** As a contributor, I want routes learned behind my sign-in, and routes that change things, to be shared like any other, so that the map covers what agents actually need.

**Acceptance criteria:**
- [ ] A signed-in route is published with account identifiers turned into parameters. Its body contains no value from the user's session.
- [ ] A route that changes state shows "Needs bond", and publishes only after the user posts the bond from the wallet.
- [ ] A scanner checks every submission for secrets. A submission containing one is blocked, with the field named.
- [ ] Verify against Figure 1 (LinkedIn row).

### US-007: See and manage my entries
**Description:** As a contributor, I want to see how each of my entries is doing against competing entries, so that I know what to fix.

**Acceptance criteria:**
- [ ] For each entry, the table shows:
  - rank on its route ("1 of 3");
  - pass rate over 7 days;
  - calls in the last 24 hours;
  - price and pricing mode;
  - stake behind it;
  - status: Best, Competing, Losing ground or Broken.
- [ ] A broken entry offers "Update" (re-learn now) and "Withdraw". Withdrawing within the grace period keeps the unvested earnings.
- [ ] Rank and pass rate come from on-chain records and the epoch data. The values can be cross-checked against a public explorer.
- [ ] Verify against Figure 2.

### US-008: Price my entries
**Description:** As a contributor, I want to set prices by hand or let them adjust, so that I stay competitive and keep steady dollar income.

**Acceptance criteria:**
- [ ] Each entry has a pricing mode:
  - **Manual:** a fixed UNB price.
  - **Dollar target:** the price tracks a dollar amount through the pool's time-weighted average price.
  - **Beat competitors:** the price tracks the cheapest working competing entry, within a floor and a ceiling.
- [ ] Automatic prices update at most once per epoch, and never go below a verified site owner's floor.
- [ ] Verify against Figure 2 (Price column).

### US-009: Stake behind entries
**Description:** As a contributor, I want to optionally stake UNB behind my entries, so that they get more traffic while they work.

**Acceptance criteria:**
- [ ] "Stake behind entries" moves UNB from Available to stake, for all of the user's entries or for chosen ones.
- [ ] The screen explains three things:
  - stake raises ranking on a log scale;
  - it helps only entries that pass;
  - it is slashed only for proven manipulation.
- [ ] Unstaking takes effect after the published delay.
- [ ] Verify against Figure 2 and Figure 3.

### US-010: See earnings and vesting
**Description:** As a contributor, I want to see what I earned and when it unlocks, so that I trust the payouts.

**Acceptance criteria:**
- [ ] Earnings are split into: entries (55% of calls served), skills (5% when chosen), serving bodies, and replays.
- [ ] Vesting shows the unvested total, the daily release, and any clawback with its reason (for example, "entry failed past grace period").
- [ ] Each payout links to the epoch it was settled in.
- [ ] Verify against Figure 3.

### US-011: Store and import logins
**Description:** As a user, I want my logins in the vault, so that my agents can use the sites I use without me pasting passwords.

**Acceptance criteria:**
- [ ] The user can add a login by hand, or import from Chrome, Safari, Firefox or a CSV export.
- [ ] Each login shows its type (website passkey, derived password, stored password) and its session state.
- [ ] Agents only ever receive a reference to a login, never its value. A test agent that asks for the value gets an error.
- [ ] Verify against Figure 4.

### US-012: Safer logins by default
**Description:** As a user, I want new accounts to use generated passwords or passkeys, so that a leak at one site can't hurt me elsewhere.

**Acceptance criteria:**
- [ ] For a new or reset account, the node generates a password from the vault key, the domain and a counter, shaped to the site's password rules. The password is never stored, and rotating it bumps the counter.
- [ ] Where a site supports passkeys, the node creates a website passkey and stores it in the vault.
- [ ] The vault lists stored passwords that could be upgraded, with a one-click upgrade per site.
- [ ] Verify against Figure 4.

### US-013: Back up and sync the vault
**Description:** As a user, I want an encrypted backup that I control, so that losing a device doesn't lose my logins.

**Acceptance criteria:**
- [ ] The vault is backed up as one encrypted file to the user's iCloud Drive or Google Drive, or to an Unbrowse bucket if they have neither.
- [ ] Each backup records its version and hash on Arc under the user's identity.
- [ ] Live sessions are excluded from backups by default.
- [ ] If two devices change the same entry, the newer change wins and the older one is kept in history.
- [ ] Verify against Figure 4 (Backup card).

### US-014: Authorise an agent for a site
**Description:** As a user, I want to choose which agents may use which of my logins, so that a research agent can't place orders.

**Acceptance criteria:**
- [ ] An authorisation names an agent key, a site, what the agent may do, an optional cap per action, and an expiry.
- [ ] Without an authorisation, a request to use the user's login on that site is refused, and the refusal is logged.
- [ ] Authorisations apply only to the user's own logins. Public routes stay usable by any of the user's agents.
- [ ] Verify against Figure 5.

### US-015: Let remote agents use my logins safely
**Description:** As a user running agents in the cloud, I want them to work on my signed-in sites without holding my passwords, so that a compromised agent leaks nothing.

**Acceptance criteria:**
- [ ] A remote agent's request goes through an encrypted relay to the home node.
- [ ] The node checks the authorisation, injects the session, makes the call, and returns only the result.
- [ ] Packet captures on the agent's machine contain no cookie, token or password for the site.
- [ ] If the home node is offline and a standby node is set, the standby serves the request. Otherwise the agent gets "home node offline".
- [ ] Verify against Figure 5.

### US-016: Approve writes on my phone
**Description:** As a user, I want writes, and signed-in data moving to another site, to wait for my tap, so that nothing irreversible happens without me.

**Acceptance criteria:**
- [ ] Any state-changing request, and any cross-site transfer of signed-in data, sends a push to the phone companion and waits up to 5 minutes. No answer counts as declined.
- [ ] The approval screen shows the site, the action, the amount, the cap, and the read-back that will confirm the change.
- [ ] Approval requires the phone's biometric or passkey.
- [ ] Verify against Figure 7 (left).

### US-017: See every call my agents made
**Description:** As a user, I want a log of my agents' calls with what each one cost, so that I can audit spending.

**Acceptance criteria:**
- [ ] Each row shows the time, agent, site, action, amount paid, and check result.
- [ ] Failed calls show "not charged".
- [ ] Rows link to the signed voucher entry for that call.
- [ ] The log exports as CSV.
- [ ] Verify against Figure 6.

### US-018: Serve encrypted bodies
**Description:** As a contributor, I want my node to hold and serve encrypted route bodies, so that the network doesn't depend on one server.

**Acceptance criteria:**
- [ ] With "Serve encrypted bodies" on, the node stores bodies up to the user's cap and serves them to peers by content identifier.
- [ ] The node never holds keys to bodies the user hasn't paid for, so it cannot read them.
- [ ] Bandwidth and storage used are shown. Turning the toggle off stops serving within one minute.
- [ ] Verify against Figure 1.

### US-019: Verify (Phase 2)
**Description:** As a staker, I want to join replay panels, so that I earn from usage by checking routes.

**Acceptance criteria:**
- [ ] The toggle is disabled until the user's verifier stake meets the dollar minimum and network verification is open. The reason is shown.
- [ ] When drawn into a panel, the node replays the call on example inputs, commits its result, then reveals it.
- [ ] The node never verifies the user's own entries, or entries competing with them.
- [ ] Verify against Figure 1 and Figure 3.

## 5. Functional requirements

**Identity and keys**
- FR-1: The root key must be a secp256k1 key generated on the device, stored encrypted in the OS keystore (macOS Keychain, Windows DPAPI or TPM, Linux Secret Service), and unlocked by the device's passkey or biometrics.
- FR-2: Agent keys must be child keys derived from the root key, each with a cap and expiry recorded on-chain.
- FR-3: The vault key must be derived from the root key with a fixed label, and the password seed from the vault key.
- FR-4: The app must never transmit the root key, the vault key, passwords, cookies or session tokens off the device. The only exception is the opt-in enclave handoff (Phase 2).

**Wallet and payments**
- FR-5: Credits may be funded in UNB, in USDC, or in fiat through an on-ramp. USDC is converted at settlement through the in-protocol pool.
- FR-6: Every call and every version fetch must be recorded in the agent's signed running voucher, as specified in the Phase 1 spec, §3.
- FR-7: The wallet must show available, vesting and credit balances, earnings by source, and clawbacks with reasons.

**Node**
- FR-8: Route learning must scrub secrets, turn account values into parameters, re-verify in a clean context, and detect duplicates by normalised body hash before publishing.
- FR-9: Publishing a state-changing route must require a bond.
- FR-10: Entries must show rank on their route, pass rate, calls, price, stake and status, using on-chain and epoch data.
- FR-11: Pricing must support manual, dollar-target and beat-competitors modes, updated at most once per epoch and respecting site floors.
- FR-12: Serving encrypted bodies must respect the user's storage and bandwidth caps.

**Vault and access**
- FR-13: Logins must be stored as website passkeys, derived passwords or stored passwords, with sessions kept on the home node only.
- FR-14: The vault must back up as an encrypted file, with its version and hash recorded on Arc. A stale or mismatched copy must be refused.
- FR-15: Using a login requires an authorisation for that agent and site.
- FR-16: Writes, and cross-site transfers of signed-in data, require phone approval.
- FR-17: Remote agents' signed-in requests must go through the relay to the home node and return only results.

**Client safety rules (from the spec, §13)**
- FR-18: The node must send a route's request only to that route's registered domain, and attach only that domain's cookies.
- FR-19: Route bodies are data, never code. The node must refuse a body that contains executable content.
- FR-20: Skill descriptions must reach the agent's model as quoted, length-capped data.

## 6. Non-goals (Phase 1)

- No custody: Unbrowse never holds users' keys, passwords or sessions.
- No running of signed-in routes by the hosted client.
- No verifier mode until network verification opens (US-019 is Phase 2).
- No enclave handoff or split-key TLS. Offline fallback is a standby node only.
- No zkTLS proofs.
- No in-app trading or charts of UNB's price, beyond showing dollar values.
- No subscription plans, and no advisor or investor features.
- No full node on mobile. The phone is a companion for approvals and unlocking.

## 7. Design considerations

- **One window, six areas:** Node, My routes, Wallet, Vault, Agent access, Activity, with Settings. Figures 1–7 set the content and states. The visual style is a starting point.
- **Plain language.** Use "entry", "route", "stake behind entries" and "your agents see references, never values". Avoid "EBM", "CID" and "ERC" in primary text; on-chain identifiers may appear as secondary text.
- **Money shows in UNB with a dollar estimate.** Never show price predictions.
- **Every irreversible action states its consequence before the tap:** publishing a write, staking, revoking, withdrawing.
- **Status colours:** green is working or best, blue is informational or repaired, amber needs attention, red is broken.

## 8. Technical considerations

- **Desktop app:** Tauri (Rust core, web UI). The core holds keys, the vault, the route learner, the body store and the relay server. The web UI never touches key material.
- **Browser:** reuse the existing Unbrowse client and extension relay (built, off in production) for mapping and signed-in calls.
- **Chain:** Arc. Settlement contract and voucher format as in the Phase 1 spec, §14. ERC-8004 for identity and reputation, ERC-8183 for requests for indexing.
- **Storage:** content identifiers on Arc; encrypted bodies in a local store with peer serving; Unbrowse's object store as the fallback.
- **Relay:** an end-to-end encrypted transport between agent and home node, keyed by the agent key, that works behind home routers. The transport itself is an open question.
- **Phone companion:** React Native. Push notifications for approvals; passkey for unlock; no full node.
- **Telemetry:** opt-in. It never includes request or response content, site credentials, or which person stands behind an agent key.

## 9. Success metrics

- Median time from install to the first paid agent call: under 10 minutes.
- At least 40% of installs that browse with an agent publish an entry in their first week.
- At least 25% of installs with published entries earn in their first week.
- Zero incidents of credentials, cookies or sessions leaving a user's device.
- Vault restores on a new device succeed in at least 99% of attempts.
- Phone approvals median under 15 seconds from request to answer.
- At least 95% of failed calls are shown as "not charged" with a reason.

## 10. Milestones

| Milestone | Scope | Exit check |
| --- | --- | --- |
| M1 Wallet | US-001–004, US-017 | An agent with its own key makes a paid call funded in USDC, visible in Activity |
| M2 Node | US-005–010, US-018 | A browsed page becomes a published entry that is picked and earns |
| M3 Vault and access | US-011–016 | A cloud agent uses a LinkedIn login through the home node, with a phone approval for a send |
| M4 Phase 2 | US-019, enclave handoff, zkTLS | Verification opens under the dollar bar |

## 11. Open questions

- **Root key:** private key unlocked by a passkey (as above), or a passkey as the root controlling a smart wallet? This depends on whether Arc verifies passkey signatures natively.
- **Relay transport:** what carries traffic to home nodes behind routers?
- **On-ramp partner and regions** for card funding, and whether the in-protocol conversion needs a licence in Singapore.
- **Default caps:** for new agent keys, and the approval timeout.
- **Signed-in routes on very personal sites** (banking, health): publish by default with parameters, or ask first?
- **Duplicates:** how close must a near-copy be to count as one, given that only exact normalised matches are deduplicated?
- **Desktop platforms for M1:** macOS and Linux first? (The founder's own node runs on a Steam Deck.)

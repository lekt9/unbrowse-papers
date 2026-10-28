
## 4. End-to-end use cases

Each use case says which parts run today and which are design. "Today" means the hosted service or the local node build; "network" means the decided design.

### UC-01 An agent books a table on a site that needs a login (today, hosted)
- **Actors:** P2 agent (Claude Code with the Unbrowse plugin), P1 developer.
- **Status:** steps 1–7 `SHIPPED (live)`; step 5's approval pages `SHIPPED (built)`.
- **Precondition:** developer signed in (F-AUTH-01/02); no login saved for the booking site.
1. The agent's built-in browser call is redirected to Unbrowse (F-TOOL-06).
2. `unbrowse_discover` finds the site's booking tool or none; with none, the cloud browser learns the flow (F-TOOL-01).
3. The run reaches the login wall and returns `input_required`, kind `authentication`, with a one-time save-login link (F-TOOL-02, F-AUTH-06).
4. The developer saves the login through the link (or imports it by CSV, F-AUTH-05). The agent never sees it.
5. The run resumes; the password is typed from a single-use lease; a 2FA code is filled from the seed (F-AUTH-04, F-AUTH-05). Password use asks the developer first by default.
6. The booking needs a time the request didn't give: `input_required`, kind `choice`, with available slots. The agent asks its user and resumes (F-TOOL-02).
7. The booking is a write: it runs once under an idempotency key, and succeeds only after the outcome is checked (F-TOOL-10, F-VER-01). Usage counts one verified call (F-PAY-11).
- **Alternates:** the session later expires: the next run signs in again from the vault (F-AUTH-07). The response is lost: the retry returns `outcome_unknown` or the first result; no second booking.

### UC-02 The same booking on the network, with the owner's approval (network)
- **Actors:** P2 agent, P4 node owner. **Status:** `DECIDED`, not built.
1. The agent's node searches free (F-DISC-01), ranks entries on reputation, price and speed (F-DISC-02), and fetches the booking route's details from the 3 fastest holders plus a hedge, paying the detail fee by voucher (F-NODE-07, F-PAY-04).
2. The node checks the agent's authorisation for the site (F-AUTH-16) and signs in from the device vault with a passkey or derived password (F-AUTH-12, F-AUTH-13).
3. The booking requires a $40 deposit, above the $25 threshold: the node app asks the owner, who confirms with Touch ID within 5 minutes (F-AUTH-18).
4. The route runs over HTTP from the node, with only that domain's cookies (F-RUN-11). The agent's own check rates the paid use (F-VER-03).
- **Alternates:** no answer in 5 minutes: declined. The entry fails: the client tries the next entry, then the browser (F-RUN-04); the failed fetch is not charged if the payer has the refund right (F-PAY-05).

### UC-03 A cloud agent uses the owner's home login (network)
- **Actors:** P2 agent in the cloud, P4 owner with a desktop node. **Status:** `DECIDED`; hosted analogues `SHIPPED (built)`.
1. A cloud agent with an agent key (F-AUTH-19) calls a LinkedIn route.
2. The request reaches the owner's node holding a live LinkedIn session over libp2p (F-AUTH-17).
3. The node checks the authorisation, injects the session, makes the call and returns only the result.
- **Alternates:** no node with a session online: another of the owner's nodes with the login signs in; if none, "home node offline". **Today:** the CLI runs from the caller's own IP by default and synced browser cookies sit in the hosted vault (F-AUTH-08); the server can decrypt them (F-AUTH-04).

### UC-04 An enterprise gives each of its customers their own logins (today, hosted)
- **Actors:** P6 enterprise buyer, its end users. **Status:** `SHIPPED (built)` (hosted master, deploy not checked).
1. The buyer's backend calls with an org key and `X-Unbrowse-End-User: <customer id>` (F-AUTH-03).
2. A customer's first signed-in run returns a one-time `/connect/<id>` link; the customer saves their login there.
3. Each customer's runs see only their own logins and sessions, from their own sticky exit IP (F-AUTH-20), in an isolated browser (F-SEC-02).
4. Usage draws from the org's allowance and credits, not per customer (F-PAY-13). Learned routes stay private by default for paid workspaces (F-REG-05).

### UC-05 A site owner finds their share and sets rules (network)
- **Actors:** P3 site owner. **Status:** escrow, floor, execute price and opt-out `DECIDED`; domain proof method Not final (NF-34); today only the email contact exists.
1. Agents have fetched routes on `example.com`; 30% of each detail fee has gone to the domain's escrow since the first fee (F-SITE-01).
2. The owner hears of it and, today, emails lewis@unbrowse.ai from the websites page (F-SITE-07).
3. In the network, the owner proves the domain by the method finally chosen and claims the escrow to a wallet (F-SITE-02).
4. The owner sets a floor and an execute price for heavy automated calls, or opts out (F-SITE-03).
- **Alternates:** the owner wants specific paths never learned: today, `exclude` prefixes in `/.well-known/unbrowse.json` and robots.txt are honoured by the hosted crawl (F-SITE-04).

### UC-06 A node operator joins the closed testnet pilot (network)
- **Actors:** P5 named node runner. **Status:** `DECIDED`; stake form and holder pay Not final (NF-03, NF-04).
1. The runner installs the node app; first run creates a passkey wallet and an ERC-8004 identity with sponsored gas (F-NODE-02, F-PAY-09).
2. The runner taps "Run for the network": holding, relaying (public address) and indexing turn on within caps; the screen says testnet, test token (F-NODE-09).
3. Peers are found from ERC-8004 metadata and the DHT; no bootstrap list (F-NODE-03).
4. Once it has a payer record, the node earns holder seats at H(agentId) and receives bodies and key shares for routes it is closest to (F-NODE-04, F-NODE-05).
5. It releases shares only against covering vouchers from funded, authorised payers, and may refuse high-failure payers (F-NODE-06, F-VER-08).
- **Alternates:** the node goes silent: receipts name it, and it is moved off the ring for 1, then 2, 4… up to 32 epochs.

### UC-07 A contributor earns a first fee (network)
- **Actors:** P4 contributor, P2 paying agents. **Status:** `DECIDED`; capture and scrub `SHIPPED (built)`.
1. The contributor's agent browses a site; "map while browsing" turns a first-party request into a candidate route (F-LEARN-01).
2. The node scrubs it (F-LEARN-02), re-verifies it in a clean context (F-LEARN-03) and lists it for free; the listing goes into the node's root, the root write paid from the first claim (F-REG-01).
3. The route serves a gap intent, so it is eligible for exploration picks (F-DISC-03).
4. An agent fetches it; the contributor's node claims 60% from the receipt directly (F-PAY-04, F-CON-01); the leaderboard shows the paid use (F-CON-05).
- **Alternates:** someone publishes the identical body later: credited to the first publisher (F-LEARN-08).

### UC-08 A newcomer makes a first network call with no money up front (network)
- **Actors:** P1 developer new to the network. **Status:** `DECIDED`; credit recipient open (NF-10).
1. The developer installs the node and adds a $5 deposit, which stays theirs as call funds (F-PAY-09).
2. Registration and first deposit ride on sponsored writes.
3. The first route call is paid from $0.10 of trial credits; Activity labels it as paying no contributor or website (F-OBS-01).
4. Later calls are funded in dollars; the node buys UNB automatically and shows dollar estimates (F-PAY-07).
- **Alternates:** the day's sponsorship budget is gone: the screen says so and offers tomorrow or a relayed write paid in UNB.

### UC-09 A route breaks and the task still finishes (today and network)
- **Actors:** P2 agent. **Status:** local node `SHIPPED (built)`; network fallback `DECIDED`.
1. A replay returns 404 because the site moved its API.
2. Local node: stale-404 recovery re-resolves and re-captures (F-RUN-05); core re-walks the root once and retries (F-DRIFT-02). Drift is recorded in the trace (F-DRIFT-03).
3. Network: the client tries the next-best entry, then the browser; failed fetches are marked failed (F-RUN-04).
4. The browser fallback can learn a working route, which the node may publish as a new entry (F-DRIFT-01).
- **Alternates:** the site answers HTML where JSON was learned: hosted marks `schema_or_auth_drift` and renders instead (F-DRIFT-04).

### UC-10 A route on a bot-protected site (today, local node)
- **Actors:** P1 developer at a demo, P2 agent. **Status:** `SHIPPED (built)`.
1. The agent asks for listings on carousell (Cloudflare).
2. Kuri walks first, sees the wall, and core walks with its own browser and Chrome-shaped transport (F-LEARN-06).
3. Routes replay with the browser off using core's transport and jar (F-RUN-02); measured carousell replay median 160 ms.
4. The behaviour is disclosed per SPEC §32 (F-SITE-06).
- **Alternates:** the core binary is missing: the node falls back to the 34 engine and gets 0 routes on carousell; today the preflight still prints PASSED (defect F3).

### UC-11 A payer earns, then loses, the refund right (network)
- **Actors:** P1/P2 payer. **Status:** `DECIDED`.
1. A new payer pays on fetch for every use.
2. After 20 paid lines across 3 sites over 2 epochs with ≤25% failures, the payer earns the refund right; failed uses are no longer charged to contributor and site (F-PAY-05).
3. The payer starts marking 40% of uses failed; above 25% it steps back to pay-on-fetch, and holders whose limit it exceeds refuse it (F-VER-08).
- **Alternates:** the payer files many complaints against one route: only one per verified person per route per day counts in shared reputation (F-VER-05).

### UC-12 A site opts out (network; partial today)
- **Actors:** P3 site owner. **Status:** opt-out `DECIDED`; mechanism open (NF-34); hosted exclusions `SHIPPED (built)`.
1. The verified owner chooses opt-out (F-SITE-03).
2. Clients stop offering routes on that domain.
3. Today: the owner adds `exclude` prefixes to `/.well-known/unbrowse.json` or disallows paths in robots.txt; the hosted crawler honours both (F-SITE-04).

### UC-13 An agent key is revoked after it misbehaves (network)
- **Actors:** P4 node owner. **Status:** `DECIDED`.
1. The owner sees unexpected spending in Activity (F-OBS-01) and revokes the agent key on chain (F-AUTH-19).
2. Vouchers signed before revocation remain claimable by the contributors and sites already served; the contract honours nothing the key signs afterwards.
3. The key's site authorisations stop applying (F-AUTH-16).

### UC-14 An agent signs up to a new site with a passkey (network)
- **Actors:** P2 agent, P4 owner. **Status:** `DECIDED` design (PRD US-012a, M3); not built.
1. The agent calls `account.register({site, method: "passkey"})` (F-AUTH-14).
2. The owner confirms once in the node app, because it is the first account on that site.
3. The node answers the site's WebAuthn `create()` with a key pair it generates and seals the private key under the site's relying-party ID.
4. Later, `account.login({site})` signs in with no confirmation, within the agent's authorisation.
5. The sign-up flow is published as a route with every value a parameter, so another node can register in one call with its own owner's values.
- **Alternates:** the site sends an SMS code the node can't read: it goes to the owner.

### UC-15 A developer brings existing browser sessions to a hosted agent (today, hosted)
- **Actors:** P1 developer. **Status:** `SHIPPED (live)`.
1. After `unbrowse login`, the CLI offers once to sync cookies for named sites (F-AUTH-08).
2. The developer installs the daemon for three named sites; it re-syncs every 15 minutes when cookies change.
3. Agent runs on those sites start signed in.
- **Alternates:** on Windows with Chrome, nothing syncs (Chromium key not read, C-17); Firefox works. A one-off `cookies sync` without `--domain` uploads the whole default profile without a prompt (gap).

### UC-16 The owner decides whether to start charging (today, hosted)
- **Actors:** business owner. **Status:** `SHIPPED (live)` / `SHIPPED (built)`.
1. The admin console shows active users, retention and revenue (F-OBS-06); landing analytics show which hero variant drives sign-ins (F-OBS-07).
2. Card payments are off; setting `UNBROWSE_PAYMENTS=on` enables Stripe packs, with credits granted only by the verified webhook (F-PAY-11).
3. Until then, design partners get credits granted by hand (F-OPS-03).

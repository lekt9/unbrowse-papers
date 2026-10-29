
### 3.10 Site owner controls

#### F-SITE-01 Every site's 30% held in escrow from the first fee — `DECIDED`
Source: SPEC §27.1 step 5 (20 Oct), SPEC-PR2 §33.1 #1 (24 Oct): both keep 30% to the website's escrow; landing `Earn.tsx` copy ("set aside for you… from the first one, whether or not you've heard of Unbrowse") is labelled "Coming with the Unbrowse network".

- **S-SITE-1.** As a site owner who has never heard of Unbrowse, I want my share kept for me, so that I can collect it later.
  - Given agents fetched route details for my domain before I knew, when I later prove the domain, then every 30% share since the first fee is claimable.

#### F-SITE-02 Claim the escrow by proving domain control — `DECIDED` that a domain proof unlocks the escrow; method Not final
Source: SPEC §27.1 step 5 ("claimed by domain proof"). DNSSEC on chain and `setSitePolicy` are proposed only (SPEC §27.8; NF-34); domains without DNSSEC are open (Annex A.3). Landing copy offers "one DNS record… No wallet? Sign in with email", labelled design; no code verifies a domain in any repo read (`unbrowse-claim` is a token-airdrop draft, not a site claim). An older draft (pre-June `docs/CLAIM_YOUR_DOMAIN.md`: TXT `_unbrowse-claim.<apex>`) has no backend in any tree. The web4 library in U6 has DNS TXT / `.well-known` claim code, not wired (`web4/meter.ts`, `56c4a52`).

- **S-SITE-2.** As a site owner, I want to prove my domain once, so that I can collect and control my share.
  - Given a valid domain proof by the method the owner finally picks, when submitted, then the escrow for that domain is released to the wallet named.
  - Given no valid proof, when anyone tries to claim, then the escrow stays held.

#### F-SITE-03 Floor price, opt-in execute price, opt-out — `DECIDED`
Source: execute price opt-in SPEC §5 (16 Oct) and §27.6 ("opt-in execute prices and the receipt rule"); floor PRD US-008 AC and FR-12 (fees below a verified site owner's floor are rejected); opt-out listed with floor and execute price as the agreed site controls, anything beyond is open (D51 Annex D; NF-33). Mechanism for setting them is open with the domain proof (NF-34).

- **S-SITE-3.** As a verified site owner, I want to set a minimum detail fee for routes on my domain, so that my API isn't sold for nothing.
  - Given my floor of X, when a contributor prices below X, then the client rejects the price and names the floor.
- **S-SITE-4.** As a verified site owner, I want to charge per call, so that heavy automated use pays me.
  - Given my execute price, when an agent runs a route on my domain, then an execute line at my price is added and 90% of it is mine.
- **S-SITE-5.** As a verified site owner, I want to be left out, so that agents stop using my site through the network.
  - Given I opt out, when clients search, then routes on my domain are not offered.

#### F-SITE-04 Today's controls in the hosted service: robots.txt, owner manifest, exclusions — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `registry/robots.ts` (crawl honours `robots_disallowed`); `/.well-known/unbrowse.json` manifest with OpenAPI / MCP / GraphQL / sitemap hints and `exclude` path prefixes (`registry/native.ts`, `bf08ba6`); `GET /api/v1/sites/<host>/readiness` score; content-policy blocklist (G117). Domain-vetting opt-out checks exist but are off (`DOMAIN_VETTING=1`, `index-queue/vet.ts`).

- **S-SITE-6.** As a site owner, I want to keep the crawler out of parts of my site, so that sensitive paths are never learned.
  - Given `exclude: ["/account"]` in `/.well-known/unbrowse.json`, when the registry indexes my site, then no tool under `/account` is created.
  - Given a robots.txt disallow, when the crawler reaches that path, then it records `robots_disallowed` and stops.
- **S-SITE-7.** As a site owner, I want to see how ready my site is for agents, so that I know what to publish.
  - Given my host, when I GET `/api/v1/sites/<host>/readiness`, then I see a score and the sources found.

#### F-SITE-05 Signed agent requests (Web Bot Auth) — `SHIPPED (built)`, off unless keyed
Source: `U6` `webbotauth.ts` (`bc06ff7`): RFC 9421 signed requests and a key directory at `/.well-known/http-message-signatures-directory`; active only with `WEB_BOT_AUTH_PRIVATE_KEY`; the cloud browser is not signed. Whether to use it against paying sites is open (Annex A.3).

- **S-SITE-8.** As a site owner, I want to verify that traffic claiming to be Unbrowse is, so that I can allow or block it.
  - Given signing on, when Unbrowse fetches my page over HTTP, then the request carries an RFC 9421 signature verifiable against the published key directory.

#### F-SITE-06 Plain disclosure of bot-challenge handling — `DECIDED`
Source: SPEC §32 (24 Oct); see F-LEARN-06.

#### F-SITE-07 Contact path for site owners today — `SHIPPED (live)` (landing copy)
Source: landing `Earn.tsx` / `painted` `Websites.tsx`: "Talk to us about your site" / "Email us" → `mailto:lewis@unbrowse.ai`; `painted` tracks `site_claim_interest`.

- **S-SITE-9.** As a site owner, I want a human to talk to now, so that I can raise a concern before the claim flow exists.
  - Given the websites page, when I click "Email us", then a mail to lewis@unbrowse.ai opens with the subject "About my site".

### 3.11 Node capabilities

Everything in this section is `DECIDED` design unless tagged otherwise. No node network is live.

#### F-NODE-01 The node is what the agent runs; light mode stores nothing — `DECIDED`
Source: SPEC §8.3 (17 Oct), §8.2 (one earning party: nodes); PRD §1; SPEC §24.2 and SPEC-PR2 §34.1 #7 (call-only nodes stake nothing).
A node can learn, pay, call, earn and, if its owner turns it on, hold routes, relay and index. In light mode it searches, pays and learns but stores and serves nothing. One wallet can run many nodes (PRD US-015: "the owner's nodes").

- **S-NODE-1.** As an agent developer, I want to run a node that only calls routes, so that I need no stake and no server.
  - Given light mode, when the node runs, then it holds no bodies or shares, relays nothing and locks no stake.

#### F-NODE-02 Identity: passkey root key, wallet on Arc, one ERC-8004 identity per wallet — `DECIDED`; key storage `SHIPPED (built)`
Source: PRD US-001, US-002, FR-48; SPEC §25.4 (19 Oct). Code: CORE `crates/core` `identity.rs`, `keystore.rs` (secp256k1, Keccak-256 address, OS keychain; `4384086`); the Tauri window receives only the public address (`app/src/main.rs`).
First run creates a passkey-signed Circle Modular Wallet on Arc (gas sponsored) and registers one ERC-8004 identity. Agents are not registered; agent keys are authorised by the wallet. Payouts go to `getAgentWallet(agentId)`.

- **S-NODE-2.** As a new node owner, I want an identity created with my device passkey, so that I don't manage a seed phrase.
  - Given first run, when I confirm with my passkey, then a wallet and an ERC-8004 identity exist and I paid no gas.
  - Given a second device, when I unlock with the same passkey, then it reaches the same identity.

#### F-NODE-03 Find peers from the chain; no bootstrap list — `DECIDED`
Source: SPEC §25.4 (`unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version` metadata), PRD US-022, FR-13a; Unbrowse bootstrap list removed (SPEC §8.1, 16 Oct).

- **S-NODE-3.** As a node operator, I want my node to find peers without any Unbrowse server, so that the network runs if Unbrowse disappears.
  - Given a fresh node, when it starts, then it reads peer IDs and addresses from ERC-8004 metadata and the libp2p DHT and connects without a configured bootstrap list.

#### F-NODE-04 Hold route bodies and key shares; 3-of-5 by closeness — `DECIDED` (threshold value labelled proposed in Draft 51, NF-12)
Source: SPEC §27.2 (20 Oct), §25.5; PRD US-018, FR-13.
A route version's key is split among the five seated holders closest to H(route id ∥ version); any three unlock it. The five also store the encrypted body, so a client computes whom to ask from chain data alone and never queries the DHT for that route. When a holder leaves, the next-closest seated node takes its place and the key is re-dealt only when the set changes. One share cannot decrypt the body. Holding is opt-in, route by route, within storage and bandwidth caps; turning a toggle off stops the service within one minute.

- **S-NODE-4.** As a node operator, I want to choose which routes I hold within my storage cap, so that holding doesn't swamp my machine.
  - Given "Hold routes" on with a 2 GB cap, when the node is one of a route's five, then it stores the body and its share, and stops taking new routes at the cap.
  - Given I turn holding off, when one minute has passed, then the node serves no more shares.
- **S-NODE-5.** As an agent, I want to find a route's holders without asking anyone, so that my interest in the route stays private.
  - Given a route id and version, when my node looks up holders, then it computes the five from chain data without a DHT query.

#### F-NODE-05 Holder seats are earned, not bought — `DECIDED`
Source: Draft 51 fix 2 (Lewis 26 Oct, MEM 9d959a623f0c).
A key-share seat needs a payer record, not cash. A node's ring position is H(agentId), fixed at registration. Receipts name holders that stayed silent; a withholder is moved off the ring for 1, 2, 4 and up to 32 epochs. Secrecy is stated as raising the cost of copying, not as a promise.

- **S-NODE-6.** As a node operator, I want seats to go to nodes with a real record, so that 1,000 fresh identities can't take the holder sets.
  - Given a newly registered identity with no payer record, when holder sets are computed, then it holds no seat.
  - Given a holder named as silent on receipts, when it withholds again, then it is off the ring for twice as many epochs as last time, up to 32.

#### F-NODE-06 Release shares only to funded, authorised payers — `DECIDED`
Source: PRD US-018 AC, FR-13; SPEC §27.3.

- **S-NODE-7.** As a holder, I want to release a share only when the fee is covered, so that I'm never giving details away.
  - Given a voucher covering the detail fee and an on-chain check showing a funded deposit and an authorised key, when requested, then my node releases its share.
  - Given either check fails, when requested, then it refuses.

#### F-NODE-07 Fetch from the fastest three plus one hedge — `DECIDED`
Source: SPEC §26.3, §27.2.

- **S-NODE-8.** As an agent, I want details fetched fast even if a holder is slow, so that my call isn't held up.
  - Given five holders, when my node fetches, then it asks the 3 lowest-latency in parallel and sends a hedged request to a fourth if one is slow.
  - Given fewer than 3 answer, when the fetch fails, then the agent uses the browser and relearns the route.

#### F-NODE-08 Relays and optional indexing — `DECIDED` (payment for relays and index nodes open, Annex A.3)
Source: PRD US-018, US-022; SPEC §27.8 ("any client can build its own index"); F-DISC-04.

- **S-NODE-9.** As a node operator with a public address, I want to relay for nodes behind home routers, so that home nodes are reachable.
  - Given "Relay for others" on, when a home node needs a relay, then my node carries its traffic within my bandwidth cap and shows the traffic relayed.

#### F-NODE-09 Join as an operator in one step; concentration published — `DECIDED`
Source: PRD US-022 (closed testnet pilot or after launch); SPEC §23 (no minimum or maximum in the contracts); D51 fix 4 (named node runners in the pilot).

- **S-NODE-10.** As a pilot node runner, I want one step to turn on every network service, so that I'm doing useful work from the first epoch.
  - Given I tap "Run for the network", when done, then holding, relaying (if I have a public address) and indexing are on within my caps, and the screen says the node is on testnet with a test token.
  - Given the network screen, when opened, then it shows the number of distinct operators and the largest operator's share of listed and held routes.

#### F-NODE-10 Stake and pay for nodes that list or hold — Not final
Whether a node posts an entry bond or starts at zero and fills a pledge from claims (NF-04), and whether holders are paid a share of fees (NF-01, NF-03), are open. What is decided: stake never ranks or picks (F-DISC-02), never confiscates earned fees (F-CON-03), call-only nodes stake nothing (F-NODE-01), and only provable fraud forfeits stake, burned (F-SEC-06).

#### F-NODE-11 Desktop app shell and local-only default — `SHIPPED (built)` (partial)
Source: CORE Tauri app (Overview and Wallet only; F-TOOL-09). U34 local node makes zero calls to Unbrowse servers by default (`src/client/index.ts:9-13`; verified in demo and MCP node logs) and honours `UNBROWSE_CONFIG_DIR` for full isolation.

- **S-NODE-11.** As a node owner, I want the node to work with no Unbrowse server, so that it keeps working if the company is down.
  - Given no backend URL, when the node learns and replays a site, then its logs show no request to any Unbrowse host.

### 3.12 Drift, maintenance and relearning

#### F-DRIFT-01 Natural selection, no repair role — `DECIDED`
Source: SPEC §1 (16 Oct): repair as a role, paid indexing jobs, grace periods and clawback removed. A broken entry loses picks to working ones; the agent falls back (F-RUN-04) and its browser fallback can publish a new entry (F-LEARN-01).

- **S-DRIFT-1.** As an agent, I want a broken route replaced by whoever relearns it first, so that nobody has to be paid to fix it.
  - Given entry A broke, when my agent falls back to the browser and learns a working route, then my node can publish it as a new entry that ranks above A.

#### F-DRIFT-02 Self-heal once, then fall through — `DECIDED`; `SHIPPED (built)`
Source: F-RUN-05; CORE `client.rs` `with_root()` (`b7c0834`, `be8cd1c`): measured on Carousell's server-render move, cold heal 67 s once, then 2.4 s; healed graph persisted as `{host}.graph.json`.

#### F-DRIFT-03 Schema drift detection on every re-run — `SHIPPED (built)`
Source: U34 `src/transform/drift.ts`, `execution/index.ts:2045-2049` (`15cb8a3`): added or removed fields and type changes attached as `trace.drift`; critical drift (removed fields or type changes) puts verification to `pending`; recovered disabled endpoints reset to 0.5.

- **S-DRIFT-2.** As an agent developer, I want to know when a site changed its response, so that my parser doesn't silently break.
  - Given a replay whose response lost a field, when it runs, then the trace carries `drift` naming the field and the route's verification becomes `pending`.

#### F-DRIFT-04 Hosted compatibility ledger and session health — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `learn/compat.ts` (`34810e0`): failures recorded per build digest and scope (`session_expired`, `rate_limited`, `binding_mismatch`, `runtime_regression`, `challenge`…); a broken step excludes its downstream paths until revalidated; HTML where JSON was learned fails as `schema_or_auth_drift` and triggers the render fallback (`learn/replay.ts`, `9e194da`); dead sessions retired by a weighted refusal score (`session-health.ts`).

- **S-DRIFT-3.** As an agent, I want a step that broke after a site update skipped until it's revalidated, so that I'm not sent down a dead path.
  - Given step S failed with `runtime_regression` on build digest D, when another run plans through S on D, then that path is excluded until revalidation passes.

#### F-DRIFT-05 Computed-value change marks the route stale within one call — `DECIDED`
Source: PRD US-020 AC, F-LEARN-05.

#### F-DRIFT-06 Failures reported to engineers, never auto-patched — `SHIPPED (live)`
Source: `U6` `deploy/ops/README.md`, `scripts/ops/run-failures.mjs`: CI failures and failed customer runs open GitHub issues for agent sessions to repair; CI never writes patches; the older hourly auto-fix timer is retired.

- **S-DRIFT-4.** As the operator of the hosted service, I want every failed customer run filed, so that nothing breaks unseen.
  - Given a customer run fails, when the reporter runs, then a GitHub issue exists with the run id and failure class.

### 3.13 Privacy, security and compliance

#### F-SEC-01 Refuse private and loopback destinations — `SHIPPED (live)`
Source: `U6` G20 (`UNBROWSE_ALLOW_PRIVATE_BROWSE` off by default); README §7 for node re-verification (F-LEARN-03).

- **S-SEC-1.** As the operator, I want agents unable to reach internal addresses through Unbrowse, so that it can't be used to probe private networks.
  - Given a run targeting `http://169.254.169.254/` or `127.0.0.1`, when started, then it is refused.

#### F-SEC-02 Identity only from the edge; per-user storage and runner isolation — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` HMAC-signed `x-unbrowse-user` (the container trusts no cookie or token); `store-partition.ts` (per-user Durable Objects); `deploy/runner/isolation.mjs` (each workspace's Chromium under its own uid, `c52daf0`).

- **S-SEC-2.** As an enterprise buyer, I want each workspace's browser isolated, so that one tenant can't read another's cookies.
  - Given two workspaces running at once, when both browse, then each Chromium runs under its own uid and storage partition.

#### F-SEC-03 Client safety rules for routes — `DECIDED`
Source: F-RUN-11.

#### F-SEC-04 Session recordings and analytics respect privacy signals — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` G89 (inputs masked, typed values stored as lengths only, vault and admin pages blocked, GPC honoured); edge analytics opt-out `ub_replay=0`, `ub_ads=0` or GPC (`tracking.js`, `d852a7b`).

- **S-SEC-3.** As a visitor with Global Privacy Control on, I want no session recording, so that my visit isn't replayed.
  - Given GPC set, when I visit unbrowse.ai, then no rrweb recording is made.

#### F-SEC-05 Telemetry: none from the client; opt-in on the node — `DECIDED` (node); `SHIPPED (live)` (CLI sends none)
Source: PRD §8 ("Telemetry: opt-in. It never includes request or response content, site credentials, or which person stands behind an agent key"); CLI `docs/open-source.md` (`e21b6006`); U34 sets `KURI_NO_TELEMETRY=1`.

- **S-SEC-4.** As a node owner, I want telemetry off unless I turn it on, so that nothing about my use leaves the device by default.
  - Given a fresh node, when it runs, then it sends no telemetry until I opt in, and opted-in telemetry never contains request or response bodies, credentials or who owns an agent key.

#### F-SEC-06 Only provable fraud forfeits stake; forfeits are burned — `DECIDED`
Source: SPEC §27.1 step 6 (20 Oct): two conflicting statements signed by the same key, or a published body that contains a credential; SPEC-PR2 §33.2 (24 Oct, same definition; accidental credential leak counts). How the contract decides "a credential in a body" mechanically is open (Annex A.3).

- **S-SEC-5.** As a contributor, I want breakage never treated as fraud, so that a site change can't cost me my stake.
  - Given my entry broke after a site change, when anyone reports it, then no stake is forfeited; it only loses picks.
  - Given two conflicting statements signed by one key, when submitted as proof, then the stake is forfeited and burned.

#### F-SEC-07 Contracts immutable, no admin keys, active from deployment — `DECIDED`
Source: SPEC §6.1 (no Unbrowse-only functions, no poster allow-list, no council, no admin keys; a new version is a new deployment users choose); README §3 table (Settlement contract: "Immutable, no admin keys"), README §17 ("immutable, with no admin keys and no council"); D51 §7 and Annex C (one-page constitution: permanent list and redeploy-only parameters). The built contract does not meet this yet (C-22).

- **S-SEC-6.** As a pilot node runner, I want no one able to change the rules after I join, so that my earnings can't be redirected.
  - Given the deployed Settlement contract, when inspected, then it has no owner, admin, council or upgrade function.

#### F-SEC-08 Bot-challenge passing disclosed; legal scope with counsel — `DECIDED` (disclosure); legal opinion open
Source: SPEC §32; F-LEARN-06; Annex A.3 legal scope. Known inconsistency: the hosted skill text says "Do not bypass CAPTCHA, MFA or human verification" while `browse/captcha.ts` solves CAPTCHAs with 2Captcha when a key is set (C-24).

#### F-SEC-09 Security contact and release controls — `SHIPPED (live)`
Source: `U6` `/security` (security@unbrowse.ai); CLI `SECURITY.md`; `U6` `AGENTS.project.md`: no production deploys from a laptop, `deploy.yml` then a separate `promote.yml`, explicit request needed (C-25 notes the AGENTS.md conflict).

- **S-SEC-7.** As a security researcher, I want a published contact, so that I can report a flaw.
  - Given the security page, when read, then it names security@unbrowse.ai.

#### F-SEC-10 Local node hardening — `SHIPPED (built)`; one open risk
Source: U34 `src/server.ts` (localhost bind), `src/ratelimit/index.ts` (100/min global, resolve 20/min, execute 30/min, login 3 per 5 min); orphan Chrome kill only on opt-in. Open risk: `/v1/auth/steal` (browser-cookie import) has no scope guard (U34 `SECURITY_REPORT.md` HIGH-2); it is off in the node by default.

- **S-SEC-8.** As a node owner, I want the node's API reachable only from my machine, so that another device on my Wi-Fi can't use it.
  - Given the node running, when a LAN device connects to port 6969, then the connection is refused.

### 3.14 Observability

#### F-OBS-01 Node Activity log of every fetch, skill call, execute, purchase and write — `DECIDED`
Source: PRD US-017, FR-43.
Each row: time, agent, site, action, kind, amount in UNB with a labelled dollar estimate, and passed or failed; failed calls show "not charged" when the refund right applies; fallbacks show each failed attempt and what finally served; rows link to voucher, receipt and claim; CSV export.

- **S-OBS-1.** As a node owner, I want to audit every cent my agents spent, so that I trust giving them money.
  - Given a day of agent work, when I export Activity as CSV, then every detail fetch, skill call, execute, UNB purchase and on-chain write appears as its own row.

#### F-OBS-02 Hosted usage and credits — `SHIPPED (live)`
Source: CLI `unbrowse usage`, MCP `unbrowse_usage`, `unbrowse_credits`; `GET /api/v1/usage`.

- **S-OBS-2.** As a developer, I want my month's usage from the CLI, so that I know when I'll hit the free limit.
  - Given 320 verified calls this month, when I run `unbrowse usage`, then it shows 320 of 500.

#### F-OBS-03 Run events, per-call trace ids and session replays — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `/runs/{id}/events`; `trace-context.ts` (`49fc560`, one trace id per call with per-hop timing); session replay (`replay/service.ts`, `unbrowse_replay_list/search/get/timeline/ask`, `e58758c`).

- **S-OBS-3.** As an agent developer, I want to replay what the agent's browser did, so that I can see why a run failed.
  - Given a failed run, when I call `unbrowse_replay_timeline` with its id, then I see each step with timing and the masked page states.

#### F-OBS-04 Discovery hints: health, latency, success rate — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `learn/hints.ts` (`0fec72b`): per hit `health`, `state` (warm / rendered / cold), p50 / p95, `successRate`, `next`.

- **S-OBS-4.** As an AI agent, I want to see whether a tool is warm and how fast it is, so that I can pick the quick one.
  - Given two candidate tools, when discovered, then each shows its state, p50 and success rate.

#### F-OBS-05 Local node logs, traces and health — `SHIPPED (built)`
Source: U34 `src/logger.ts`, `session-logs.ts`, `version.ts`: `~/.unbrowse/logs/unbrowse-YYYY-MM-DD.log`, per-trace JSON in `traces/`, `/v1/sessions/:domain`, `/health` with `TRACE_VERSION`, `CODE_HASH`, `GIT_SHA`. Known: tests write to the real log directory (F9); the demo leaks about 180 MB of temp files per preflight (F6).

- **S-OBS-5.** As a node owner, I want `/health` to name the exact build, so that a bug report pins the version.
  - Given the node running, when I GET `/health`, then it returns the git sha and code hash.

#### F-OBS-06 Hosted admin console — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `/app/admin` (`d852a7b`) for `@unbrowse.ai` sign-ins or the operator token: DAU / WAU / MAU, retention, speed, tokens saved, revenue, runs, chat, funnel, users, registry, errors, system, costs, growth, CI/CD with rollback; `/api/v1/admin/overview|journey|funnel|infra|costs|tool-calls|memory|registry`. Telemetry keeps counters 60 days and events 90 days, as counts, masked ids and truncated text (`telemetry.ts`, `a088588`).

- **S-OBS-6.** As the business owner, I want one screen with active users, retention and revenue, so that I know whether anyone is converting.
  - Given an `@unbrowse.ai` sign-in, when I open `/app/admin`, then the Investors tab shows DAU, WAU, MAU, retention and revenue.

#### F-OBS-07 Landing analytics without cookies — `SHIPPED (built)` (landing branch `painted`, `c781960`)
Source: LAND `painted` `worker/index.js` (route `/e`; no cookies, IP or user agent); events `page_view`, `door_open`, `install_copied`, `site_lookup`, `login_started`, `paper_open`, `site_claim_interest`, `scene_play`; A/B hero test (`src/track.ts`).

- **S-OBS-7.** As the business owner, I want to know which landing variant drives sign-ins, so that I keep the one that converts.
  - Given variants a and b, when visitors click "Start free", then `login_started` events are counted per variant.

### 3.15 Admin and operations

#### F-OPS-01 Rate limits and capacity caps (hosted) — `SHIPPED (live)` / `SHIPPED (built)` per item
Source: `U6`: sign-in link 5 per email and 20 per IP per 15 min (`auth.js`, live); replay pacing per origin, AIMD, honours `Retry-After`, a 429 stops the run as `rate_limited` with `retryAt` (`learn/ratelimit.ts`, `30f9ae3`); run deadline default 60 s, 5–300 s by header (`run-deadline.ts`); free index jobs 5 a day; landing chat 3 site-learns a day per visitor; cloud browser cap `UNBROWSE_MAX_BROWSERS` (a full box queues 30 s, then 503 `browser_capacity`); monthly quota 402. No general per-key API rate limit was found.

- **S-OPS-1.** As an agent, I want a busy site to stop me with a retry time, so that I come back when it's allowed.
  - Given a site answers 429 with `Retry-After: 30`, when my run hits it, then the run stops as `rate_limited` with `retryAt` 30 s later.
- **S-OPS-2.** As the operator, I want a full browser box to queue then refuse cleanly, so that overload doesn't crash it.
  - Given all browsers busy, when a new run needs one, then it waits up to 30 s, then returns 503 `browser_capacity`.

#### F-OPS-02 Serving slots with a warm spare and a watchdog — `SHIPPED (live)`
Source: `U6` `deploy/cloudflare/serving.js` (`ffa9a18`, live plus warm spare); `watchdog.ts` (`5d76c13`, kills a wedged slot after 45 s); incident `docs/incidents/2026-09-27-both-slots-down.md`.

- **S-OPS-3.** As a customer, I want a hung server replaced without me noticing, so that my agent keeps working.
  - Given the live slot's event loop is blocked for 45 s, when the watchdog fires, then the slot is killed and the warm spare serves.

#### F-OPS-03 Admin credit grants and cost views — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `POST /api/v1/admin/credits`, `/admin/costs`.

- **S-OPS-4.** As the owner, I want to grant credits to a design partner by hand, so that a pilot isn't blocked by card payments being off.
  - Given a partner's workspace, when I post a grant, then their credit balance rises and the grant is logged.

#### F-OPS-04 Nested start: hosted browser in dollars outside, closed testnet pilot inside — `DECIDED`
Source: Draft 51 fix 4 (Lewis 26 Oct, MEM 9d959a623f0c); D51 §17, §18. Mainnet token only after one calendar month of measured outside payers; the 29 Oct date is therefore Not final (NF-07). Supersedes "no hosted service" for the product layer (C-3).
The hosted browser, sold in US dollars, is the product people buy. The network starts as a closed, unannounced testnet pilot with named node runners and a test token.

- **S-OPS-5.** As an enterprise buyer, I want to buy in dollars without touching a token, so that procurement is simple.
  - Given the hosted service, when I buy, then I pay in dollars and no token is involved.
- **S-OPS-6.** As the owner, I want the token gated on real payers, so that nothing launches on hope.
  - Given the pilot, when fewer than one calendar month of measured outside payers exists, then no mainnet token is launched.

#### F-OPS-05 Epoch is 24 hours and only times things — `DECIDED`
Source: SPEC §26.1 (19 Oct), §27.6.

#### F-OPS-06 Release discipline for the hosted service — `SHIPPED (live)`
Source: `U6` `AGENTS.project.md` (standing approval for automatic releases revoked; `deploy.yml` builds, `promote.yml` promotes; rollback via `rollback.yml`). Production (`63a3290`, 15 Oct) is behind master (`1998771`); merged is not shipped.

- **S-OPS-7.** As the owner, I want production changed only on an explicit promote, so that a bad merge doesn't reach users.
  - Given a merge to master, when CI passes, then nothing reaches production until `promote.yml` runs.

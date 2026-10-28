# Unbrowse SHIPPED-feature inventory

**Scope:** all paths are absolute. Root: `U34=/home/deck/work/contingency/unbrowse34` (`contingency/core-merge` @ `db3ad68`, 2026-10-26). Everything was read-only. Tests were not run; test and preflight results are quoted from the repo's own reports.

## 0. Which tree is which

- **`unbrowse34` is the March-2026 v2.0.2 codebase** (`version.json` and `package.json` say 2.0.2; the last upstream commit is `5ce8bfa` 2026-03-21). On top of it sit 22 local contingency commits from 2026-10-25/26, starting at `e355c5a` (the commit list runs `e355c5a`..`db3ad68`).
- **It has no payments, wallet, x402, USDC, Merkle, signing, claim or opt-out code.** A repo-wide grep of unbrowse34 (excluding `node_modules` and lockfiles) found none. The only hits are header-scrub patterns such as `x-stripe-` and a `walletconnect` skip-host.
- **Areas 6, 8 and 9 are therefore mostly absent from unbrowse34.** Where code or docs exist elsewhere, I cite the sibling tree and mark it as not in 34:
  - `PJ=/home/deck/work/contingency/unbrowse-pre-june`: v8.1.1, last commit `48c6403` 2026-06-13, the public open-core subset.
  - `CORE=/home/deck/work/unbrowse-core`: Rust engine plus Solidity settlement contract.
  - `AF=/home/deck/work/contingency/ergonomics.wt`: branch `contingency/agent-fixes`, 11 commits ahead of core-merge. This is not the checked-out demo branch.
- **Backend:** `U34/backend/` is the full v1 Cloudflare Worker marketplace, but beta-api was shut down on 2026-10-03 (comment in `U34/src/api/routes.ts`). The node ships with no default backend URL (`U34/src/client/index.ts:9-13`).

Tags used below:
- **SHIPPED-34**: in code on `core-merge`.
- **SHIPPED-34 (dead backend)**: code is in the repo but its service is shut down.
- **AF-branch**: only on `contingency/agent-fixes`.
- **NOT-IN-34**: code exists in another tree.
- **DOC-ONLY**: described in docs, no code in the tree I checked.

## 1. Discovery / search

| Feature | Where | Commit | Tag |
|---|---|---|---|
| Local route cache, exact intent+URL match, persisted to disk (`route-cache.json`) | `U34/src/orchestrator/index.ts` (`persistRouteCache`, `buildResolveCacheKey`) | `a6a5eae` 2026-03-13 | SHIPPED-34 |
| Domain-level skill cache, so a different intent on the same domain reuses a skill (`domain-skill-cache.json`) | same file, `persistDomainCache` | `1aa8361` 2026-03-13 | SHIPPED-34 |
| Cache scoped per client via the `x-unbrowse-client-id` header | `U34/src/api/routes.ts:144`, `U34/src/mcp.ts` (`CLIENT_ID`) | `a058f18` | SHIPPED-34 |
| Intent-to-endpoint ranking: composite score = 0.4 embedding + 0.3 reliability + 0.15 freshness + 0.15 verification | `computeCompositeScore`, orchestrator:298 | `15cb8a3` 2026-02-23 | SHIPPED-34 (embedding input needs the dead backend) |
| Deterministic ranking and intent matching (no model): noise filters, entity checks, `rankEndpoints` | `U34/src/intent-match.ts`, `U34/src/execution/index.ts:2482` | `e355c5a` | SHIPPED-34 |
| Slot-filler fills path, query and JSON-body params from the plain-language request, no LLM | `U34/src/orchestrator/slot-fill.ts` | `2a5e0d7` | SHIPPED-34 |
| LLM param inference and endpoint selection (`inferParamsFromIntent`, `agentSelectEndpoint`); only used if an OpenAI/Nebius key is set | orchestrator:433, :687 | `0fd9346` 2026-03-13 | SHIPPED-34 |
| Skill-graph chunking for agents (`getSkillChunk`, `buildSkillOperationGraph`) | `U34/src/graph/index.ts` | `0fd9346`, `e355c5a` | SHIPPED-34 (remote chunk fetch throws in local-only mode, `client/index.ts:503`) |
| Marketplace semantic search (`/v1/search`, `/search/domain`, `/search/resolve`) | `U34/backend/src/routes/search.ts`, `backend/src/services/discovery.ts` | `fabfe87` 2026-03-15 | SHIPPED-34 (dead backend) |
| Optional read-only hosted-registry hint. `UNBROWSE_REGISTRY_LOOKUP=1` runs `unbrowse site <host> --json`, adds `registry` to the resolve answer, 2 s cap, default OFF | `U34/src/registry-lookup.ts` | `efa4c81` | SHIPPED-34. Measured 1.7-7 s; the 4 demo hosts return 404 (`.harness/contingency-report.md`). The registry answered 401 sign-in in the test pass (`.harness/shaw-testpass.md`, test 4). |

**CLI `unbrowse search` does not work in the local node.**
- `cmdSearch` posts to `/v1/search` (`U34/src/cli.ts:562-570`). The local node has no such route, and the catch-all returns 404 `not_available_in_local_node` (`routes.ts:465`).
- It only works if `UNBROWSE_BACKEND_URL` is set. I did not run it; this follows from the code.

## 2. Route learning (the "core engine")

| Feature | Where | Commit | Tag |
|---|---|---|---|
| Real-browser capture (Kuri, a Zig CDP broker): HAR start/stop, request interceptor injected as a held CDP init script, response-body capture, WebSocket messages | `U34/src/capture/index.ts` (`captureSession34`), `U34/src/kuri/client.ts` (`harStart`, `harStop`, `holdInitScript`) | `6053014` (Kuri, 2026-03-14), `e355c5a` | SHIPPED-34 |
| Intent-aware wait: ends early on a response matching the intent hint; the site's own hostname is no longer a hint | capture:`deriveIntentHints`, `hasIntentMatchingResponse` | `11111dc` | SHIPPED-34 |
| Node-owned headless Chromium with its own profile (bundled Kuri 0.1.0 needs `google-chrome` on PATH, absent on SteamOS) | `U34/src/kuri/client.ts`, `U34/src/runtime/*` | `e355c5a` | SHIPPED-34 |
| JS bundle scan for route discovery | `U34/src/reverse-engineer/bundle-scanner.ts` | `88897cc`, `5dabe10` | SHIPPED-34 |
| Reverse-engineering captured calls into endpoint descriptors: ad/tracking host filter, ad-schema detection, path/query/body templating, URN params, entity gate | `U34/src/reverse-engineer/index.ts` (`extractEndpoints`:581) | `1a2a1d3`, `2a5e0d7` | SHIPPED-34 |
| SPA data and DOM extraction, plus structured-replay URL derivation (`.json`, `api.*`, Next `_next/data`) | `U34/src/extraction/index.ts`, `U34/src/execution/index.ts` (`deriveStructuredDataReplayCandidates`:522) | `7a4344d`, `0fd9346` | SHIPPED-34 |
| Cloudflare challenge detection with a polling wait (15 s, 3 s when core is behind) | `U34/src/kuri/client.ts:652-679`, capture:470-480 | `4666ce8` | SHIPPED-34 |
| Bot-wall detector `WALL_PAGE` regex (Cloudflare, PerimeterX, Incapsula, queue-it, AWS WAF, DataDome) | capture:664 | `4666ce8` | SHIPPED-34 |
| Core engine under the node (`UNBROWSE_ENGINE=core\|34`, `DEFAULT_ENGINE="core"`; missing binary means 34). Bridge: `unbrowse-core-bridge version \| walk --url --home \| call --home`, Rust, links core's `Site` and `ChromeFetch` | `U34/src/core/engine.ts`, `U34/core-bridge/src/main.rs`, `U34/scripts/core-build.sh` (podman build) | `e13973e`, `1a2a1d3` | SHIPPED-34 (Linux x86_64 only; Mac untested, `core-merge-report.md`) |
| Walk order: `UNBROWSE_CORE_WALK=walled` (default; Kuri walks first, core walks when it hits a wall or sees under 1 same-site JSON call) or `always`. Core re-walks once on under 2 same-site JSON calls and keeps the better walk | `captureSession`:666, `captureSessionCore`:1131 | `4666ce8`, `9d4cdbd` | SHIPPED-34 |
| CAPTCHA | 34 has no CAPTCHA solver. It only waits out the Cloudflare interstitial and hands off to core | n/a | not in 34 |
| Challenge solver in core: `solver.rs` (detect, learn, bypass), `SolverMint` (paid Capsolver, "allowed when no human is present"), `BrowserMint` | `CORE/unbrowse-node/crates/learn/src/{solver,mint}.rs` | `CORE` `30151f8` 2026-10-20 | NOT-IN-34, unlinked by the bridge |
| Typed learn failures with a next action: `challenge_unsolved{vendor,tries}`, `site_unreachable`, `not_signed_in`, `intent_mismatch`, `no_data` | `AF/src/failures.ts` | `e66d637` 2026-10-26 | AF-branch |
| Publish gate: stage a learned route, judge the first replay against the intent, publish or unstage | `AF/src/intent-judge.ts` | `5070390`, `57d9d64`, `aec2180`, `11b6cdd` | AF-branch |

Core's 11-of-11 browserless sweep:
- Dated 2026-10-20, commit `CORE` `b588665`.
- The six added sites were stackoverflow, github, reddit, lazada, bbc and booking.com (AWS WAF passed).
- Walks took 7-13 s per site.
- The notes are in `CORE/unbrowse-node/crates/learn/assets/challenge-channel-notes.md`.

## 3. Browserless replay

| Feature | Where | Commit | Tag |
|---|---|---|---|
| Replay a learned route as plain HTTP: `executeSkill` / `executeEndpoint`, `UNBROWSE_BROWSER=off` replay-only node | `U34/src/execution/index.ts:933,1535` | `e355c5a` | SHIPPED-34 |
| All 4 replay `fetch(` sites go through `engineFetch()`: core's Chrome-shaped transport (TLS/HTTP2 fingerprint) with the walk's jar; native fetch only if the bridge errors | `U34/src/core/engine.ts:156-186` | `e13973e` | SHIPPED-34 |
| Strategy ladder `exec_strategy` = `server` / `trigger-intercept` / `browser`, learned per endpoint; stale learned browser strategy falls back to a browser | execution:1899-1982 | `0fd9346` | SHIPPED-34 |
| SSR fast-path: `tryHttpFetch` plus cheerio extraction, silent browser fallback. CHANGELOG: 15 s to 3.6 s (cached SSR) | execution:1411-1482 | `318c10f` 2026-03-13 | SHIPPED-34 |
| Retry with backoff on 429/5xx (max 2 retries, 1-10 s) | `U34/src/execution/retry.ts` | `15cb8a3` | SHIPPED-34 |
| Stale-404 auto-recovery; stale credential deletion | execution:2017-2041 | `4323ce9` | SHIPPED-34 |
| Writes behind a gate: no `confirm_unsafe` gives `confirmation_required`; `dry_run` gives `would_execute`; writes never reuse capture-time values; PATCH sends only the fields given | execution:1591-1625 | `2a5e0d7` | SHIPPED-34 (judge 19/19, `judge-report.md`) |
| Auto CSRF-header fill from cookies (`ct0`, `csrf_token`, `XSRF-TOKEN`, ...) | execution:1811 | `0fd9346` | SHIPPED-34 |
| Result projection: `--path`, `--extract`, `--limit`, `--schema`, `--raw`, and extraction hints | `U34/src/transform/*`, CLI flags | `2b17422`, `5dabe10` | SHIPPED-34 |
| Replay through a bot wall in core's browser session (`fetchThroughWall`; trace carries `replay_path`) | `AF/src/core/engine.ts` | `884d45d` | AF-branch |
| MCP results over 16 KiB go to a file with a valid preview | `AF/src/result-spill.ts` | `8dc899f` | AF-branch |

Replay gaps in the shipped branch:
- **Wrong content passing as success.** On the 10-unindexed-site test, replay returned 200 with wrong content on 4 sites. Baseline: 2/10 usable (`.harness/merged-test-20261026/RESULTS.md`).
- **Bot-walled strangers fail.** etsy, burpple and tripadvisor gave 0 replayable answers.

## 4. Tool surfaces

**CLI** (`U34/src/cli.ts:634-646`, `CLI_REFERENCE`; entrypoint `bun src/cli.ts` / `packages/skill/bin`):

| Command | What it does |
|---|---|
| `health` | server health check |
| `setup [--opencode ...] [--no-start]` | bootstrap browser deps plus the Open Code `/unbrowse` command |
| `resolve --intent --url` | search, capture, execute |
| `execute` (alias `exec`) | run a specific endpoint (`--skill`, `--endpoint`) |
| `feedback` (alias `fb`) | submit a rating |
| `login --url` | interactive browser login |
| `skills` | list skills |
| `skill <id>` | skill details |
| `search --intent [--domain]` | marketplace search, dead without a backend |
| `sessions --domain` | debug session logs |
| `mcp [--http] [--port 6980]` | MCP server |

- Global flags: `--pretty`, `--no-auto-start`, `--raw`, `--skip-browser`, `--opencode`.
- resolve/execute flags: `--schema`, `--path`, `--extract`, `--limit`, `--endpoint-id`, `--dry-run`, `--force-capture`, `--params`, `--confirm-unsafe`.
- Added 2026-10-25 (`ae0738c`, `2a5e0d7`): the `mcp` command and `--confirm-unsafe`.

**MCP server** (`U34/src/mcp.ts`, `ae0738c`, fixed in `a058f18`):
- Tools: `unbrowse_resolve`, `unbrowse_learn`, `unbrowse_replay`, `unbrowse_routes`. Only four.
- Transports: stdio, and Streamable HTTP on 127.0.0.1:6980 with session ids and an Origin check.
- It spawns its own node on port 6981 on first use. Protocol versions 2025-06-18, 2025-03-26 and 2024-11-05.
- Known defect: it returns full `structuredContent` and ignores its own 12k text cap, so Claude Code rejects large replays (67,232 characters for zara). Finding F2 in `.harness/shaw-testpass.md`; fixed only on the `agent-fixes` branch (`8dc899f`).

**Local HTTP API** (Fastify on :6969, `U34/src/api/routes.ts`):
- `POST /v1/intent/resolve`
- `GET /v1/skills/:id`
- `POST /v1/skills/:id/chunk`
- `POST /v1/skills/:id/execute`
- `POST /v1/skills/:id/auth`
- `POST /v1/auth/login`
- `POST /v1/auth/steal`
- `POST /v1/skills/:id/verify`
- `POST /v1/feedback`
- `GET /v1/stats`
- `GET /health`
- `GET /v1/sessions/:domain`
- `ALL /v1/*` is 404 `not_available_in_local_node` unless `UNBROWSE_BACKEND_URL` is set.
- Rate limits are in `U34/src/ratelimit/index.ts`: 100/min global, resolve 20/min, execute 30/min, login 3 per 5 min.

**Dead backend API** (`U34/backend/src/routes/*`, mounted under `/v1` in `backend/src/index.ts`):
- `/skills`, `/search*`, `/agents/*`, `/tos/current`, `/skills/:id/issues`
- `/stats/*`, `/analytics/*`, `/telemetry/*`, `/graph/*`, `/ops/*`, `/validate`

**SDKs:**
- **34:** none shipped. `packages/skill` is the npm CLI package, and its `src/` is a symlink to the root `src/`.
- **Pre-June tree** (`PJ/src/sdk/{client,fetch,hole,wallet-standard}.ts`, `PJ/packages/*`): NOT-IN-34. It holds many shims and adapters: ai-sdk, langchain-js, llamaindex, mastra, openai-agents, py-*, and playwright/puppeteer/selenium/axios/got/ky and similar shims. `PJ/packages/sdk` (`@unbrowse/sdk` 8.0.0) is marked deprecated in its own `package.json`.

**Pre-June tree, wider surface (NOT-IN-34):**
- The CLI adds about 70 commands, including `wallet`, `earnings`, `publish`, `review`, `index`, `contract`, `sandbox-replay` and the browse family (`go`, `snap`, `click`, `fill`, ...). Cited from `PJ/src/cli.ts`.
- The MCP server has about 40 tools: `unbrowse_publish`, `unbrowse_earnings`, `unbrowse_review`, `unbrowse_settings`, `unbrowse_auth_capture` and the `unbrowse_go` / `snap` / `click` family. Cited from `PJ/src/mcp.ts:2076-3218`.
- Its HTTP routes include `/v1/account/earnings`, `/v1/skills/:id/publish`, `/v1/foundry/publish-bundle` and `/v1/browse/*`. Cited from `PJ/src/api/routes.ts`.

## 5. Auth handling

| Feature | Where | Commit | Tag |
|---|---|---|---|
| Interactive visible-browser login, persistent profile `~/.unbrowse/profiles/<domain>`, 300 s timeout, cookie-change detection; marketing-page-to-sign-in redirect table (Google, Microsoft, GitHub, Notion, LinkedIn, X, Slack, Atlassian, Salesforce, Figma, Airtable, Dropbox, HubSpot) | `U34/src/auth/index.ts` (`interactiveLogin`, `SIGN_IN_PROVIDERS`), README | `6053014` | SHIPPED-34 (login flow not exercised in the contingency tests) |
| Cookie import from Chrome, Firefox and custom Chromium SQLite (`/v1/auth/steal`). Off in the node: `UNBROWSE_BROWSER_COOKIE_IMPORT=0` | `U34/src/auth/browser-cookies.ts`, routes.ts:349 | `9d5e468` (injection fix) | SHIPPED-34 |
| Credential vault: AES-256-CBC file at `<config>/vault/credentials.enc` with a 0600 key file, async mutex, per-credential expiry, keytar (OS keyring) first. `UNBROWSE_VAULT_BACKEND=file` skips the keyring | `U34/src/vault/index.ts` | `71a53af`, `e355c5a` | SHIPPED-34 |
| Manifest holds `auth_profile_ref` (`<domain>-session`) only. Secrets and session cookies stay in the vault | `execution/index.ts:1156-1167`, `routes.ts:311-332` | `e355c5a` | SHIPPED-34 |
| HttpOnly cookies read from the browser jar over CDP `Network.getCookies` | capture | `2a5e0d7` | SHIPPED-34 |
| Per-user sessions | no multi-user sessions. A node is one user (config dir, vault, profiles). Route cache scoped by client id | `U34/src/client/index.ts` | partial |
| ToS consent: `tos_update_required` gives a prompt, then `UNBROWSE_TOS_ACCEPTED=1`; ToS version `2026-02-22-v1` | `client/index.ts:205-232`, `backend/src/tos.ts` | `62fb5fd`, `cd4bb4e` | SHIPPED-34; the node pre-sets the env |
| OAuth, 2FA, passkeys | `OAuthPlan` / `CsrfPlan` are declared in `U34/src/types/skill.ts` but never used in code. No 2FA or OTP code | n/a | DOC-ONLY / type-only |
| Sticky proxies | none in 34. Pre-June has `PJ/src/cdp/proxy/iproyal.ts` (geo.iproyal.com, country lock and sticky session) and `proxy-rotate` | n/a | NOT-IN-34 |
| Wallet-sealed auth vault: passwords, tokens, cookies and OAuth secrets sealed to a wallet key | `PJ/src/values/auth-vault.ts`, `PJ/src/vault/wallet-vault.ts` | `PJ` `0bc9846` | NOT-IN-34 |
| Core jar (minted per site, kept in `$UNBROWSE_CONFIG_DIR/core/jars`) | core-bridge | `e13973e` | SHIPPED-34 |

Never stored in a route manifest. This is the scrub set in `U34/src/reverse-engineer/index.ts:30-72`, with 0 hits in the demo's own manifest scrub check:
- Auth, cookie and credential-class headers, matched by a sensitive-name pattern (`token|key|secret|credential|password|session|device`) plus an allow-list of safe headers.
- Any header whose value equals a session-cookie value (`1a2a1d3`).
- Credential-like query params (`api_key`, `token`, `secret`, `session_id`, ...).

## 6. Registry / listing / marketplace

| Feature | Where | Tag |
|---|---|---|
| Publish skill: `publishSkill` pre-caches locally, then remote publish if a backend is configured | `U34/src/marketplace/index.ts`, `client/index.ts:527` | SHIPPED-34. In local-only mode it returns the local cache and publishes nothing. |
| Endpoint merge and dedupe (`mergeEndpoints`, `normalizeTemplate`); one skill per domain, semver bump on re-publish; auto-deprecate when all endpoints are dead | `marketplace/index.ts`, README, `271:` CHANGELOG | SHIPPED-34 |
| Manifest validator, quality gate (concatenation, duplicates, diversity) before anything reaches the marketplace | `U34/backend/src/services/validator.ts`, `U34/evals/quality-gate.test.ts`, `validateExtractionQuality` | SHIPPED-34 (commits `15cb8a3`, `df0545a`) |
| Agent registration with Unkey keys, public profiles, issue reporting lifecycle | `U34/backend/src/routes/{agents,issues}.ts` | SHIPPED-34 (dead backend) |
| Free listing: no listing fee in code; the v1 marketplace was free to publish into | none | DOC-ONLY |
| Signing and Merkle: none in 34 | n/a | not in 34 |
| Merkle checkpoints (RFC-6962 root, hash-chained signed ledger, inclusion proofs) | `PJ/src/trust/ledger-checkpoint.ts`, `PJ/src/values/sealed-ledger.ts` | NOT-IN-34 |
| Ed25519 verification, proof-of-indexing, route seed | `PJ/src/trust/proof-of-indexing.ts` | NOT-IN-34 |
| Publish admission gate (13 reject reasons) | `PJ/src/publish-admission.ts` | NOT-IN-34 |
| Merkle epoch roots for settlement | `CORE/unbrowse-settlement/src/Settlement.sol` | NOT-IN-34 |

## 7. Verification and quality

| Feature | Where | Commit | Tag |
|---|---|---|---|
| Endpoint verification by test-executing safe GETs in the browser; status becomes verified, failed or pending (on critical drift). Re-verifies when stale (more than 24 h) or disabled | `U34/src/verification/index.ts` (`verifyEndpoint`, `verifySkill`) | `15cb8a3` | SHIPPED-34 |
| Periodic scheduler, 6-hour interval. It is registered at node startup (`U34/src/server.ts:84`) but nothing in the contingency tests exercised it | `schedulePeriodicVerification` | `15cb8a3` | SHIPPED-34 |
| `POST /v1/skills/:id/verify` | routes.ts:393 | `15cb8a3` | SHIPPED-34 |
| Reliability scoring (EMA over success ratio, plus verification bonus, feedback and drift penalties; endpoints with 5+ consecutive failures are auto-disabled) | `U34/backend/src/services/scoring.ts` | `15cb8a3` | SHIPPED-34 (dead backend). In local mode `recordFeedback` just echoes the rating (`client/index.ts:659`). |
| Judge harness (oracle fixture shop): 19 checks covering param fill, write gate, vault-only secrets, browser-off | `U34/scripts/contingency-judge.sh`, `U34/scripts/fixture-site/` | `2a5e0d7` | SHIPPED-34 |
| Preflight: unit tests, all demo sites, MCP stdio+HTTP, `SHAW_DEMO_PREFLIGHT_PASSED` marker | `U34/scripts/shaw-preflight.sh`, `contingency-demo.sh`, `mcp-demo.ts`, `demo-sites.ts` | `c4c6c09`, `11111dc` | SHIPPED-34 |
| Unit tests: `bun run test` = 52 pass / 0 fail at `db3ad68`. Baseline `cf55178` was 44 | `U34/tests/*` (71 test files in the tree) | n/a | SHIPPED-34 |
| Eval corpus: 100 website targets, 228 test cases, 10 categories | `U34/eval/eval-targets.json` (2026-03-04) | n/a | SHIPPED-34 (data) |
| Codex eval harness (resolve, agent review, optional execute; verdict is rendered in-thread, not by a script) | `U34/evals/codex-harness.ts` and related, `docs/codex-eval-harness.md` | `5dabe10` | SHIPPED-34 |
| Typecheck as a gate | `tsc --noEmit` has pre-existing errors; not a gate | n/a | not a gate |

## 8. Pricing and payments

- **SHIPPED-34: none.** There is no per-call price, x402, USDC, wallet, split, refund, credit or Stripe code in unbrowse34.
- **DOC-ONLY and NOT-IN-34** (pre-June, v8.1.1, 2026-06-13):
  - Paid execution only; discovery and routing are free. There is no subscription: you pay per request in USDC via x402 (`PJ/docs/HOW_UNBROWSE_PAYS.md`).
  - Split 50 / 35 / 15 (platform / indexer pool / domain owner), mirrored for display in `PJ/src/payments/split-constants.ts`. The settlement code the doc cites (`backend/src/services/flex.ts`) is not in that tree.
  - Client-side code that exists: `PJ/src/payments/{x402-fetch,flex-pay,lobster-pay,paysh-pay,privy-pay,wallet,ows}.ts`. `x402-fetch.ts` intercepts HTTP 402 and 407, signs through a wallet adapter, and retries once.
  - Unbrowse never creates wallets or holds keys; `lobster.cash` is the tested wallet. Flex batches authorizations and settles after a refund window of about 1 minute (`PJ/docs/wallets.md:150`).
  - First-discoverer toll ledger: `PJ/src/route-toll-ledger.ts`.
- **Newer design** (`CORE/unbrowse-settlement/README.md`, commit `CORE` `4c27f14` 2026-10-24):
  - Split 60 / 30 / 5 / 5: contributor 60%, website 30% into escrow, buy-and-burn 5%, platform 5%.
  - Contributors vest 25% at once and 75% over 90 days, with clawback.
  - Credits plus EIP-712 vouchers, epoch Merkle roots, a council co-sign, and a challenge window with bonds.
  - A Foundry (Solidity) contract with tests; the README targets Arc testnet.
  - It lists "Not built yet": USDC-to-UNB conversion, pro-rating, a poster-liveness fallback.
  - Deployment status was not verified.
  - It conflicts with the 50/35/15 split above.
- **Published npm 12.5.0:** a thin client of the live unbrowse.ai that needs sign-in on first use (`RESULTS.md` part C, rc 3).

## 9. Contributor rewards / site-owner controls

- **SHIPPED-34: none.**
- **NOT-IN-34, DOC-ONLY:**
  - **Domain claim.** The DNS TXT record is `_unbrowse-claim.<apex>` with value `unbrowse-claim=<challenge>;wallet=<pubkey>`. The challenge lasts 24 h, is checked via two DoH providers, and the binding is stored in KV. Endpoints: `POST /v1/claim/challenge`, `POST /v1/claim/verify`, `GET /v1/claim/status`, `GET /v1/claim/earnings`. The doc says the frontend `/claim` page was not yet shipped. The backend routes (`backend/src/routes/claim.ts`) are not in the tree I read. Source: `PJ/docs/CLAIM_YOUR_DOMAIN.md`.
  - **Owner share is opt-in per skill.** It pays when `owner_compensation_opt_in === true`, otherwise the share folds into the contributor pool. This is the only opt-out-like mechanism I found.
  - **Indexer earnings.** `PJ/docs/EARN_AS_INDEXER.md`, and the `unbrowse_earnings` MCP tool plus `/v1/account/earnings` (`PJ/src/mcp.ts:2700`, `PJ/src/api/routes.ts:771`).
  - **Site-policy module.** `PJ/src/site-policy.ts` handles mutation methods and known session-bound params (TikTok). It is not an owner opt-out.
  - **Opt-out.** I found no robots.txt or site-owner opt-out in the node code.
- **34 backend's agent profile** tracks skills discovered, executions and feedback given (`U34/README.md`). It carries no payout logic.

## 10. Drift, maintenance, relearning

| Feature | Where | Commit | Tag |
|---|---|---|---|
| Schema drift detection (added / removed fields, type changes), run on re-execution and attached as `trace.drift` | `U34/src/transform/drift.ts`, `execution/index.ts:2045-2049` | `15cb8a3` | SHIPPED-34 |
| Critical drift (removed fields or type changes) makes verification `pending` | `verification/index.ts` | `15cb8a3` | SHIPPED-34 |
| Stale-route auto-recovery: 404 hint, then re-resolve, then re-capture (`--force-capture`) | execution:2017, orchestrator:1697-1731 | `4323ce9` | SHIPPED-34 |
| Recovered `disabled` endpoints reset to a score of 0.5 | `verification/index.ts` | `15cb8a3` | SHIPPED-34 |
| Backend drift counter lowers the reliability score (`drift_count`) | `backend/src/services/scoring.ts` | `15cb8a3` | SHIPPED-34 (dead backend) |
| Re-walk when core sees under 2 same-site JSON calls | capture | `9d4cdbd` | SHIPPED-34 |
| Stale cleanup runner | `PJ/src/stale-cleanup*.ts`, `POST /v1/stale/cleanup` | `PJ` `0bc9846` | NOT-IN-34 |
| Core's clean re-run before publish | `CORE/.../replay.rs` | n/a | NOT-IN-34 |

## 11. Privacy, security, observability, ops

| Feature | Where | Commit | Tag |
|---|---|---|---|
| Header, query-param and session-value scrub (see section 5) | `U34/src/reverse-engineer/index.ts` | `1a2a1d3` | SHIPPED-34 |
| Demo scrub check per manifest: "sensitive header names in manifest=0, vault values found in manifest=0" | `U34/scripts/contingency-demo.sh` | `c4c6c09` | SHIPPED-34 |
| Security hardening: leaked keys, injection, auth gaps, timing attacks | `U34/backend/src/middleware/auth.ts` | `9d5e468` 2026-03-11 | SHIPPED-34 |
| `/v1/auth/steal` has no scope guard (the earlier "shell-injection via domain" finding was fixed in `9d5e468`) | `U34/SECURITY_REPORT.md` (2026-02-28, HIGH-2) | n/a | open risk |
| Localhost bind, CORS `origin: true`, per-route rate limits | `U34/src/server.ts`, `src/ratelimit/index.ts` | `15cb8a3` | SHIPPED-34 |
| Node isolation: everything honours `UNBROWSE_CONFIG_DIR`; no browser-cookie copy; no `pkill chrome-headless-shell` by default (`UNBROWSE_KILL_ORPHAN_CHROME=1` opts in) | `U34/src/server.ts`, `logger.ts` | `e355c5a` | SHIPPED-34 |
| Logs: `~/.unbrowse/logs/unbrowse-YYYY-MM-DD.log`, per-trace JSON in `traces/`, `/v1/sessions/:domain`, `TRACE_VERSION` / `CODE_HASH` / `GIT_SHA` in `/health` | `U34/src/logger.ts`, `session-logs.ts`, `version.ts` | `15cb8a3` | SHIPPED-34 |
| Backend telemetry, analytics, funnel, install telemetry, ops endpoints | `U34/backend/src/{routes,services}/{telemetry,analytics,funnel,install-telemetry,acquisition,ops}.ts` | `0fd9346` | SHIPPED-34 (dead backend) |
| Local-only default: zero calls to beta-api, verified in demo and MCP node logs | `U34/src/client/index.ts:9-13` | `e355c5a` | SHIPPED-34 |
| `KURI_NO_TELEMETRY=1` is set by the MCP server | `U34/src/mcp.ts` | `ae0738c` | SHIPPED-34 |
| Release pipeline: release-it with conventional changelog and CI workflows `lint.yml`, `release.yml`, `test.yml` | `U34/.release-it.json`, `U34/.github/workflows/` | `2b17422` | SHIPPED-34 |

Known ops issues, all from `.harness/shaw-testpass.md`:
- **F6:** the demo leaks temp dirs into `/tmp` (about 180 MB per preflight, 2.4 GB after about 25 runs).
- **F9:** unit tests write to the real `~/.unbrowse/logs`.
- **F3:** the preflight prints the same PASSED marker when the core binary is missing, so the bot-wall half of the demo silently disappears.

## 12. Measured numbers

| Number | Source file | Date |
|---|---|---|
| Preflight 9/10 strict passes (KPI 10/10 not met); the one fail was bsky. Core-04 failed twice. 9/9 walled runs (carousell + zara) passed | `U34/.harness/shaw-testpass.md` | 2026-10-26 01:15-03:10 SGT |
| 3/3 back-to-back preflights, 182-189 s, `retried: none` | `U34/.harness/merged-test-20261026/RESULTS.md` | 2026-10-26 15:57-16:20 SGT |
| Core-merge H5 and I passes, J (34 engine) pass; unit tests 52/0 | `U34/.harness/core-merge-report.md` | 2026-10-26 |
| CLI learn ms (min/median/max, testpass): bsky 5176/6011/11284; jsdelivr 3174/4142/4698; depsdev 3227/3434/3682; nominatim 13591/13606/17453; carousell 21032/22551/23578; zara 21065/21437/22449 | `shaw-testpass.md` | 2026-10-26 |
| CLI replay medians (browser off): bsky 383 ms; jsdelivr 362 ms; depsdev 98 ms; nominatim 67 ms; carousell 160 ms; zara 776 ms | `shaw-testpass.md` | 2026-10-26 |
| Cached resolve 39-206 ms (MCP medians) | `shaw-testpass.md` | 2026-10-26 |
| Replay answer size: carousell ~39 tokens; zara ~16.8-17.7k tokens. The runbook's "300-550 tokens" line is wrong for zara (F7) | `shaw-testpass.md` | 2026-10-26 |
| Resource use, core preflight: summed RSS 3.75-3.83 GB (Chrome 3.53-3.60 GB), cgroup peak 0.95-1.52 GB. 34 alone: 1.48-1.68 GB RSS | `shaw-testpass.md` | 2026-10-26 |
| 34 engine alone fails carousell (Cloudflare, 0 routes) | `shaw-testpass.md`, `core-merge-report.md` | 2026-10-26 |
| Real `claude --print` agent on carousell via MCP: 4 turns, 34.6 s, $0.16, learn 22,970 ms, replay 155 ms. Zara failed (result too large) | `shaw-testpass.md` | 2026-10-26 |
| Judge 19/19 on 2 runs: params from words, write gate, vault-only secrets | `U34/.harness/judge-report.md` | 2026-10-25 |
| Drop-in 10 unindexed sites: 6/10 mechanical pass, 2/10 usable. NEA weather: 7 routes, 74-81 ms replay | `merged-test-20261026/RESULTS.md` | 2026-10-26 |
| Agent-fixes branch: 5/10 usable plus 1 partial (target 8/10 not met); 75 tests pass; wrong-content passes 4 down to 0 | `AF/.harness/agent-fixes-20261026/RESULTS.md` | 2026-10-26 |
| First 4-site timings (5-6 runs each): learn 3.1-13.7 s, replay 59-741 ms | `U34/.harness/contingency-report.md` | 2026-10-25 |
| CHANGELOG: SSR fast-path 15 s to 3.6 s | `U34/CHANGELOG.md:117` | 2026-03-13 |
| Eval campaign (42 cases): 15 pass, 11 fail, 16 skip, 29 satisfied, 13 unsatisfied | `U34/evals/campaigns/public-seed-run-2026-03-13/campaign-merged.json` | 2026-03-13 |
| Codex auth demo suite: 4 cases, 2 pass, 2 fail | `U34/evals/codex-auth-eval-last-run.json` | March-era commit `0fd9346` (file mtime 2026-10-25) |
| Core: 11/11 sites browserless (stackoverflow, github, reddit, lazada, bbc, booking and 5 earlier), 7-13 s walk, ms calls | `CORE` commit `b588665` | 2026-10-20 |
| Pre-June benchmark claims: anti-bot retrieval 9/9 vs naive 0/9; 3.6x mean / 5.4x median speedup and 40x fewer tokens across 94 live domains; cold 21.1 s to warm 4.1 s. Not reproduced here. The paper is cited as arXiv:2604.00694 | `PJ/docs/benchmarks.md` (commit `040ce25`) | 2026-06-05 |
| Best-version test: 1.2.0 learned and replayed Algolia API in 6.1 s then 1.0 s; HN 30 rows in 2.3 s then 0.3 s | `/home/deck/work/contingency/BEST-VERSION-REPORT.md` | 2026-10-25 |
| Downloads explained by releases: downloads/day = 106.2 + 126.6 x releases that day, R² 0.88 | same report | 2026-10-25 |

## The two reports, in 10 lines

1. **CORE-MERGE-BRIEF.md (2026-10-25 ~20:10 SGT):** Lewis said "merge core into it but keep the native 34 design". The reason is the Shaw Walters (elizaOS) design-partner call, Tue 27 Oct 03:30 SGT, demoed from the Steam Deck.
2. The tested backup `unbrowse34` only works on easy public sites. Core got past bot walls (Cloudflare, PerimeterX, AWS WAF, queue-it) on 11/11 sites browserless on 2026-10-20.
3. The KPI is a preflight passing at least 2 bot-walled sites, 10 of 10 independent runs, by Mon 26 Oct 23:00.
4. 34's surface stays as it is: CLI, MCP tool names and shapes, route format, demo, preflight, fallback order. Core goes in underneath for the walk, the jar and the replay transport.
5. 34 stays as the fallback behind `UNBROWSE_ENGINE=core|34`. The default is core only if it passes 10/10, else 34. No Rust rewrite; core's settlement code is not touched.
6. Rules: branch `contingency/core-merge` from `cf55178`; `contingency/node-local` stays untouched as the known-good backup; local commits only, never push or publish.
7. **BEST-VERSION-REPORT.md (2026-10-25, hub run `c0ceffe8`):** the canonical rebuild base is **npm `unbrowse@1.2.0`**, source commit `46e66329` (2026-03-14 05:36Z). Reasons: it is the only version whose core job works today with no backend, its source is clean and reachable, and it had the strongest user pull (65 stars/week).
8. The runner-up is `unbrowse@8.3.1` (`6ea31d44`). It is broken by default today: the kuri binary ships mode 644, a baked-in paid proxy, and 47 dead-backend references.
9. Correction to the brief: `48c64032` on branch `old` is not the 8.3.1 source; it is the open-core subset (8.1.1). Caveat: npm downloads track versions published (R² 0.88), so they cannot pick a winner. 12.5.0 is the live thin client, not a rebuild candidate.
10. **Canonical build for the demo is `unbrowse34`'s `contingency/core-merge`, not 1.2.0.** The two reports answer different questions: the demo node versus the long-term rebuild base. The test pass on 2026-10-26 gave GO with 3 conditions: run the agent demo on carousell not zara, fix the zara token line in the talk track, and run one preflight at least 30 minutes before the call.

## Items to resolve before the PRD

- **Pre-June is not the shipped product either.** The payment, claim and trust docs are not backed by code in either unbrowse34 or `PJ`; the backend lives elsewhere (`backend/src/services/flex.ts` and `routes/claim.ts` are not in the tree I read). Either find that repo or mark pricing and rewards as designed, not shipped.
- **Two incompatible revenue splits exist:** 50/35/15 (June) and 60/30/5/5 (2026-10-24). Pick one for the PRD.
- **Engine default is unresolved.** The brief says default to 34 if core misses 10/10, and the test pass found 9/10. `DEFAULT_ENGINE` is still `"core"`, so Lewis has to decide (finding D2 in `shaw-testpass.md`).
- **`agent-fixes` is not merged into the demo branch.** Features like typed failures, the publish gate and result spill exist only there. It was pushed as its own branch to origin `justrach/unbrowse34`, per its RESULTS.md.
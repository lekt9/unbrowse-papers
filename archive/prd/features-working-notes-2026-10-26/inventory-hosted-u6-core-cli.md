# Unbrowse shipped-feature inventory (as of 2026-10-26)

## 0. Read first: which refs I cited

- `/home/deck/unbrowse6` is checked out at `fix/deploy-wait-settle` (8c4654d, 2026-10-01). It is 782 commits behind `origin/master` (1998771, 2026-10-21). I read `origin/master` with `git show` and `git grep`. Hashes below are `git log origin/master -1 -- <path>`.
- `/home/deck/work/unbrowse` is checked out at `fix/cli-pipe-truncation` (4ae0ada0, 2026-09-30), 53 commits behind `origin/main` (e8f5f04b, 2026-10-18, CLI v12.5.0). I cited `origin/main`.
- Any file or doc read from the stale checkout is stale. Example: the checkout's `docs/api.md` still advertises x402, which `origin/main` removed.
- Ledger caveat: `unbrowse6/GATES.md` has evidence-closed gates only for G0–G25. Every later gate is unchecked (`[ ]`) even where code and tests exist. "Gate open" is not the same as "not shipped".
- Not in the three repos: `/home/deck/work/drift-fix-2026-10-22.md` (the owner's decision ledger). I used it only to mark what is decided and what is open.

---

## 1. unbrowse-core: AGENTS.md summary

**What it is.** The new engine monorepo. Its first commit is 4384086 (2026-10-16). Three parts:
- `unbrowse-browser/`: a fork of `vercel-labs/agent-browser` taken at `dac13bb` (0.39.1). The fork is a thin patch (`unbrowse-browser/FORK.md`, 1c4d75c).
- `unbrowse-node/`: Rust workspace with crates `core`, `learn` and a Tauri `app`.
- `unbrowse-settlement/`: Foundry/Solidity contract.

**What AGENTS.md says** (`/home/deck/work/unbrowse-core/AGENTS.md`, d14eee1, 2026-10-20):
- It is a strategy-and-pattern guide for agents working in the repo.
- Pipeline: `mint → walk → trace → route → call`.
- The node links the engine as a library and never drives a daemon over a socket. This is deliberate, to remove stale daemons, environment captured at launch and sessions that outlive a relaunch.
- A door checks three layers: request shape, session, handshake (TLS JA4 and HTTP/2 settings).
- Operating rules:
  - One identity end to end.
  - Session values are optional at call time.
  - Recorded statuses are expected statuses.
  - Order steps by dependency, then by state.
  - Pages are the browser's job; calls are the node's.
- Anti-patterns: site-specific code in the transport, and reading a fingerprint instead of measuring it.

**Status versus the npm CLI.**
- AGENTS.md contains no "canonical", "supersedes" or "replaces" statement. I grepped all non-vendored `.md` files in the repo.
- The npm `unbrowse` package (`/home/deck/work/unbrowse`) is explicitly a thin client for the hosted service. It says "No browser, no site logic" (`AGENTS.md`, dee696e4).
- unbrowse-core is the separate "node" design: local, with user-owned keys, vault and wallet.
- The only link between them is `unbrowse-core/.mcp.json`, which runs `bun x unbrowse mcp` against the hosted proxy.
- No `unbrowse-node` build or release is wired into the npm CLI or the hosted product.
- The drift ledger records "node/core repo private; `unbrowse-core` crates `license = "Apache-2.0"` but repo private" (open item O9).

**Untracked local doc** (`unbrowse-core/LOCAL-USE.md`, dated 2026-10-21, not committed): a local runbook for the Steam Deck.
- `unbrowse-lewis` copies Lewis's Chromium cookies into a headless clone.
- It records a TLS-patch segfault bug that is "fixed locally, not upstream".

**Design intent versus code.**
- The Tauri UI has only Overview and Wallet screens. Routes, Vault, Agent access, Activity and Settings render `NotBuilt` ("This area comes in a later slice"): `unbrowse-node/app/ui/src/App.tsx` and `screens/NotBuilt.tsx`.
- The node app's Rust surface is one command, `identity`: `unbrowse-node/app/src/main.rs`.

---

## 2. Area 1: discovery and search

### In code (unbrowse6 `origin/master`)

| Feature | Path and name | Commit |
|---|---|---|
| MCP `unbrowse_discover`: searches private capabilities, then the public registry; Jev reranks (G67). | `src/lib/unbrowse/mcp.ts`; `engine.ts searchCapabilities` | 6f62957 / 763ea01 |
| REST `POST /api/v1/capabilities/search` and `GET /capabilities/:id`. | `src/lib/unbrowse/http.ts`, `openapi.ts` | 95e2a8a / 2a8b52a |
| Discover hints per hit: `health`, `state` (warm/rendered/cold), p50/p95, successRate, `next`. | `learn/hints.ts` | 0fec72b |
| Broken public tools withheld unless the query names the site; sign-in tools only offered if the workspace can sign in (`withheld.signIn`). | `access-scope.ts`; `engine.ts listingGate` | b4567f6 |
| Routing fit checks so a task only reaches a tool about its subject (G110/G115); constraint reporting for unapplied location/price/date/count. | `constraints.ts`, `builtin-fit.ts`, `jev-route.ts` | 60ad22d / b99d855 / 4921d71 |
| Intent enrichment at learn time (deterministic phrasings, synonym table). | `learn/intents.ts` | f0ba345 |
| Public registry endpoints, no auth: `GET /api/v1/sites?q=` (with `?catalog=1`), `/sites/:host`, `/readiness`, `/official`, `/marketplace`. | `http.ts`, `registry/marketplace.ts` | 521cce5 |
| Registry site count: 633 live on 2026-10-22 (browser-learned 347, form 234, OpenAPI 30, OpenSearch 22); live `GET /api/v1/sites` returned `total: 633`. | `/home/deck/work/drift-fix-2026-10-22.md` row 5 | – |
| Indexed from what a site declares: its own MCP server, OpenAPI, OpenSearch, sitemaps, llms.txt, JSON-LD, GraphQL introspection, and the owner manifest `/.well-known/unbrowse.json`. Produces an agent-readiness score. | `registry/native.ts`, `registry/native-tools.ts` | bf08ba6 |
| Plain-language question compiled to a pinned API: `POST /api/v1/queries`, `GET/POST /api/v1/q/:id`. | `queries.ts` | 62dea19 |
| Per-app MCP scope and skill: `/mcp/<app.domain>`, `GET /sites/<host>/skill.md`, per-site hosts `<site>-mcp.unbrowse.ai`, agent-skills index `/.well-known/agent-skills/index.json`. | `scopes.ts`, `registry/site-pack.ts`, `deploy/cloudflare/hosts.js` | fc72433 / 0fec72b |
| Hosted MCP endpoints: `https://unbrowse.ai/mcp` and `https://v3.unbrowse.ai/mcp`. v3 is an alias origin: `PUBLIC_ORIGIN=https://unbrowse.ai`, `ALIAS_ORIGINS=https://v3.unbrowse.ai,...`. Server card at `/.well-known/mcp/server-card.json`. | `deploy/cloudflare/wrangler.jsonc`, `src/routes/mcp.ts` | – |
| Connected apps: `unbrowse_connect`, `/api/v1/connectors/*` (about 7,000 apps in `data/connector-apps.json`; Composio-managed sign-in for apps with no MCP server of their own). | `connectors/service.ts`, `connectors/composio.ts` | b99d855 / fc917bb |
| Marketplace page `/marketplace`. | `src/routes/marketplace.tsx` | 521cce5 |

### In code, but off or flagged
- Index queue: misses become bounty jobs. `docs/plans/index-queue.md` says "built behind flags, off everywhere, 2026-10-12". Code: `index-queue/queue.ts` d6f50f0, `deploy/cloudflare/index-queue.js`.

### unbrowse-core and npm CLI
- unbrowse-core has no discovery or index. Its `unbrowse-node/crates/learn/src/site.rs` is a single-URL fetch, not a registry.
- npm CLI (`origin/main`): `discover`, `registry`, `site`, `openapi`, `tools [query|name]` (fd62ac7c).

### Docs only
- Per-route pricing and a marketplace of paid routes. `docs/whitepaper/paper-vs-product.md` (`origin/main`) lists these as "Not shipped".
- The paper's composite-score intent resolution (embeddings, reliability, freshness). The product uses Jev plus keyword ranking instead.
- A2A and ANP protocol coverage.

---

## 3. Area 2: route learning

### Hosted (unbrowse6)

| Feature | Path and name | Commit |
|---|---|---|
| Cloud browser: patchright, headful (Xvfb), `@ref` snapshots, recording from first navigation, `unbrowse_browse_open/snapshot/act/finish/close`. | `browse/service.ts` | 6f62957 |
| Compiler: request families; telemetry/static/poll/challenge classification; cross-session diff finds inputs; producer→consumer token binding; outcome selection; page-read and rendered capabilities; hydration blobs (`__NEXT_DATA__`, Nuxt, Apollo, JSON-LD); embedded params (Algolia/GraphQL). | `learn/compile.ts`, `classify.ts`, `page-read.ts`, `rendered.ts`, `hydration.ts`, `embedded.ts`, `providers.ts` | 028fa04 / 20f4ce9 / fc72433 |
| Harness YAML (`unbrowse/v1alpha1`) plus generated SKILL.md; `GET /learned/:id/harness.yaml` and `/skill.md`. | `learn/harness.ts` | e098b55 |
| Lifecycle `observed → candidate → validated` per package digest. | `learn/compat.ts`, `types.ts` | 34810e0 |
| Wrong-but-verified guards at learn time: `query_ignored`, nonsense-value probe, pinned-input check. | `learn/verify.ts`, `registry/pinned.ts` | 12fad75 |
| Tool dedupe and triage; `POST /api/v1/tools/triage[/jev]`. | `learn/dedupe.ts` | b4567f6 |
| `POST /api/v1/learn` and MCP `unbrowse_learn` from HARs or traces. | `http.ts`, `learn/har.ts` | – |
| Agent-driven site indexing: `exploreSite`, `POST /api/v1/index`, `unbrowse_index`, `unbrowse_index_status`. Harness refuses sign-in, buy/post/delete clicks and other sites. Caps `UNBROWSE_INDEX_PER_DAY=5`, 25 min, 50 rounds. | `explore/agent.ts`, `explore/jobs.ts` | 6d18017 / a088588 |
| Registry crawl (indexer containers or Codegraff boxes, `INDEXER_BOXES=1`): robots.txt, OpenSearch probe, browser driver, journaled outcomes. | `registry/indexer.ts`, `probe.ts`, `robots.ts`, `deploy/cloudflare/indexer-boxes*.js` | 0fec72b |
| Jev-driven browsing, behind `UNBROWSE_JEV_BROWSER`. | `browse/jev-driver.ts` | dd99453 (stale checkout; absent from the `origin/master` listing, which I did not check) |
| Local-browse: the cloud agent drives a browser on the user's machine, via `POST /api/v1/browse-local`. The result is workspace-private and never published. | `client-browser.ts` | 49c0424 (stale checkout; the `origin/master` listing shows `client-browser.ts`) |
| Session replay: visitor sessions recorded with rrweb, agent sessions recorded server-side, searchable (`unbrowse_replay_*`, `/api/v1/replays*`). | `replay/service.ts`, `deploy/cloudflare/replay.js` | e58758c / 2cd2076 |

### Bot walls and challenges (hosted)
- Challenge classification and broker: `challenge.ts` (b1a0b26). Single-use proofs, shared retry budget, a challenge mid-run becomes a same-session verification requirement.
- Scrapling adapter (pinned Python, `curl_cffi`): `browse/scrapling.ts` (c52daf0), `browse/scrapling-recovery.ts` (c1efd1a).
- 2Captcha integration for Turnstile, reCAPTCHA v2, hCaptcha and DataDome, active only when `TWOCAPTCHA_API_KEY` is set: `browse/captcha.ts` (ece2627). It is wired in `browse/service.ts` via `armCaptcha` and `solvePageCaptcha`.
- Web Bot Auth, RFC 9421 signed requests to sites, plus the key directory at `/.well-known/http-message-signatures-directory`. Active only with `WEB_BOT_AUTH_PRIVATE_KEY`; the cloud browser is not signed: `webbotauth.ts` (bc06ff7).
- Next.js `/_next/data` fallback: `fallback/next-data.ts`. Reddit read through its own JSON: `fallback/reddit.ts`.
- Bot checks that clear themselves are waited out, for at most 15 s (`BOT_CHECK_WAIT_MS`). Source: GATES.md G112, `origin/master`.

### unbrowse-core engine internals (the new engine)

| Feature | Path and name | Commit |
|---|---|---|
| Passive capture: every finished request as a HAR entry with cookies and bodies, plus typed actions. Typed secret, one-time-code and card fields are marked secret. | `unbrowse-browser/core/src/capture.rs` `CaptureLog`; FORK.md | 939658a |
| `mint()`: in-process Chrome launch, walk and settle, returns `MintedSession` (cookies plus widget tokens). Options include a persistent profile per site and attach mode (`cdp_endpoint`, `UNBROWSE_CDP`). `walk_har`, `walk_response`, `walk_page`. | `unbrowse-browser/core/src/session.rs` | 7271c1b |
| Value classification `Input / Constant / Derived / Minted / Computed` by diffing sightings; provenance tracing into JSON, headers, Set-Cookie and text. | `learn/src/graph.rs build()/build_full()`, `provenance.rs`, `slots.rs`, `trace.rs` | e73f92d / 2b8b43f / be8cd1c / 426ec7f |
| Gatekeeper recognition by host (`px-cloud.net`, `awswaf`, `queue-it`, `datadome`, `kasada`, `akamai`, `turnstile` and others). | `walk.rs is_gatekeeper` | e73f92d |
| Jev/Clef judgment layer: goal-request selection by plain words, exchange relevance, origin disambiguation, block-page detection. Confidence bars fall back to deterministic rules. Source: commit 2befbc3 reports about 1–3k input tokens, zero output, under a cent per judgment. | `learn/src/judge.rs` | 2befbc3 |
| Self-healing routes (see Area 10). | `client.rs` | b7c0834 |
| Challenge solver. The learn step is proven (decoded vocabulary, config extraction, debugger recipe). `Bypass::Clicked` works. `Bypass::Computed` is not complete ("plugs in once the cipher pairs land"). | `learn/src/solver.rs`, `assets/solver-env.js`, `cdp_scope_dump.py`, `challenge-solver-plan.md` | d3995ad / 30151f8 |
| Paid-solver backend for Turnstile (CapSolver), as a `Mint` implementation. | `learn/src/mint.rs SolverMint` | 7271c1b |
| Chrome-shaped transport: wreq Chrome profile, BoringSSL ClientHello patch for the two missing extensions 0x12e0 and 0xca34. | `learn/src/http.rs ChromeFetch`, `assets/chrome-clienthello/`, `scripts/apply-tls-patch.sh` | 998c18f |
| Fork policy refuses Obscura engine, remote browser providers, `launch.mutate` plugins and `human` input mode. | `unbrowse-browser/cli/src/unbrowse_policy.rs`, FORK.md | 4384086 |
| Agent skill `unbrowse-map` (two sightings, then `route_probe` for a verdict). | `skills/unbrowse-map/SKILL.md` | 1bc830b |
| `route_probe` diagnostic: flags `--target --input --browser --browser-step --jar`. | `learn/src/bin/route_probe.rs` | f5e5732 |

**Measured results in core** (commit messages, 2026-10-20):
- 11 of 11 sites answered browserless: b588665.
- Carousell cost: first call 12.4 s, second call 1.3 s, third call 0.4 s: 0e4acfe.
- Skyscanner went from 405 to 200 with the TLS patch: 998c18f.
- Uniqlo went from 403 to 200 via UA negotiation: 2bfe826.
- Warm Carousell SSR route 2.4 s versus 67 s cold heal: be8cd1c.
- Whether the results are reproducible is unverified. The captures are gitignored (`captures/`, `*.har`, `*.jsonl`).

### Docs only
- Node-offloaded indexing on people's machines: `docs/plans/node-offload.md` (2026-10-12, plan). Only `node-protocol.ts` (the signed node handshake, a088588) and the runner pool plumbing exist.
- Browser extension relay (see Area 3).
- web4 protocol core: library-only, see Area 9.

---

## 4. Area 3: browserless replay

### Hosted

| Feature | Path and name | Commit |
|---|---|---|
| Replay as one HTTP call, mid-chain inputs and choices surfaced as requirements, same state resumes. | `learn/replay.ts` | 9e194da |
| Chrome-fingerprint transport after one challenge; fallback chain: own headful browser, then fingerprinted HTTP. Results labelled `via: "rendered"` with `renderedBy`. | `learn/replay.ts` (`RENDER_FALLBACK` set), `fallback/render.ts` | 9e194da / b99d855 |
| Render fallback bound: 45 s (`renderFallbackTimeoutMs`). | `learn/replay.ts` | – |
| Bootstrap browser lends cookies/token headers, then the chain continues over HTTP. | `learn/replay.ts` | – |
| Per-origin adaptive pacing (AIMD), honours Retry-After and RateLimit headers; a 429 stops the run as `rate_limited` with `retryAt`. | `learn/ratelimit.ts` | 30f9ae3 |
| Run deadline: default 60 s, 5–300 s via header `x-unbrowse-deadline-ms`, `run_timeout`. | `run-deadline.ts` | ece2627 |
| Client egress, run from the caller's own IP: `egress: "client"`, `/api/v1/egress/:id`. | `client-egress.ts` | 70340ee |
| Residential proxy with sticky IP per workspace and site. | `egress.ts` | 4786519 |
| Browser relay: the person's own browser carries requests; `/__relay/connect`, off unless `UNBROWSE_RELAY=1`. | `relay.ts`, `deploy/cloudflare/relay-core.js`, `integrations/browser-extension` | 3b11daf / 8c14781 |
| Page primitives: `unbrowse_scrape` (Readability plus Turndown, PDF and docx), `unbrowse_map`, `POST /api/v1/scrape`, 45 s fail-fast deadline (G103). | `fallback/scrape.ts`, `fallback/document.ts` | a66e96e |
| Large-result projection and `select` paths. | `projection.ts`, `select.ts` | bb52640 |
| Idempotency keys and `outcome_unknown`. | `send-state.ts` ("never send a write twice") | 4786519 |

### unbrowse-core
- `RouteClient.call()`: plain HTTP first, a walled step (403) re-run in the browser and cached for the run, session store per host. `unbrowse-node/crates/learn/src/client.rs` (7271c1b).
- `replay_http` / `replay_reseeded`: clean re-run in a fresh session with shape check. `replay.rs` (79c0f71).
- `Site::fetch(url)`: walk, then browserless, then walk-response fallback, with a persistent jar `~/.unbrowse/jars/<host>.json`. `site.rs`, `examples/unbrowse.rs` (6cd726f / 7271c1b).
- Tests: `crates/learn/tests/learn_shop.rs`, `replay_shop.rs` (b7c0834).

### Docs only
- Relay mode: `docs/plans/browser-extension-relay.md` is a 2026-10-05 proposal. Code exists, but GATES G120–G124 are unchecked and the relay is off by default.
- Windows app-bound cookie encryption blocking `unbrowse cookies sync` is described in the plan only.

---

## 5. Area 4: tool surfaces

### MCP tools (`origin/master`, `src/lib/unbrowse/mcp.ts`, 6f62957; tool names use `_`)
- **Core:** `unbrowse_discover`, `unbrowse_run`, `unbrowse_inspect`, `unbrowse_resume`, `unbrowse_cancel`, `unbrowse_scrape`, `unbrowse_map`, `unbrowse_sites`, `unbrowse_usage`, `unbrowse_credits`, `unbrowse_forget`, `unbrowse_learn`, `unbrowse_index`, `unbrowse_index_status`, `unbrowse_connect`, `unbrowse_import_mcps`.
- **Cloud browser:** `unbrowse_browse_open`, `unbrowse_browse_snapshot`, `unbrowse_browse_act`, `unbrowse_browse_finish`, `unbrowse_browse_close`.
- **Credentials:** `unbrowse_credentials_list`, `unbrowse_credentials_request`, `unbrowse_credentials_status`.
- **Session replay:** `unbrowse_replay_list`, `unbrowse_replay_search`, `unbrowse_replay_get`, `unbrowse_replay_timeline`, `unbrowse_replay_ask`.
- **Dynamic:** `my__<site>__<op>`, `org__…`, `skill_…`, and `unbrowse.skill.*` when three or fewer match.
- **Also in the stale checkout, not in the `origin/master` name list:** `unbrowse.canvas.read/put/rows`, with a live canvas at `/app/canvas`. I did not verify that canvas survived on `origin/master`.
- **Chat and ChatGPT:** `unbrowse_answer` (website chat), ChatGPT/MCP-App result card, and the `search`/`fetch` pair for ChatGPT deep research: `chatgpt-app.ts` (0fec72b).
- **Memory:** bare `memory_*` tools (`memory_create_entity`, `memory_get_graph`, `memory_write_doc` and others) in `deploy/memory` (c52daf0), console `/app/memory`.
- **Dotted names:** the checkout's docs use `unbrowse.run`. The `origin/master` code names are underscore. `unbrowse mcp` rewrites them for strict hosts (npm `cli.md`).
- **MCP URLs:** `/mcp`, `/api/mcp`, `/mcp/<scope>`, `/api/v1/sites/<host>/mcp`. Per-site tools: `run_task`, `browse_*`, `run_status`, `run_answer`.
- **Annotations and schemas:** `mcp-annotations.test.ts` and the exported `skill/references/tools.json`. `tools/list_changed` is sent after a learn (G65).

### REST `/api/v1` (`src/lib/unbrowse/openapi.ts`, 2a8b52a)
- **Runs:** `/runs`, `/runs/{id}`, `/runs/{id}/events`, `/runs/{id}/responses`, `/runs/{id}/cancel`.
- **Pages and index:** `/scrape`, `/index`, `/index/{jobId}`.
- **Egress and local browse:** `/egress/{id}`, `/browse-local*`.
- **Discovery:** `/capabilities/search`, `/capabilities/{id}`, `/sites`, `/sites/{host}[/readiness|/official|/mcp|/skill.md|/openapi.json|/call/{tool}]`, `/marketplace`.
- **Queries:** `/queries*`, `/q/{id}`.
- **Connectors:** `/connectors*`.
- **Logins and vault:** `/logins`, `/logins/remove`, `/vault`, `/accounts/connections`, `/accounts/register`.
- **Learning:** `/learn`, `/learned[/{id}[/harness.yaml|/skill.md]]`, `/skills`.
- **Orgs:** `/org*`, `/connect/{requestId}`.
- **Replays:** `/replays*`.
- **Cookies and relay:** `/cookies`, `/cookies/{site}`, `/relay/status`, `/relay/revoke`.
- **Apps and scopes:** `/apps`, `/scopes*`, `/tools/{id}/{action}`, `/tools/triage*`.
- **Workspace and account:** `/workspace/sharing`, `/workspace/session-reuse`, `/usage`, `/me`, `/memory/requests`.
- **Not in the OpenAPI list but in `http.ts`:** `/chat`, `/t` (beacon), `/admin/*`, `/billing/stripe/webhook`, `/service/workspaces`, `/service/account-key`, `/auth/introspect`.
- **Also served:** `/openapi.json`, `/llms.txt`, `/docs/*.md`.

### input_required / resume protocol
- Statuses: `accepted, working, input_required, succeeded, failed, outcome_unknown, cancelled, expired`. Source: `types.ts RunStatus`.
- Requirement kinds: `data, choice, authentication, verification, approval, unsupported`. Each carries `revision`, `affectedAction`, `schema`, `options`, `sensitivity`, `interactionUrl`.
- Answers go to `POST /runs/:id/responses` with `expected_state_revision` and per-requirement `expected_revision`, `action` (`accept|decline|clear`), `values`, `idempotency_key`.
- MCP `unbrowse_resume {runId, answers:{field:value}}`.
- A run is `succeeded` only when the outcome is independently verified.
- Interactive, unattended and external_handler modes: `InteractionMode`.
- Sign-in elicitation: JSON-RPC `-32042` with a one-time save-login URL (`signin-elicitation.test.ts`).

### CLI (npm `unbrowse` v12.5.0, `origin/main`, fd62ac7c; `packages/cli/src/cli.ts`)
- **Account:** `login [--key|--device|--account]`, `accounts [use]`, `logout`, `whoami`, `usage`, `mcp [add]`.
- **Runs:** `discover`, `run`, `inspect`, `resume`, `cancel`, `scrape`, `index [status]`, `learn`, `learned`.
- **Logins and cookies:** `logins [remove]`, `cookies list|sync|watch|daemon start|status|stop`, `mcps [import]`.
- **Registry:** `registry`, `site`, `openapi`, `call <host> <tool>`.
- **MCP-parity commands:** `map`, `sites`, `forget`, `connect`, `credits`, `browse open|snapshot|act|finish|close`, `credentials list|request|status`, `replay list|search|get|timeline|ask`, `tools`, `tool`.
- Exit codes: 0 ok, 1 error, 2 input required, 3 sign-in or login needed, 4 not verified.
- `tests/mcp-parity.test.ts` fails if an exported MCP tool has no command.
- Parity was done on `origin/main` (2026-10-16, v12.5.0). The checked-out CLI (v12.1.1) lacks all of this, and its skill text mentions `unbrowse replay …`, which that checkout does not have.
- The CLI's own docs do not mention the 53 intervening commits; the CLI is "run from your own IP by default".

### SDK and packaging
- `@unbrowse/sdk` (`packages/sdk/src/client.ts`, 219573de): `run`, `inspect`, `events`, `resume`, `answer`, `wait`, `cancel`, `runOnClient`, `egress*`, `importCookies`, `discover`, `capability`, `skills`, `learn`, `learned`, `harnessYaml`, `skillMd`, `scrape`, `index*`, `usage`, `me`, `logins.*`, `accounts.*`, `connectors.*`, `vault`, `sites`, `site`, `openapi`, `forSite`, `siteMcpUrl`.
- MCP Registry entry `io.github.unbrowse-ai/unbrowse` (`server.json`, stdio npm plus remote `https://unbrowse.ai/mcp`, fd62ac7c).
- Gemini CLI extension (`gemini-extension.json`).
- Host plugins (`plugins/*`, 5f3721f5 2026-10-18): Claude Code, Codex, Grok Build, Cursor, OpenClaw, Hermes, elizaOS, Dify, n8n, LangChain, LlamaIndex, Zed, Raycast. The Claude Code, Codex, Grok Build, OpenClaw, Hermes and Cursor plugins redirect the host's built-in browser to Unbrowse (PreToolUse deny hooks). Source: `plugins/README.md`.
- Tardigrade actor exposing learned capabilities as tools: `tardigrade/MODULE.md` (1eea767, G7 closed). Monid connector packaged, not upstreamed: `integrations/monid/unbrowse` (G24).

### unbrowse-core surfaces
- Fork CLI/MCP: `unbrowse-browser/cli/src/mcp.rs` (about 5.4k lines), an `agent_browser_*` tool family (the MCP server registered in this session shows these). It is upstream-derived, not the Unbrowse tool set.
- `route_probe`, `examples/unbrowse` (URL fetch).
- `skills/unbrowse-map/SKILL.md`.
- No HTTP API, no SDK, no `input_required` protocol.

### Docs only
- Claimed discrepancy: the skill and CLI docs on the stale checkout describe `unbrowse replay` and a `client.replays.*` SDK. Those exist only on `origin/main` for the CLI. I did not find `replays` in the `origin/main` SDK method list I read.
- A2A/ANP: not shipped (paper-vs-product).

---

## 6. Area 5: auth, credentials, sessions, privacy

### Sign-in and keys (hosted)
- Magic-link sign-in at the edge (Cloudflare Email Service); links are single-use, 15 min (`MAGIC_TTL_MS`), 5 per email / 20 per IP per 15 min; Turnstile on the link request: `deploy/cloudflare/auth.js` (7a03844), `turnstile.js`. No password. No Google or GitHub sign-in found in `auth.js`. Privy email and wallet sign-in are "planned" (drift ledger row 19).
- OAuth 2.1 with PKCE and dynamic client registration for MCP clients (`@cloudflare/workers-oauth-provider`), RFC 9728 metadata, device flow RFC 8628 (`/oauth/device_authorization`, `/device`), grants for `resource=…/api` versus `/mcp` (separate audiences): `auth.js`, `docs/rooms-connections.md`.
- Identity from edge only: HMAC-signed `x-unbrowse-user` header, the container never trusts cookies or tokens. The Worker strips a client-sent value.
- API keys `ub_live_…` / `ub_test_…` and grandfathered `ubr_…`: `auth.js API_KEY_RE`; console `/app/keys`.
- `POST /api/v1/service/workspaces` and `/service/account-key`: service keys mint one workspace per person of another product (G44).
- CLI stores credentials at `~/.config/unbrowse/cli.json` (0600), named accounts under `accounts/<name>/`: `packages/cli/src/auth.ts` (7c4db604).

### Cookie import (hosted + CLI)
- `POST /api/v1/cookies`, `engine.importSessionCookies`; values sealed and never returned. CLI reads local browser cookies (Chrome, Chromium, Arc, Brave, Edge, Opera, Vivaldi, Firefox, LibreWolf, Waterfox; macOS, Linux, Windows), `cookies sync|watch|daemon`: `packages/cli/src/cookies.ts` (e1a5c095), `cookie-daemon.ts`.
- Browser extension per-site cookie Sync, approval, deny-list: `integrations/browser-extension` (8c14781). Off by default.

### Credential vault (hosted)
- AES-256-GCM, per-workspace DEK wrapped by a scrypt KEK, record bound as AAD; single-use leases that expire within a minute; plaintext only through `redeem()`: `vault.ts` (c2bb03e).
- Password manager: login = username, email, password, optional 2FA seed. `autofill` and per-field `vault: "username|email|password|totp"`. Snapshots show `[from vault]`: `passwords/manager.ts` (f7d5753), `src/routes/app/vault.tsx` (4f23ca7).
- CSV import (Chrome, Bitwarden, 1Password, LastPass, Firefox, Apple, Dashlane): `passwords/csv.ts` (73f5719).
- Credential requests: `unbrowse_credentials_request` returns a one-time link `/app/vault-request/<id>`. Approval pages: `/app/vault-approve/<id>`.
- Sentinel: the single permission authority, allow/deny/ask, scopes `once/session/hour/day/always`, site-bound, with an audit log. `session_reuse` defaults to allow (opt-out), passwords default to ask: `sentinel.ts` (0fec72b), `/security` (0fec72b).
- Sign-in on replay: 401 or login wall triggers one browser sign-in from the vault, session cached and reused (G40/G43).
- Per-site state: `unbrowse_sites`; kept sessions active/expired/logged_out: `sites.ts`.
- Per-user partitioning: `store-partition.ts` (user docs in per-user Durable Objects); runner isolation (each workspace's Chromium under its own uid): `deploy/runner/isolation.mjs` (c52daf0).
- Orgs: org key plus `X-Unbrowse-End-User`; each end user in own workspace; one-time `/connect/<id>` links for users with no account: `orgs.ts` (ece2627), `docs/orgs.md`.

### Never stored or shown (code)
- Recorder redacts typed secrets from traces and evidence, including the vault-typed username: `worker/recorder.ts redactSecrets` (6f62957), G108.
- A learned capability never stores a captured token (G113): `learn/seal.ts`.
- Session literals scrubbed before public publish: `registry/scrub.ts`, `registry/secrets-scan.ts`.
- Chat redacts passwords typed in free text: `telemetry.ts redactFreeText`, `docs/operations/chat-redaction.md` (heuristic, "not a guarantee").
- Replay recordings: inputs masked, typed values stored as lengths only, vault and admin pages blocked, GPC honoured (G89).
- Local-browse results are never promoted to the public registry.

### What is stored (disclosed in code and `/security`)
- The hosted server can decrypt vault passwords and kept sessions ("It is not a zero-knowledge vault"): `src/routes/security.tsx` (0fec72b).
- The zero-knowledge Private vault was removed 2026-09-26: `AGENTS.project.md` vault row. The old docs (`logins-and-vault.md`, whitepaper `credential-sovereignty.md`) still describe it as "rolling out". Those are stale.

### 2FA and consent
- TOTP seeds are stored and filled. Emailed codes need a human once; the session is then kept.
- CAPTCHA/MFA: the skill says "Do not bypass CAPTCHA, MFA or human verification" (`skill/SKILL.md`, fa6d809), but the platform does solve CAPTCHAs when a 2Captcha key is set (`browse/captcha.ts`). Whether it is set in production is not in the repo.
- Consent prompts: `approval_required` plus a one-time link, then `unbrowse_credentials_status`: `/security` FAQ, `sentinel.ts`.

### Egress and proxy identity per user
- Sticky residential IP keyed by `sha256(workspace + site [+ country])`: `egress.ts stickySession` (4786519). Dead exits rotate; the native runner derives proxy credentials from its authenticated workspace and never accepts a proxy URL across the boundary: `egress-intent.ts` (0e1ae93). Anonymous reads go direct first: `docs/network-recovery.md` (d59d365).
- Client egress means the CLI's IP, by default. Relay means the person's own browser and IP.
- Eval: `docs/eval/egress-ab-*-latest.json` (9a9b7d8, 2026-10-01). Hard sites that got through, out of 40 (2026-09-29 runs): deck 35, deck-proxy 30, prod3 29, prod 25, codegraff 24, prod2 18.

### unbrowse-core
- `crates/core`: root key (secp256k1, Keccak-256 address; `identity.rs`, `keystore.rs` OS keychain, 4384086); card vault in the OS keystore, zeroized (`vault.rs`, 9067b9b); approval policy, $25 default threshold for payments (`approval.rs`, 4384086). The Tauri window receives only the public address (`app/src/main.rs`).
- Sessions and jars stay on the machine (`~/.unbrowse/jars/<host>.json`; captures gitignored).
- Not wired to any run path: nothing in `crates/learn` calls the vault or the approval policy.

### Docs only
- Node design: "sessions, cookies and credentials never leave the user's machine". The ledger says to say it only about the node, not the hosted product (drift ledger row 14).

---

## 7. Area 6: registry, publishing, signing, versioning

### In code
- Public registry: `public.<host>.<goal>`, sharded one doc per capability plus hashed index shards, lazy-loaded: `registry/registry.ts` (028fa04).
- Publish gate: read-only, secretless, one-input lookups only. A scrubbed copy must answer two probe words plus one unseen word, fail a nonsense query, with no cookies. Adult and piracy sites excluded (G117): `registry/scrub.ts`, `registry/content-policy.ts` (a892b44), `data/registry-blocklist.json`.
- Auto-share of learned routes: default on for free workspaces (opt-out); paid workspaces private by default (G104). `engine.ts sharingState`, `maybePromote`, `POST /api/v1/workspace/sharing`, `tool-admin.ts`.
- Tool health: a periodic check quarantines broken public tools after 3 failures (G106): `registry/revalidate.ts`.
- Versioning: harness `unbrowse/v1alpha1`, per-package-digest lifecycle, `toolVersion`/`newerFirst`, `minVersion` in search; per-build compatibility ledger: `learn/compat.ts` (34810e0), `types.ts`.
- Per-site OpenAPI 3.1 (validated against the official schema, G107) and a `/call/<tool>` contract: `registry/tools.ts`, `registry/site-api.ts` (cbb27fa), `http.ts`.
- Site packs for publishing: `GET /api/v1/sites/<app>/skill.md|server.json`, and the `github.com/unbrowse-ai/sites` pipeline (external): `registry/site-pack.ts` (0fec72b). Agent skills archive with sha256 digest: `agent-skills.ts`.
- External listings: MCP Registry (`server.json`), Dify, n8n, LangChain, LlamaIndex, Zed, Raycast, ClawHub, Cursor (`plugins/README.md`).
- Signing, hosted: Web Bot Auth key directory (`webbotauth.ts`); signed identity header; Stripe webhook HMAC (`billing/stripe.ts verifyWebhook`); node handshake via Ed25519-signed query params (`node-protocol.ts`).

### web4 protocol core (in code, library-only)
- DSSE envelopes over RFC 8785 canonical JSON, RFC 6962 Merkle log with C2SP checkpoints, two-operator publish, signed snapshots, leases, committee verification, fault slashing, bounties and receipts: `src/lib/unbrowse/web4/*` (56c4a52, 2026-10-12). Gates G0–G14 are `[x]`; G15–G16 are `[ ]` (docs/web4/GATES.md).
- `src/lib/unbrowse/web4/MODULE.md` says the coordinator, delegate, committee, payout and meter modules are "still library-only". Only `bounty.ts` and `lease.ts` drive the (flagged-off) index queue.

### Docs only
- Signed registry, validator markets, TEE attestation, E2B sandbox validation, signed feedback: "Not shipped" (`docs/whitepaper/paper-vs-product.md`, `origin/main`).
- Signed-in and state-changing route sharing: decided 2026-10-15, hosted registry excludes them today (drift ledger rows 15, O7).

---

## 8. Area 7: verification, quality checks and evals

### Runtime checks (in code)
- A run is `succeeded` only when the outcome is independently verified: `learn/verify.ts` (12fad75). HTTP 200 is not success.
- Learn-time probes: `query_ignored`, typed value unused (`typed_input_unused`), pinned inputs: `learn/verify.ts`, `registry/pinned.ts` (G99).
- Publish gate and revalidation with a fresh word (see Area 6): `registry/registry.ts`, `registry/revalidate.ts` (028fa04).
- Own-tool checks: `engine.ts checkOwnTools` (G106).
- Egress probes check content, not connectivity ("a 200 block page is not a working route"): `egress-probe.ts` (dd51623).
- unbrowse-core: `replay_http` demands the recorded shape and refuses unconfirmed or page-computed values (`replay.rs`, 79c0f71).

### Measured results (committed artifacts)

| Evaluation | Result | Path and date |
|---|---|---|
| Lean eval, 5 hypotheses on the demo site plus Wikipedia | 5/5 validated; median warm 1,974 ms vs median browse 36,723 ms (5.4%) | `docs/eval/latest.json`, 2026-09-24, 1eea767; summary in `origin/main` `docs/whitepaper/evaluation.md` |
| Real LLM agent (Claude Code headless, Sonnet) | 4/4 validated; 3/3 warm bookings with 0 browser opens | `docs/eval/agent-latest.json`, 2026-09-24 |
| 100 real sites, prod | warm_ok 42, warm_wrong 2, warm_failed 22, not_learned 21, cold_fail 7, no_search_box 5, blocked 1 | `docs/eval/sites100-prod-latest.json`, run 2026-09-23 |
| 100 real sites, local | warm_ok 44, warm_wrong 5, warm_failed 21, not_learned 20, cold_fail 2, no_search_box 5, blocked 1, unreachable 2 | `docs/eval/sites100-local-latest.json`, 2026-09-23 |
| Tranco top-10k crawl | 57 newly published, 195 already published; 3,705 homepage errors, 3,513 no search found | `docs/eval/registry-crawl-latest.json`, 2026-09-25 |
| Registry sample, 200 published tools | 166 ok (83%), 0 false successes, 19 failed, 15 no fresh input; bar of 85% not met | `docs/eval/registry-sample-latest.json`, 2026-09-26, 1e7b40a |
| Benchmark harness baseline, 269 cold runs | 71% pass rate (includes 51 `pass_unverified` and 23 `gate_ok`), 0 false_success, p50 135.6 s, p95 600 s, LLM cost $67.93 | `docs/qa/benchmark-harness/results/baseline-2026-09-27_report.md`, d2aefe5, 2026-10-02 |

- Gates that need running to prove: G21 (sites100), G33 (registry crawl bar), G58 (Singapore top-10k). The ledger shows G26 onward as open, so the crawl-quality claims are not closed in the ledger.
- Paper numbers are not re-run against the current service: 3.6x mean and 5.4x median speedup, 94 domains (arXiv:2604.00694), `origin/main` `docs/whitepaper/evaluation.md`. The drift ledger says only "3.6× faster on mean (5.4× median), 950 vs 3,404 ms, n=94" and "889 vs 181,256 tokens (n=70)" are sourced.
- `unbrowse-core` sweeps: see Area 2, from commit messages only.
- `unbrowse-browser/evals/` and `benchmarks/` are upstream agent-browser material; I did not review them.

---

## 9. Area 8: pricing, payments, billing

### Hosted, in code
- Meter: verified successes only; failed, refused, challenged, `input_required` and policy denials cost nothing; each billed once per run id: `engine.ts recordUsage`, `chargeCall` (763ea01), G23.
- Free allowance: 500 verified calls per month (`src/routes/pricing.tsx`, b990556: "Free while we're in beta"; "After the beta: $10 per 10,000"). Credits: 1 credit = $0.001.
- Quota: `UNBROWSE_MONTHLY_CALLS`, 402 `quota_exceeded` before any upstream request.
- Two credit buckets (free monthly first, then paid). 402 with top-up link when both are empty (G66).
- Stripe Checkout packs: `p10` $10 / 10,000 credits, `p50` $50 / 50,000, `p200` $200 / 200,000. Credits granted only by a signature-verified `checkout.session.completed` webhook (`POST /api/v1/billing/stripe/webhook`, 5-minute tolerance), whose amount must match the pack table: `billing/stripe.ts` (a9336a1), `http.ts`, `/app/billing` (879b53d).
- Cards are OFF during the beta: `beta.ts` (604cf2a): `UNBROWSE_PAYMENTS=on` required. A user who runs out books a call with the owner (`EXTEND_URL`).
- Rendered runs add the renderer's cost as passthrough: G22/G23.
- Org billing: the org pays for all end users (free allowance then credits, never per end user): `orgs.ts` (ece2627), G77. Credits and `unbrowse_credits` MCP tool.
- Admin: `POST /api/v1/admin/credits`, `/admin/costs`, `investor.ts` revenue. Affiliates: 20% for 12 months by default (`AFFILIATE_RATE=0.2`, `AFFILIATE_MONTHS=12`, 30-day hold), with D1 tables and admin payout marking: `deploy/cloudflare/affiliates.js` (1fc78db), `/app/partner`.
- Ad-spend join and lifecycle emails: `spend.js`, `lifecycle.js`, `conversions.js` (Meta, Google, X, LinkedIn server-side conversions).

### Removed
- x402 and USDC: removed from `unbrowse6` on 2026-09-26 (a9336a1, "crypto payments move to a separate company"). G48: an anonymous `POST /api/v1/runs` answers 401, not 402. The only mention left is `admin.test.ts` asserting there is no x402 section. The npm `origin/main` docs also say x402 was removed (7c4db604). The checkout's `docs/api.md` and the whitepaper pages on that stale checkout still advertise x402 on Base at $0.001; those are stale.
- `integrations/monid/unbrowse` (1eea767, G24): "$0.001 per verified call matching $10/10k", packaged, not upstreamed.

### unbrowse-core: settlement contract (in code, testnet-targeted, undeployed)
- `unbrowse-settlement/src/Settlement.sol` + `src/lib/Split.sol` (4c27f14, 2026-10-24): payers deposit UNB credits; agents sign EIP-712 running vouchers; poster redeems per epoch and posts Merkle roots; council `approveEpoch`; challenge window; disputes with bonds; 7-day timelock.
- Split: 60% contributor (55% when a skill was chosen), 30% website escrow per domain (`claimEscrow` after owner binding), 5% of the 60% to the skill author, 5% buy-and-burn (`burnEpoch` to 0x…dEaD), 5% platform. Contributor claims: 25% at once, 75% vested linearly over 90 days, with clawback of unvested.
- Tests: 45 + 2 test functions; commit message reports 47 passed, 0 failed. Deploy script targets `arc_testnet`.
- README "Not built yet": USDC→UNB deposits, voucher pro-rating, a poster-liveness fallback, per-root escrow solvency, Phase 2 verifier stake.
- Status: decided 2026-10-24, after the 2026-10-22 ledger that listed the split as OPEN (O2: 60/30/10 vs 55/30/5/10 and others). No hosted code reads it.

### Docs only
- Token (UNB): 1B fixed supply, 50/30/10/10 allocation, USDC-now-UNB-later, 60/30/10 fee split, per-contributor route prices, floor $0.000001. All are design decisions in the drift ledger. Open items O1–O11 include token launch Fri 23 Oct (go/hold), one public price, settlement currency.
- The `web4/types.ts PARAMS` fee of $0.01 split site $0.005 / indexer $0.004 / platform $0.001 is library defaults and conflicts with the later decisions.

---

## 10. Area 9: contributor rewards and site-owner claim/opt-out

### In code
- Hosted: no contributor payouts. "Auto-shared routes carry no payout" (`docs/whitepaper/paper-vs-product.md`, `origin/main`). The only "earn" mechanism is the affiliate cut on referred purchases (Area 8).
- Index queue bounties are points (1 per US cent of `bountyValue`), "Nothing here moves money": `index-queue/MODULE.md`. Flagged off.
- web4 library: per-domain site escrow, claim by DNS TXT `_unbrowse.<domain>` or `/.well-known/unbrowse-site`, `; opt-out` suffix, bounty vesting and clawback, payout Merkle roots: `web4/meter.ts`, `payout.ts`, `bounty.ts` (56c4a52). G8–G10 `[x]` in `docs/web4/GATES.md`; not wired to any run path.
- Site-owner opt-out checks in the domain vetting step (`DOMAIN_VETTING=1`, off by default): `index-queue/vet.ts`, `deploy/cloudflare/domain-vetting.js`.
- Site-owner controls live today:
  - `/.well-known/unbrowse.json` manifest (OpenAPI/MCP/GraphQL/sitemap hints and `exclude` path prefixes): `registry/native.ts` (bf08ba6).
  - robots.txt honoured by the crawl (`robots_disallowed`): `registry/robots.ts`.
  - `GET /api/v1/sites/<host>/readiness` score.
  - Content policy blocks.
- Contract: contributor and skill-author claims with vesting; `claimEscrow` for website owners; `claimNetwork` for the platform (core `Settlement.sol`, 4c27f14). Off-chain epoch job is described, not built.

### Docs only
- Hosted claim-your-domain UI, contributor dashboard and payouts: none in `src/routes` (checked the route list). Eden "mapper share on paid calls, USDC now, UNB later" is a 2026-10-22 decision, not code.

---

## 11. Area 10: drift detection, relearning, maintenance

### Hosted, in code
- HTML where JSON was learned fails as `schema_or_auth_drift`; render fallback for `requires_browser`, `challenge_budget_exhausted`, `schema_or_auth_drift`, `session_or_permission`, `auth_expired`: `learn/replay.ts` (9e194da).
- Version-aware compatibility ledger: failures recorded per build digest and scope (session_expired, rate_limited, binding_mismatch, runtime_regression, challenge…); a broken op excludes its downstream paths; re-eligible after revalidation: `learn/compat.ts` (34810e0).
- Session health: weighted refusal score retires a dead cached session before the next run: `learn/session-health.ts` (30f9ae3).
- Revalidation cron: `POST /api/v1/admin/indexer/revalidate`; quarantine after 3 consecutive failures (2 if the site answered, 8 on our side), auto-restore, 14-day retire, egress-outage breaker, `tool_quarantined` on call: `registry/revalidate.ts` (028fa04), G106.
- Ops: CI failures and failed customer runs reported to GitHub issues, agent sessions repair, CI never writes patches: `deploy/ops/README.md`, `scripts/ops/run-failures.mjs`. The older hourly auto-fix timer is retired.
- Event-loop watchdog kills a wedged slot after 45 s: `watchdog.ts` (5d76c13). Serving slots (live plus warm spare): `deploy/cloudflare/serving.js` (ffa9a18). Incident: `docs/incidents/2026-09-27-both-slots-down.md`.
- Egress recovery for a session whose site stops answering: `watchEgress`/`recoverEgress` in `browse/service.ts` (6f62957).

### unbrowse-core
- Heal-and-retry: on drift `RouteClient` re-walks the root, recomputes the chain from the fresh sighting, retries once, persists the healed graph as `{host}.graph.json`. Proven on Carousell's SSR move (49 listings; cold heal 67 s once, then 2.4 s): `client.rs with_root()`, commits b7c0834, be8cd1c.
- `Source`/stale detection: `ReplayError::is_stale()` in `replay.rs`.

### Docs only
- Periodic re-verification is "Shipped, check open" in `origin/main` whitepaper pages; the registry reliability bar is not met (83% vs 85%, Area 7).

---

## 12. Area 11: privacy, security, redaction, observability, admin, rate limits

### In code
- **Redaction.** See Area 5 "Never stored". Added: SSRF refusal of private and loopback destinations (`UNBROWSE_ALLOW_PRIVATE_BROWSE`, G20); `ChatGPT` card builds nodes with `textContent` and loads nothing from the network; pages are labelled untrusted site data (`/security`).
- **Telemetry.** Counters (60 days) plus an event log (90 days, per-day chunked docs); admin overview: `telemetry.ts` (a088588), `admin.ts` (e04cac5), `investor.ts` (e58758c), `journey.ts`. Values are counts, masked ids and truncated text (`telemetry.ts` header). Client attribution on runs (074af29, in the checkout).
- **Admin.** `/app/admin` (d852a7b) for `@unbrowse.ai` sign-ins or the operator token: Investors tab (DAU/WAU/MAU, retention, speed, tokens saved, revenue), runs, chat, funnel, users, registry, errors, system, Costs, Growth, Pipeline (CI/CD, rollback via `rollback.yml`). Endpoints: `/api/v1/admin/overview|journey|funnel|infra|costs|tool-calls|memory|registry`.
- **Edge analytics.** First-party visitor id, attribution, funnel (`tracking.js` d852a7b), ad conversions, session replay (rrweb, opt-out via `ub_replay=0`, `ub_ads=0` or GPC).
- **Trace.** One trace id per native call with per-hop timing: `trace-context.ts` (49fc560).
- **Rate limits.**
  - Sign-in link: 5 per email and 20 per IP per 15 minutes, 429 `rate_limited` (`auth.js`).
  - Replay pacing per origin (AIMD, `UNBROWSE_RATE_WAIT_BUDGET_MS`=8 s).
  - Free index jobs: 5 per day (`UNBROWSE_INDEX_PER_DAY`).
  - Landing chat: 3 site-learns per day per visitor; 2-minute turn; 24 tool calls; `docs/customer-outcomes.md`.
  - Cloud browser cap: `UNBROWSE_MAX_BROWSERS`; a full box queues 30 s, then 503 `browser_capacity`.
  - Monthly quota 402.
  - A general per-key API rate limit: I did not find one.
- **Not billed:** policy denials.
- **Deploy security.** No laptop production deploys: `AGENTS.project.md` ("Earlier standing approval for automatic releases is revoked"; `deploy.yml` then separate `promote.yml`). Note `AGENTS.md` still says "standing owner approval to ship"; the two conflict.
- Security contact: `security@unbrowse.ai` (`/security`). npm client: sends no telemetry, stores one file (`docs/open-source.md`, e21b6006); `SECURITY.md` in `/home/deck/work/unbrowse`.

### unbrowse-core
- Gitignore keeps walks, HARs, jars and local secrets out of git (`.gitignore`, 6004888). Typed secrets marked in capture. The node's UA is `unbrowse-node/0.1.0`: "the client identifies itself". No telemetry code found.

---

## 13. Doc versus code conflicts to resolve before the PRD

1. **x402 / USDC per-call:** removed from hosted code 2026-09-26 (a9336a1; G48). The stale checkout's `docs/api.md`, `docs/whitepaper/*` and the old npm docs still advertise it. Do not list it as shipped.
2. **Fee split.** Four different splits appear. `unbrowse-settlement/src/lib/Split.sol` 60/30/5/5 (4c27f14, 2026-10-24) is the newest, after the drift ledger's 2026-10-22 "60/30/10 or 55/30/5/10 is OPEN". The `web4/types.ts PARAMS` fee is a fourth.
3. **Zero-knowledge Private vault:** removed 2026-09-26; still described as "rolling out" in `docs/logins-and-vault.md` and the whitepaper.
4. **Gate ledger:** G26+ unchecked despite code. Use "in code, gate open", not "not shipped". The stale-checkout `GATES.md` and `origin/master` `GATES.md` show the same G0–G25 closure.
5. **CAPTCHA:** the skill forbids bypassing it, while `browse/captcha.ts` solves it with 2Captcha when keyed. The `unbrowse-map` skill in core says the client ships "no stealth, no fingerprint spoofing, no captcha solving", while core has `fingerprint-noise.js`, `solver-env.js` and `SolverMint`, which uses a paid solver.
6. **Deploy approval:** `AGENTS.md` says standing approval; `AGENTS.project.md` says it is revoked and deploys need an explicit request.
7. **Repo state:** the two checkouts are far behind their remotes (Section 0). Any count (tool counts, CLI commands) taken from the working tree undercounts.
8. **`unbrowse-core` is not the hosted product's engine.** The hosted product is TypeScript on Cloudflare Workers (Workers-only runtime since 2026-10-10, `AGENTS.project.md`). The Rust node has no registry, API or billing hookup.
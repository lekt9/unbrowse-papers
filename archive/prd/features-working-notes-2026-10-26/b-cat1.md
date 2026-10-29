## 3. Feature catalogue

Each feature has an ID, a status tag, a source, a plain description, and user stories with acceptance criteria. Story IDs are unique across the document (`S-<area>-n`). Where a feature is DECIDED but not built, the acceptance criteria are the build target.

### 3.1 Discovery and search

#### F-DISC-01 Search is free — `DECIDED`
Source: SPEC §5.1 (owner, 16 Oct 2026), reaffirmed SPEC-PR2 §34.1 #5 (24 Oct); D51 §4 step 2.
Finding routes and skills (semantic search, ranking, candidate lists, descriptions) costs nothing on the network. Index nodes are optional; any node can build its own index.

- **S-DISC-1.** As an agent developer, I want search to cost nothing, so that my agent can look for a route on every task without budgeting for misses.
  - Given a funded or unfunded node, when its agent searches for an intent, then candidates are returned and no voucher line is created.
  - Given a search with no candidates, when the agent falls back to the browser, then the search itself is still not charged.

#### F-DISC-02 Rank candidates on reputation, price and speed; stake never ranks — `DECIDED`
Source: SPEC §27.1 step 2 (20 Oct), §30.2 (21 Oct); Draft 51 fix 5, Lewis 26 Oct (MEM 9d959a623f0c): the 14-epoch demotion rule is removed, "stake never affects a pick".
After fit to the task, the client ranks candidate entries on reputation (ratings bound to paid receipts, weighted by the payer's record), price and speed. No rule reads stake, bonds or pledges when ranking or picking.

- **S-DISC-2.** As an agent, I want the best working entry picked for me, so that my call succeeds first time.
  - Given three entries for one intent, when the client ranks them, then the order depends only on fit, reputation, price, speed and the newcomer rule (F-DISC-03).
  - Given two otherwise equal entries where one's owner has locked far more UNB, when ranked, then they rank equal.
- **S-DISC-3.** As a contributor, I want capital not to outrank quality, so that a better route I publish can win against a richer rival.
  - Given my entry has a higher reputation than a heavily staked rival, when an agent searches, then my entry is the default pick.

#### F-DISC-03 Newcomer picks go only to gaps — `DECIDED` (share value not final, NF-24)
Source: Draft 51 fix 5 (Lewis 26 Oct), D51 Annex B "Exploration only on gaps".
A small share of picks goes to entries without a record, but only for intents with no passing entry in the last epoch. This stops copies earning a record on intents that already work.

- **S-DISC-4.** As a new contributor, I want my entry tried on intents nobody serves, so that I can earn a first record.
  - Given an intent with no passed receipt line in the last epoch, when an agent searches, then entries without a record are eligible for picks.
  - Given an intent that already has a passing entry, when an agent searches, then no exploration pick goes to a record-less entry.

#### F-DISC-04 Embeddings recomputed locally, never stored — `DECIDED`
Source: SPEC §25.3 (19 Oct); D51 Annex C "Standing decisions": "embeddings are recomputed, never stored".
A pinned open model computes embeddings; any node recomputes them from the public listings.

- **S-DISC-5.** As a node operator, I want to build my own search index from public listings, so that I don't depend on anyone's index server.
  - Given a node with the public listings, when it builds its index, then it computes embeddings with the pinned model and downloads none.

#### F-DISC-05 Local route cache and domain skill cache — `SHIPPED (built)`
Source: U34 `src/orchestrator/index.ts` (`persistRouteCache`, `buildResolveCacheKey`, commit `a6a5eae`; `persistDomainCache`, `1aa8361`); cache scoped per client by header `x-unbrowse-client-id` (`src/api/routes.ts:144`, `a058f18`).
The node keeps learned routes on disk and reuses a domain's skill for a different intent on the same domain. Measured cached resolve: 39–206 ms MCP medians (U34 `.harness/shaw-testpass.md`, 26 Oct).

- **S-DISC-6.** As an agent, I want a second request for the same thing to skip learning, so that it answers in milliseconds.
  - Given a route learned for intent I on URL U, when the same client asks I on U again, then the node answers from `route-cache.json` without opening a browser.
  - Given client A learned a route, when client B (different `x-unbrowse-client-id`) asks, then B does not see A's cached entry.

#### F-DISC-06 Deterministic intent matching and slot filling, no model needed — `SHIPPED (built)`
Source: U34 `src/intent-match.ts`, `rankEndpoints` (`src/execution/index.ts:2482`, `e355c5a`); `src/orchestrator/slot-fill.ts` (`2a5e0d7`). Judge harness 19/19 including "params from words" (U34 `.harness/judge-report.md`, 25 Oct).
The node picks an endpoint and fills path, query and body parameters from the plain-language request without calling a language model.

- **S-DISC-7.** As an agent developer, I want parameter filling without an LLM key, so that the node works offline and costs nothing per call.
  - Given "weather in Bedok" against a learned weather route, when resolved with no model key set, then the location parameter is filled from the words.

#### F-DISC-07 Decision models behind one interface, rule first, local first — `DECIDED`; hosted measurements `SHIPPED (live)`
Source: PRD FR-27b; README §7. Measured on the hosted service: input filling 16/16, tool choice 10/10, about 0.4 s per browser decision.
Judgments (route choice, input filling, next browser action, done or stuck, duplicate, block page) go through one System One interface: an exact rule first, a local Jev-family model if installed, a hosted endpoint otherwise, one batched request per state. The protocol never requires a model.

- **S-DISC-8.** As a node operator, I want judgments to run on my device when a local model is installed, so that nothing leaves my machine.
  - Given a local Jev-family model is installed, when the node needs a judgment, then it asks the local model and makes no network call for it.
  - Given no model is available, when a judgment is needed, then the node falls back to rules and still completes.

#### F-DISC-08 Hosted public registry and per-site lookup — `SHIPPED (live)`
Source: README §20 ("Live today: intent → route → execute over the hosted registry"); 641 sites on 26 Oct (D51 abstract); CLI `registry` and `site` commands (CLI `189f1712`); landing page fetches `https://unbrowse.ai/api/v1/sites` (LAND `Home.tsx` `useRegistry`). Optional read-only hint from the local node: U34 `src/registry-lookup.ts` (`UNBROWSE_REGISTRY_LOOKUP=1`, default off, `efa4c81`).
The hosted service publishes which sites it knows and what tools each has.

- **S-DISC-9.** As an agent developer, I want to check whether Unbrowse already knows a site, so that I know whether the first call will be fast.
  - Given a domain in the registry, when I run `unbrowse site <domain>`, then I see its tools and inputs.
  - Given a domain not in the registry, when I ask, then I am told it will be learned on first use.

### 3.2 Route learning

#### F-LEARN-01 Learn from the browser the agent already drives (index as you work) — `DECIDED`; capture `SHIPPED (built)`
Source: SPEC §1 ("one way to map: index as you work", 16 Oct), §8.3 (17 Oct), §12 passive indexing; PRD US-005; D51 §3. Code: U34 `src/capture/index.ts` (`captureSession34`), `src/kuri/client.ts` (`harStart`, `harStop`, `holdInitScript`) (`6053014`, `e355c5a`); CORE `unbrowse-node/crates/learn` with the `unbrowse-browser` capture sidecar (README "Reference implementation").
Every first-party request the node's browser makes, from the owner's browsing or the agent's work, is a candidate route. There are no separate "indexing jobs" or repair roles.

- **S-LEARN-1.** As a contributor, I want my node to learn routes from pages my agent visits, so that ordinary work builds the map and earns.
  - Given "map while browsing" is on, when my agent loads a page that calls `/api/search`, then a candidate route for it appears in the node's feed.
  - Given I exclude a site, when my agent visits it, then no candidate is created for that site.
- **S-LEARN-2.** As a node owner, I want to pause mapping in one tap, so that private browsing stays private.
  - Given mapping is paused, when any page loads, then no request is recorded as a candidate.

#### F-LEARN-02 Scrub before publish — `DECIDED`; scrub `SHIPPED (built)`
Source: SPEC §12; PRD US-005, FR-9; README §7 rule 2. Code: U34 `src/reverse-engineer/index.ts:30-72` (sensitive-name header pattern, allow-list, credential-like query params) and session-value header scrub (`1a2a1d3`); demo scrub check "sensitive header names in manifest=0, vault values found in manifest=0" (U34 `scripts/contingency-demo.sh`, `c4c6c09`). CORE capture sidecar flags card, OTP and password fields as secret (README).
Before anything leaves the node: cookies, tokens and authorisation headers are removed; account values become parameters; concrete values become schema types; response bodies are discarded. A body containing a credential is rejected; publishing one is provable fraud.

- **S-LEARN-3.** As a contributor on a signed-in site, I want my session never to appear in what I publish, so that sharing a route never leaks my account.
  - Given a captured request carrying my session cookie and a header equal to a cookie value, when the route is compiled, then neither appears in the manifest.
  - Given a candidate that still contains a secret, when the scanner runs, then publishing is blocked and the field is named.

#### F-LEARN-03 Re-verify in a clean context before publishing — `DECIDED`
Source: SPEC §12; PRD US-005 AC; README §7 ("re-run in a clean context with an unseen input"; cookieless context, public hosts only, refuse private and loopback addresses, robots rules, per-site rate limits).
Publish gate candidate in code: AF `src/intent-judge.ts` (stage, judge first replay against the intent, publish or unstage; `5070390`, `57d9d64`) — `SHIPPED (built)` on the agent-fixes branch only.

- **S-LEARN-4.** As an agent, I want published routes to have been re-run once by someone else's context, so that I don't pay for a route that only worked with one person's state.
  - Given a candidate route, when the node re-runs it with an unseen input in a cookieless context and it fails, then it is not published.
  - Given a candidate targeting a private or loopback address, when re-verification starts, then it is refused.

#### F-LEARN-04 Dependency graph sliced from the goal request — `DECIDED`; graph `SHIPPED (built)`
Source: PRD §9, FR-22–FR-26, FR-29, FR-30, FR-32; US-020. Code: CORE `unbrowse-node/crates/learn` (capture → trace → graph with zero per-site code; values classified Constant / Derived / Minted / Computed / Input / Unconfirmed; README "Reference implementation").
Every varying field is traced to its source (an earlier response, a cookie, the user's input, a generated value, or page code). Only producers the goal needs are kept. Untraceable fields are marked opaque, and the route becomes browser-assisted, never silently wrong. Rolling response-header tokens are re-read after each step.

- **S-LEARN-5.** As a contributor, I want routes that depend on a CSRF token or session cookie to be learned as a chain, so that they work for the next caller.
  - Given a search call that needs a CSRF token from the page HTML and a cookie from the login response, when learned, then the route has both as derived values with their origins.
  - Given a field the learner cannot trace, when the route is published, then it is marked opaque and the route shows "browser-assisted".

#### F-LEARN-05 Recompute values the page builds (scripts, WebAssembly) in a sandbox — `DECIDED` (Phase 1, M2; not built)
Source: PRD US-020, FR-24–FR-26; PRD §9 ("tracing computations and recomputing them in a sandbox are new in the node").
A computed header is stored as a derivation that references the site's own script or WebAssembly module by URL and hash; the node fetches it, checks the hash, and runs it in a sandbox with no network and no storage. Route bodies stay data, never code.

- **S-LEARN-6.** As a contributor on a protected site, I want signed headers recomputed over plain HTTP, so that my route doesn't need a browser at call time.
  - Given a route whose `x-sensor` header is built by a WebAssembly export, when called, then the node runs the pinned module in the sandbox and the call goes over HTTP.
  - Given the site's module hash changes, when the route is next called, then it is marked stale within one call and re-learned.

#### F-LEARN-06 Bot walls: learn behind them in the node's own browser; challenge passing disclosed — `DECIDED` (SPEC §32, 24 Oct); `SHIPPED (built)`
Source: SPEC §12, §13 (17 Oct), §32 (24 Oct, supersedes "never solves CAPTCHAs"); PRD FR-27, FR-27a. Code: U34 Cloudflare challenge wait and `WALL_PAGE` detector for Cloudflare, PerimeterX, Incapsula, queue-it, AWS WAF and DataDome (`src/kuri/client.ts:652-679`, `src/capture/index.ts:664`, `4666ce8`); hybrid walk `UNBROWSE_CORE_WALK=walled` (default; Kuri first, core walks when it hits a wall; `4666ce8`, `9d4cdbd`); core challenge solver incl. paid solving service in CORE `crates/learn/src/{solver,mint}.rs` (`30151f8`, 20 Oct; not linked by the U34 bridge).
A protected site is learned in the owner's own browser; its route is marked "protected". The node keeps a persistent per-site profile. The reference implementation can pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Sites may treat both as circumventing their access controls; whether that is lawful is a question for counsel. A check the node cannot pass goes to the user.
Measured: core passed 11/11 sites browserless including stackoverflow, github, reddit, lazada, bbc and booking.com (AWS WAF), 7–13 s walks (CORE `b588665`, 20 Oct). U34's own engine fails carousell (Cloudflare, 0 routes); with core merged, 9/9 walled runs passed (carousell, zara) (U34 `.harness/shaw-testpass.md`, 26 Oct).

- **S-LEARN-7.** As an agent developer, I want routes on Cloudflare-protected sites, so that my agent isn't stuck at the wall.
  - Given carousell behind Cloudflare, when the node learns with the core engine available, then it returns at least one route that replays with the browser off.
  - Given the core binary is missing, when the same learn runs, then the node falls back to the 34 engine and reports the wall instead of a false success. (Today the preflight prints PASSED in this case: defect F3, `.harness/shaw-testpass.md`.)
- **S-LEARN-8.** As a site owner, I want the bot-challenge behaviour disclosed plainly, so that I can judge it.
  - Given any public paper or product page that describes protected sites, when published, then it carries the §32 disclosure wording unchanged.

#### F-LEARN-07 Typed learn failures with a next action — `SHIPPED (built)` on AF only
Source: AF `src/failures.ts` (`e66d637`, 26 Oct): `challenge_unsolved{vendor,tries}`, `site_unreachable`, `not_signed_in`, `intent_mismatch`, `no_data`.

- **S-LEARN-9.** As an agent, I want a failure to say why and what to do next, so that I don't retry blindly.
  - Given a site that requires sign-in, when learning fails for that reason, then the result is `not_signed_in` with the login action named.

#### F-LEARN-08 Duplicates credited to the first publisher — `DECIDED`
Source: SPEC §1 (16 Oct); PRD US-005; D51 §5. Priority now set by the earliest Merkle root holding the listing (F-REG-01).
An entry is named by the hash of its normalised body; an exact copy has the same hash and is credited to whoever published first.

- **S-LEARN-10.** As a contributor, I want copies of my entry not to steal my credit, so that publishing first is worth it.
  - Given my entry is in an earlier root, when someone publishes the same normalised body, then it shows "Duplicate · credited to its first publisher".

#### F-LEARN-09 Signed-in and state-changing routes are publishable, scrubbed and labelled — `DECIDED`
Source: PRD US-006, FR-10; README §7 ("only the scrubbed recipe leaves, and anyone calling it uses their own sign-in"). In the hosted service today, only read-only, secretless routes are auto-shared and logins and writes are never shared (CLI `docs/how-it-works.md`) — `SHIPPED (live)` as the stricter current rule.
A signed-in route is published with account identifiers as parameters; a route that changes state is labelled as a write, and callers' approval rules apply whenever it runs.

- **S-LEARN-11.** As a contributor, I want my LinkedIn route shared without my identity in it, so that others can call it with their own sign-in.
  - Given a signed-in route, when published, then its body contains no value from my session and every account identifier is a parameter.
  - Given a route that sends a message, when published, then it is labelled "write".

#### F-LEARN-10 Learn from HAR recordings — `SHIPPED (live)`
Source: CLI `learn a.har b.har` (`unbrowse-ai/unbrowse`, `docs/cli.md`).

- **S-LEARN-12.** As an agent developer, I want to feed HAR files I already have, so that I don't redo a browsing session.
  - Given two HAR files from a site, when I run `unbrowse learn a.har b.har`, then the routes they contain are learned.

### 3.3 Browserless replay

#### F-RUN-01 Replay a learned route over plain HTTP — `SHIPPED (built)`; hosted replay `SHIPPED (live)`
Source: U34 `src/execution/index.ts` (`executeSkill`, `executeEndpoint`, `:933`, `:1535`; `UNBROWSE_BROWSER=off` replay-only node; `e355c5a`); hosted intent → route → execute (README §20). Measured replay medians with the browser off: bsky 383 ms, jsdelivr 362 ms, deps.dev 98 ms, nominatim 67 ms, carousell 160 ms, zara 776 ms (U34 `.harness/shaw-testpass.md`, 26 Oct).

- **S-RUN-1.** As an agent, I want a known route answered without a browser, so that it takes milliseconds and no browser cost.
  - Given a learned route, when called with the browser switched off, then the node returns the site's JSON over HTTP.

#### F-RUN-02 Chrome-shaped transport with the walk's cookie jar — `SHIPPED (built)`
Source: U34 `src/core/engine.ts:156-186` (`engineFetch()`; all four replay fetch sites; native fetch only if the bridge errors; `e13973e`); core jar per site in `$UNBROWSE_CONFIG_DIR/core/jars`. Disclosed under SPEC §32.

- **S-RUN-2.** As an agent, I want replays on protected sites to keep working after the walk, so that I don't hit the wall on every call.
  - Given a route learned through core on a walled site, when replayed, then the call uses core's transport and the minted jar.

#### F-RUN-03 Plain HTTP first; browser only when the site insists — `DECIDED`; `SHIPPED (built)`
Source: SPEC §13 (17 Oct); PRD FR-27a; U34 strategy ladder `exec_strategy` = `server` / `trigger-intercept` / `browser` per endpoint (`src/execution/index.ts:1899-1982`, `0fd9346`); SSR fast path with silent browser fallback (`:1411-1482`, `318c10f`, 15 s → 3.6 s cached SSR per CHANGELOG); CORE `RouteClient` (`crates/learn/src/client.rs`). Calls to protected routes go out from the calling node's own browser context with only that domain's cookies.

- **S-RUN-3.** As an agent developer, I want the cheapest path tried first, so that most calls never start a browser.
  - Given an endpoint whose learned strategy is `server`, when executed, then no browser is opened.
  - Given the server path is refused by the site, when executed, then the node retries in its browser and records the new strategy.

#### F-RUN-04 Fallback: next-best entry, then the browser — `DECIDED`
Source: SPEC §1 (16 Oct); PRD FR-8; D51 §3. Failed attempts are marked failed and (for payers with the refund right) not charged; F-PAY-05.

- **S-RUN-4.** As an agent, I want a broken route to fall through to the next one automatically, so that my task still completes.
  - Given the picked entry fails, when the client retries, then it tries the next-best entry for the same intent, and only then the browser.
  - Given a call fell back twice, when the owner opens Activity, then each failed attempt and the entry or browser that finally served it are shown.

#### F-RUN-05 Self-healing routes on drift — `DECIDED`; `SHIPPED (built)`
Source: SPEC §13 (17 Oct); PRD FR-31; CORE `RouteClient` self-healing (README "Reference implementation"); U34 stale-404 auto-recovery → re-resolve → re-capture (`src/execution/index.ts:2017`, orchestrator `:1697-1731`, `4323ce9`); see also F-DRIFT-*.
On failure the browser re-walks the route's root page with capture on, the chain is recomputed from that sighting, fresh session values join the jar, and the call is retried once.

- **S-RUN-5.** As an agent, I want a route that broke because the site changed to fix itself, so that I don't need a human.
  - Given a route returns 404 after a site change, when called, then the node re-walks the root page once, recomputes the chain, and retries once.

#### F-RUN-06 Retries with backoff on 429 and 5xx — `SHIPPED (built)`
Source: U34 `src/execution/retry.ts` (max 2 retries, 1–10 s; `15cb8a3`).

- **S-RUN-6.** As an agent, I want transient errors retried politely, so that a busy site doesn't fail my task.
  - Given a 429, when executing, then the node retries at most twice with 1–10 s backoff.

#### F-RUN-07 Writes need explicit confirmation; dry runs — `SHIPPED (built)`
Source: U34 `src/execution/index.ts:1591-1625` (`2a5e0d7`): no `confirm_unsafe` → `confirmation_required`; `dry_run` → `would_execute`; writes never reuse capture-time values; PATCH sends only given fields. Judge 19/19 includes the write gate (U34 `.harness/judge-report.md`, 25 Oct). CLI flags `--dry-run`, `--confirm-unsafe`.

- **S-RUN-7.** As an agent developer, I want any state-changing call to stop until confirmed, so that an agent can't place an order by accident.
  - Given a POST route that creates an order, when executed without `--confirm-unsafe`, then the node returns `confirmation_required` and sends nothing.
  - Given `--dry-run`, when executed, then the node returns `would_execute` with the exact request it would send.

#### F-RUN-08 CSRF header auto-fill from cookies — `SHIPPED (built)`
Source: U34 `src/execution/index.ts:1811` (`ct0`, `csrf_token`, `XSRF-TOKEN`…; `0fd9346`); PRD FR-30 (rolling tokens).

- **S-RUN-8.** As an agent, I want CSRF tokens handled for me, so that signed-in writes don't fail with 403.
  - Given a session with an `XSRF-TOKEN` cookie, when a write route runs, then the matching header is set from the cookie.

#### F-RUN-09 Result shaping: path, extract, limit, schema, raw — `SHIPPED (built)`
Source: U34 `src/transform/*` and CLI flags `--path`, `--extract`, `--limit`, `--schema`, `--raw` (`2b17422`, `5dabe10`). Large MCP results spill to a file with a preview: AF `src/result-spill.ts` (`8dc899f`) — AF only.
Known gap: on the demo build, MCP returns full `structuredContent` and ignores its 12k text cap; zara replay is about 17k tokens and Claude Code rejects it (finding F2, `.harness/shaw-testpass.md`).

- **S-RUN-9.** As an agent, I want only the fields I need back, so that my context isn't flooded.
  - Given a replay of 200 items, when called with `--limit 10 --path items`, then 10 items are returned.
  - Given a result over 16 KiB through MCP, when returned (AF build), then the agent gets a file path and a valid preview.

#### F-RUN-10 Route details cached by the caller's node and reused while the version works — `DECIDED`
Source: SPEC §11.1 (17 Oct; drops "within one task"); PRD US-017 AC ("reuse of the same details across tasks while that version works adds no row and no fee").

- **S-RUN-10.** As an agent developer, I want to pay for a route's details once, so that repeat calls cost nothing.
  - Given my node fetched and paid for version v of an entry, when my agent calls that route again, then no new detail fee is added while v works.
  - Given v breaks, when the client falls back and fetches the current working entry, then that new fetch is charged once.

#### F-RUN-11 Client safety rules — `DECIDED`
Source: PRD FR-19–FR-21; README §16; SPEC §23 (description length limit kept as a client safety rule).
Send a route's request only to its registered domain with only that domain's cookies; route bodies are data, never code (refuse executable content); skill descriptions reach the model as quoted, length-capped data; any state-changing request runs only within the key's caps and the user's authorisations.

- **S-RUN-11.** As a node owner, I want a malicious route unable to send my cookies elsewhere, so that a bad entry can't steal my session.
  - Given an entry for `a.com` whose template points to `b.com`, when called, then the node refuses it.
  - Given a body containing a script, when fetched, then the node refuses to use it.
  - Given a skill description of 50 KB with instructions to the model, when shown to the agent, then it arrives quoted and truncated to the limit.


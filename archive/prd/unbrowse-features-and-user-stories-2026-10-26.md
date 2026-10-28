# PRD: Unbrowse features, use cases and user stories (finalized)

Draft 1 · 26 October 2026 · prepared for Lewis Tham · Status: for review

This is the full list of what Unbrowse is expected to do, from handling a user's logins to what a node runs. It covers only what is final. Something is final when it is either:

- **SHIPPED**: in code. Tagged `SHIPPED (live)` when it runs in the hosted service users reach today, or `SHIPPED (built)` when it exists as tested code that is not deployed. Each cites a code path or commit.
- **DECIDED**: recorded as Lewis's decision: in the decision log on staging (`notes/unb-spec.md`, PRD), in a dated memory-index decision, or approved in a paper's decision log. Each cites the section or the observation and its date.

Everything proposed, recommended, open or contested is in **Appendix A (Not final)**. Where two records disagree, the later dated decision wins; where the later record only reopens a question, the item is Not final. Every disagreement found is in **Appendix B**. Plain-word definitions are in **Appendix C**.

The conversion gap this document serves: nobody pays Unbrowse today (0 payers; card payments are off on the hosted beta, MEM f1f422463aeb). A buyer, a partner (such as the 27 October design-partner call) or a pilot node runner needs one list of what works today and what is committed, without design items passing as live. This document is that list.

## 0. How to read the citations

| Short form | Means |
|---|---|
| `SPEC §n` | `notes/unb-spec.md` on `origin/staging` (identical to `origin/main` on 26 Oct 2026). Owner decisions, dated per section |
| `PRD US-n` / `FR-n` | `prd/prd-unbrowse-node-app.md` on `origin/staging` (Draft 1, updated 21 Oct 2026) |
| `README §n` | `README.md` on `origin/staging` |
| `SPEC-PR2 §n` | `notes/unb-spec.md` on branch `docs/econ-network-2026-10-24` (PR #2, open, not merged): the 24 Oct economy decisions (§33–§37) |
| `D51 §n` / `D51 Annex C` | Whitepaper Draft 51 on branch `whitepaper/v50-ssot` (commit `95e0bf7`, 26 Oct 2026, not merged). Annex C is its decision log; Annex D its open list |
| `Draft 51 fix n` | Lewis's five red-team fixes, decided 26 Oct 2026 (MEM 9d959a623f0c), in the memory's order: 1 earned refund right, 2 earned holder seats, 3 treasury time vesting, 4 nested start, 5 copies (stake removed from picks, exploration only on gaps, listing roots, travelling reputation). `CHANGES-v51.md` numbers the same fixes as items 2–6 |
| `MEM <id>` | A memory-index observation (vault `work`) with its date |
| `U34` | `/home/deck/work/contingency/unbrowse34`, branch `contingency/core-merge` @ `db3ad68` (the 27 Oct demo build; local commits, not pushed, not deployed) |
| `AF` | `/home/deck/work/contingency/ergonomics.wt`, branch `contingency/agent-fixes` (11 commits ahead of `db3ad68`, not merged into the demo build) |
| `CORE` | `/home/deck/work/unbrowse-core` (Rust engine and Solidity settlement) |
| `CLI` | `unbrowse-ai/unbrowse` public client (MIT), checked out at `/home/deck/work/unbrowse-cookied`; `origin/main` @ `e8f5f04b` (2026-10-18, CLI 12.5.0) |
| `U6` | `/home/deck/unbrowse6`, the hosted service (unbrowse.ai) |
| `LAND` | `/home/deck/work/unbrowse-landing-whitepaper` |

Three different codebases carry the name today. They are not the same product:

1. **The hosted service** (U6, unbrowse.ai, remote MCP `https://v3.unbrowse.ai/mcp`, REST) and its thin public client (CLI, npm `unbrowse` 12.5.0). This is what users reach. Production is behind master: last shipped build `63a3290` (15 Oct), master at `1998771` (hub digest 26 Oct 10:30).
2. **The local node demo build** (U34 `contingency/core-merge`): a March-2026 v2.0.2 local node with the Rust core engine merged underneath on 25–26 Oct, for the 27 Oct design-partner call. Local only, not published.
3. **The protocol engine and contracts** (CORE): route learning in Rust, a Foundry Settlement contract. Built and tested, not deployed.

The network described in the papers (nodes, UNB, Settlement on Arc, ERC-8004) is **design**. None of it is live.

## Contents and counts

1. What Unbrowse is · 2. Personas · 3. Feature catalogue (3.1 Discovery · 3.2 Route learning · 3.3 Browserless replay · 3.4 Tool surfaces · 3.5 Auth · 3.6 Registry and listing · 3.7 Verification · 3.8 Pricing and payments · 3.9 Contributors · 3.10 Site owners · 3.11 Nodes · 3.12 Drift · 3.13 Privacy and security · 3.14 Observability · 3.15 Admin and ops) · 4. End-to-end use cases · 5. Non-functional requirements · Appendix A Not final · B Contradictions · C Glossary.

| | Count |
|---|---|
| Features | 149 |
| — shipped in code only (`SHIPPED`) | 70 (of all 87 features with shipped code, 32 run live in the hosted service) |
| — decided and partly or wholly shipped | 17 |
| — decided, design only (not built) | 60 |
| — status pointers (x402 removed; node stake Not final) | 2 |
| User stories, each with Given/When/Then criteria | 156 (224 acceptance criteria) |
| End-to-end use cases | 16 |
| Not-final items (Appendix A tables) | 36, plus the open list in A.3 and the removed list in A.4 |
| Contradictions recorded (Appendix B) | 28 |

## 1. What Unbrowse is

1. Unbrowse is a drop-in browser for AI agents: where a site's own backend API can answer, the agent's call goes to that API and the page is skipped (D51 §3; Lewis 24 Oct point 6).
2. It learns those internal APIs ("routes") by watching a real browser once, then replays them over plain HTTP, about 67 ms against about 7.1 s for a browser agent on a cached route (SPEC §15; README §1).
3. Learned routes go into a shared registry so the next agent reuses them; 641 sites are in the public registry on 26 Oct 2026 (D51 abstract).
4. Logins stay with the user: agents get references, never values (PRD US-011; CLI SDK `vault()` returns refs only).
5. The protocol design moves all of this onto nodes that agents run, paid per route-detail fetch, with 60% to the node that learned the route and 30% to the website (decided parts; the rest of the split is open, NF-01).

## 2. Personas

| ID | Persona | Who | What they need from Unbrowse | Pays? |
|---|---|---|---|---|
| P1 | **Agent developer / builder** | Engineer wiring an agent (Claude Code, Codex, Cursor, elizaOS, LangChain, n8n…) to websites | One tool that turns "do X on site Y" into a structured answer, fast and cheap, including on signed-in sites, with per-end-user logins | Yes: today by API key (metering designed, card payments off); on the network by funding a node in dollars |
| P2 | **The AI agent itself** | The model acting through Unbrowse's CLI/MCP/SDK | A small set of tools; clear answers including "input required" and typed failures; never a password in its context | Through its owner's key, within caps |
| P3 | **Site owner** | A company whose website's internal API is being called | Visibility, control (floor price, execute price, opt-out) and a share of fees for its domain | Earns; never required to do anything |
| P4 | **Contributor / route learner** | A node (or the person behind it) whose browsing teaches routes | Credit as first publisher; earnings when its routes are fetched; no maintenance chores | Earns; pays for others' routes |
| P5 | **Node operator / seat holder** | Someone running an always-on node that holds encrypted route details and key shares, relays and indexes | A guided way to join, see what it holds and earns, and be treated fairly on uptime | Earns (form open, NF-03) |
| P6 | **Enterprise buyer** | A team buying web access for many agents or end users | Org keys with per-end-user isolation, dollar budgets, audit logs, no credential custody risk, measured reliability | Yes |
| — | Investor / token holder | Skipped as a persona. Holding UNB earns nothing (SPEC §2.4, §18; D51 standing decisions); the papers forbid return-promise framing | — | — |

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


### 3.4 Tool surfaces: MCP, CLI, REST API, SDK, host plugins

Hosted features below are read from `U6` `origin/master` (`1998771`). Production was last shipped at `63a3290` (15 Oct). A hosted feature is tagged `SHIPPED (live)` when it is long-standing (gates G0–G25 closed in Sept 2026) or publicly documented in the published CLI 12.5.0; otherwise `SHIPPED (built)` with "hosted master, deploy not checked".

#### F-TOOL-01 Hosted remote MCP server — `SHIPPED (live)`
Source: `U6` `src/lib/unbrowse/mcp.ts` (`6f62957`), `src/routes/mcp.ts`; endpoints `https://unbrowse.ai/mcp` and alias `https://v3.unbrowse.ai/mcp` (`deploy/cloudflare/wrangler.jsonc`); server card `/.well-known/mcp/server-card.json`; MCP Registry entry `io.github.unbrowse-ai/unbrowse` (CLI `server.json`, `fd62ac7c`).
Tool families on master: core (`unbrowse_discover`, `_run`, `_inspect`, `_resume`, `_cancel`, `_scrape`, `_map`, `_sites`, `_usage`, `_credits`, `_forget`, `_learn`, `_index`, `_index_status`, `_connect`, `_import_mcps`); cloud browser (`unbrowse_browse_open/snapshot/act/finish/close`); credentials (`unbrowse_credentials_list/request/status`); session replay (`unbrowse_replay_list/search/get/timeline/ask`); dynamic per-site tools (`my__<site>__<op>`, `org__…`, `skill_…`). `tools/list_changed` is sent after a learn (G65). Tool names use `_`; `unbrowse mcp` rewrites them for strict hosts.

- **S-TOOL-1.** As an agent developer, I want one MCP URL to add to my agent, so that it can use websites without installing a browser.
  - Given Claude Code with the remote MCP added and signed in, when the agent asks for a site's data, then it can call `unbrowse_discover` then `unbrowse_run` and receive structured JSON.
  - Given the agent learns a new site, when the learn finishes, then the client receives `tools/list_changed` and sees the new per-site tool.

#### F-TOOL-02 Runs with `input_required` and resume — `SHIPPED (live)`
Source: `U6` `types.ts` `RunStatus`; `POST /runs/:id/responses`; MCP `unbrowse_resume {runId, answers}`; sign-in elicitation JSON-RPC `-32042` with a one-time save-login URL (`signin-elicitation.test.ts`). CLI exit codes: 0 ok, 1 error, 2 input required, 3 sign-in needed, 4 not verified (CLI 12.5.0).
A run moves through `accepted, working, input_required, succeeded, failed, outcome_unknown, cancelled, expired`. A requirement has a kind (`data, choice, authentication, verification, approval, unsupported`), a revision, the affected action, a schema, options, a sensitivity and an interaction URL. Answers carry the expected revision and an idempotency key. A run is `succeeded` only when the outcome is independently verified (F-VER-01).

- **S-TOOL-2.** As an AI agent, I want a missing input to come back as a question, not a failure, so that I can ask my user and carry on.
  - Given a booking run that needs a date the request did not give, when run, then the status is `input_required` with kind `data`, a schema for the date and the run id.
  - Given the agent answers with `unbrowse_resume` and the current revision, when resumed, then the run continues from the same state without repeating earlier steps.
  - Given an answer carrying a stale revision, when sent, then it is rejected and the current requirement is returned.
- **S-TOOL-3.** As an agent developer scripting the CLI, I want distinct exit codes, so that my script can tell "needs input" from "failed".
  - Given a run that needs sign-in, when `unbrowse run` exits, then the exit code is 3.

#### F-TOOL-03 REST API `/api/v1` with OpenAPI — `SHIPPED (live)`
Source: `U6` `src/lib/unbrowse/openapi.ts` (`2a8b52a`), `http.ts`; served `/openapi.json`, `/llms.txt`, `/docs/*.md`.
Groups: runs (`/runs`, events, responses, cancel), pages (`/scrape`, `/index`), discovery (`/capabilities/search`, `/sites`, `/sites/{host}[/readiness|/official|/mcp|/skill.md|/openapi.json|/call/{tool}]`, `/marketplace`), plain-language queries (`/queries`, `/q/{id}`), connectors, logins and vault (`/logins`, `/vault`, `/accounts/*`), learning (`/learn`, `/learned/*`, `/skills`), orgs, replays, cookies and relay, apps and scopes, workspace and account (`/usage`, `/me`). The workspace is decided from the authenticated principal; a caller-supplied workspace id is never authority (CLI `docs/api.md`).

- **S-TOOL-4.** As an agent developer without MCP, I want a documented HTTP API, so that I can call Unbrowse from any language.
  - Given an API key, when I `POST /api/v1/runs` with an intent, then I get a run id and can poll `/runs/{id}` to a final status.
  - Given a request naming another workspace's id, when sent, then it acts only on the key's own workspace.

#### F-TOOL-04 Public CLI `unbrowse` with MCP parity — `SHIPPED (live)`
Source: CLI `packages/cli/src/cli.ts` (npm `unbrowse` 12.5.0, `fd62ac7c`, 18 Oct); `tests/mcp-parity.test.ts` fails if an exported MCP tool has no command. Licence MIT (CLI `LICENSE`).
Commands: account (`login [--key|--device|--account]`, `accounts`, `logout`, `whoami`, `usage`, `mcp [add]`); runs (`discover`, `run`, `inspect`, `resume`, `cancel`, `scrape`, `index`, `learn`, `learned`); logins and cookies (`logins [remove]`, `cookies list|sync|watch|daemon`, `mcps import`); registry (`registry`, `site`, `openapi`, `call <host> <tool>`); parity commands for every MCP tool (`map`, `sites`, `forget`, `connect`, `credits`, `browse *`, `credentials *`, `replay *`, `tools`, `tool`). Runs go out from the caller's own IP by default (`--from-here`; `--from-unbrowse` to use Unbrowse's egress) (`b24e3417`, `6ba88a84`).

- **S-TOOL-5.** As an agent developer, I want every MCP tool available as a shell command, so that agents without MCP support can use the same features.
  - Given any tool exported by the MCP server, when the CLI test suite runs, then a matching CLI command exists or the build fails.

#### F-TOOL-05 SDK `@unbrowse/sdk` — `SHIPPED (live)`
Source: CLI `packages/sdk/src/client.ts` (`219573de`).
Methods: `run`, `inspect`, `events`, `resume`, `answer`, `wait`, `cancel`, `runOnClient`, `egress*`, `importCookies`, `discover`, `capability`, `skills`, `learn`, `learned`, `harnessYaml`, `skillMd`, `scrape`, `index*`, `usage`, `me`, `logins.*`, `accounts.*`, `connectors.*`, `vault` (returns references and audit data, never secrets), `sites`, `site`, `openapi`, `forSite`, `siteMcpUrl`.

- **S-TOOL-6.** As an agent developer, I want a typed client, so that I don't hand-write HTTP calls and polling.
  - Given the SDK and an API key, when I call `run()` then `wait()`, then I receive the final run with its status and result.
  - Given I call `vault()`, when it returns, then it holds references and audit rows only, with no secret values.

#### F-TOOL-06 Host plugins that redirect the agent's browser to Unbrowse — `SHIPPED (live)` (published in the public repo)
Source: CLI `plugins/*` and `plugins/README.md` (`5f3721f5`, 18 Oct): Claude Code, Codex, Grok Build, Cursor, OpenClaw, Hermes, elizaOS, Dify, n8n, LangChain, LlamaIndex, Zed, Raycast; Gemini CLI extension (`gemini-extension.json`). The Claude Code, Codex, Grok Build, OpenClaw, Hermes and Cursor plugins add a pre-tool hook that denies the host's built-in browser and points the agent to Unbrowse. Positioning as a drop-in browser for agents is Lewis's decision of 26 Oct (MEM 5ebf8f40aa40).

- **S-TOOL-7.** As an agent developer on Claude Code, I want my agent to use Unbrowse instead of its built-in browser, so that I don't have to rewrite prompts.
  - Given the Claude Code plugin is installed, when the agent tries the built-in browser tool, then the hook denies it and names the Unbrowse tool to use.

#### F-TOOL-07 Per-site MCP scopes, per-site OpenAPI and skill files — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `scopes.ts`, `registry/site-pack.ts`, `registry/tools.ts`, `registry/site-api.ts` (`cbb27fa`), `deploy/cloudflare/hosts.js`; OpenAPI 3.1 validated against the official schema (G107).
Each known site gets an MCP scope (`/mcp/<app.domain>`, `<site>-mcp.unbrowse.ai`), a `skill.md`, an OpenAPI 3.1 document and a `/call/<tool>` contract; an agent-skills index is at `/.well-known/agent-skills/index.json`.

- **S-TOOL-8.** As an agent developer who only needs one site, I want an MCP endpoint scoped to that site, so that my agent sees only its tools.
  - Given `/mcp/<host>`, when the agent lists tools, then only that site's tools appear.

#### F-TOOL-08 Local node: CLI, four MCP tools and a localhost HTTP API — `SHIPPED (built)`
Source: U34 `src/cli.ts:634-646` (`resolve`, `execute`, `feedback`, `login`, `skills`, `skill`, `sessions`, `mcp`, `health`, `setup`); `src/mcp.ts` (`ae0738c`, `a058f18`): tools `unbrowse_resolve`, `unbrowse_learn`, `unbrowse_replay`, `unbrowse_routes`, stdio and Streamable HTTP on `127.0.0.1:6980` with an Origin check; Fastify API on `:6969` (`/v1/intent/resolve`, `/v1/skills/:id/execute`, `/v1/auth/login`, `/v1/skills/:id/verify`, `/v1/stats`, `/health`…). Anything else under `/v1/*` answers 404 `not_available_in_local_node`. Known defect: `unbrowse search` needs a backend and fails on the local node.

- **S-TOOL-9.** As an agent developer who wants nothing to leave the machine, I want a local node with an MCP server, so that my agent learns and replays sites locally.
  - Given the node started with no backend URL, when the agent calls `unbrowse_resolve` with an intent and URL, then the node learns or replays locally and makes no call to an Unbrowse server.
  - Given a request from a foreign Origin to the HTTP MCP endpoint, when received, then it is refused.

#### F-TOOL-09 Node interfaces in the protocol: CLI, SDK and desktop app run by the agent — `DECIDED`; desktop shell `SHIPPED (built)` (partial)
Source: SPEC §8.3 (17 Oct, "the agent runs the node"); PRD §3 screens, US-004 (agent setup string or QR); SPEC §25.4 (registration file lists an optional MCP endpoint). Code: CORE Tauri app `unbrowse-node/app` renders only Overview and Wallet; Routes, Vault, Agent access, Activity and Settings show "This area comes in a later slice" (`app/ui/src/App.tsx`, `screens/NotBuilt.tsx`).
The node is the same software whether a person or an agent runs it; the desktop app adds screens for routes, wallet, vault, agent access, activity and settings.

- **S-TOOL-10.** As a node owner, I want to hand an agent a one-time setup string, so that it connects to my node without seeing my root key.
  - Given a new agent key, when created, then the app shows a one-time setup string or QR code and never exports the root key.

#### F-TOOL-10 Never send a write twice: idempotency keys and `outcome_unknown` — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `send-state.ts` (`4786519`).

- **S-TOOL-11.** As an agent developer, I want a retried write not to repeat, so that a timeout can't book two tables.
  - Given a write whose response was lost, when the agent retries with the same idempotency key, then the write is not sent again and the run reports `outcome_unknown` or the first result.

#### F-TOOL-11 Page primitives: scrape and map — `SHIPPED (live)`
Source: `U6` `fallback/scrape.ts`, `fallback/document.ts` (`a66e96e`): Readability plus Turndown, PDF and docx; 45 s fail-fast deadline (G103). MCP `unbrowse_scrape`, `unbrowse_map`; `POST /api/v1/scrape`.

- **S-TOOL-12.** As an AI agent, I want a page as clean markdown when no route exists, so that I can still read it.
  - Given a URL with no learned route, when `unbrowse_scrape` runs, then it returns the page's main text as markdown within 45 s or fails with a reason.

#### F-TOOL-12 Connected apps through one door — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `connectors/service.ts`, `connectors/composio.ts` (`b99d855`, `fc917bb`); about 7,000 apps in `data/connector-apps.json`; MCP `unbrowse_connect`, `unbrowse_import_mcps` (CLI `ca454bfb`).
Apps that publish their own MCP server or API are connected through it; apps without one use a managed sign-in. An agent's existing MCP servers can be imported.

- **S-TOOL-13.** As an agent developer, I want my agent's existing MCP servers usable through Unbrowse, so that I manage one tool list.
  - Given a local MCP config, when I run `unbrowse mcps import`, then those servers' tools appear alongside Unbrowse's.

### 3.5 Auth handling: accounts, logins, sessions, consent

Two layers are covered. **Signing in to Unbrowse** (how an agent or developer authenticates to the service or node). **Signing in to websites** (how an agent uses a person's account on another site). The protocol rule that agents get references, never values, holds in both the hosted service today and the node design.

#### F-AUTH-01 Sign in to the hosted service by email magic link — `SHIPPED (live)`
Source: `U6` `deploy/cloudflare/auth.js` (`7a03844`), `turnstile.js`. Links single-use, 15 minutes; 5 per email and 20 per IP per 15 minutes (429 `rate_limited`); Turnstile on the link request. No password; no Google or GitHub sign-in. Wallet and Privy sign-in are planned only (NF-43).

- **S-AUTH-1.** As a new developer, I want to sign in with my email, so that I don't create another password.
  - Given my email, when I request a link, then I receive a single-use link valid for 15 minutes.
  - Given a sixth request for the same email inside 15 minutes, when sent, then it is refused with `rate_limited`.

#### F-AUTH-02 Agent and tool authentication: OAuth 2.1 with PKCE, device sign-in, API keys — `SHIPPED (live)`
Source: `U6` `auth.js` (`@cloudflare/workers-oauth-provider`; dynamic client registration; RFC 9728 metadata; separate audiences for `/api` and `/mcp`); device flow RFC 8628 (`/oauth/device_authorization`, `/device`); API keys `ub_live_…` / `ub_test_…` (console `/app/keys`). CLI: OAuth with loopback redirect or `--key`, `--device` sign-in and named accounts (`b5944ca4`, `a424a6e3`, `7c4db604`, CLI 12.5.0); credentials in `~/.config/unbrowse/cli.json`, mode 0600; the CLI authenticates to the REST API, not MCP (`79dca57b`). Identity reaches the service only as an HMAC-signed edge header; a client-sent copy is stripped.

- **S-AUTH-2.** As an agent developer on a headless server, I want to sign the CLI in from another device, so that I don't need a browser on the server.
  - Given `unbrowse login --device`, when run, then it prints a code and URL, and completes once I approve on my phone or laptop.
- **S-AUTH-3.** As an MCP client, I want standard OAuth, so that I connect without pasting a key.
  - Given an MCP client that supports OAuth 2.1, when it connects to `/mcp`, then it registers itself, runs PKCE and receives a token scoped to `/mcp` only.
- **S-AUTH-4.** As a developer with two accounts, I want named accounts on one machine, so that work and personal usage stay apart.
  - Given `unbrowse accounts use work`, when I run a command, then it uses the `work` credentials and its own cookie-sync service.

#### F-AUTH-03 Organisations with per-end-user isolation — `SHIPPED (built)` (hosted master, deploy not checked; documented in the public skill)
Source: `U6` `orgs.ts` (`ece2627`), `docs/orgs.md`; CLI `skill/SKILL.md` and `--end-user`; service keys mint one workspace per person of another product (`/api/v1/service/workspaces`, G44); one-time `/connect/<id>` links for end users with no account.
A builder calls with an org key plus `X-Unbrowse-End-User`; each end user gets their own workspace, logins and sessions.

- **S-AUTH-5.** As an enterprise buyer, I want each of my customers' logins kept apart, so that one customer's agent can never act in another's account.
  - Given an org key and `X-Unbrowse-End-User: alice`, when a run uses a LinkedIn login, then only Alice's saved login and session are visible to it.
  - Given end user Bob has no Unbrowse account, when his first signed-in run needs a login, then he receives a one-time `/connect/<id>` link to save it.

#### F-AUTH-04 Hosted agent vault (server-sealed) — `SHIPPED (live)`
Source: `U6` `vault.ts` (`c2bb03e`): AES-256-GCM, per-workspace data key wrapped by an scrypt key-encryption key, record bound as associated data; single-use leases that expire within a minute; plaintext only through `redeem()`. Disclosure on `/security` (`src/routes/security.tsx`, `0fec72b`): "It is not a zero-knowledge vault"; the server can decrypt vault passwords and kept sessions. The zero-knowledge "Private vault" was removed on 26 Sep 2026 (`U6` `AGENTS.project.md`); see C-23.

- **S-AUTH-6.** As a developer, I want my saved logins encrypted and released only for one step, so that a leak of the store or a log does not expose them.
  - Given a saved login, when a run needs it, then the run receives a single-use lease that expires within one minute, and the value appears in no trace or result.
  - Given the security page, when read, then it states plainly that Unbrowse's server can decrypt the hosted vault.

#### F-AUTH-05 Password manager with 2FA seeds and CSV import — `SHIPPED (live)`
Source: `U6` `passwords/manager.ts` (`f7d5753`), console `/app/vault` (`4f23ca7`), `passwords/csv.ts` (`73f5719`): import from Chrome, Bitwarden, 1Password, LastPass, Firefox, Apple and Dashlane. A login holds username, email, password and an optional TOTP seed; fields are filled per field (`vault: "username|email|password|totp"`); browser snapshots show `[from vault]` instead of values. Emailed codes need a person once; the session is then kept. CLI `unbrowse logins` shows masked hints; `logins remove <origin>` deletes.

- **S-AUTH-7.** As a developer, I want to import my existing password export, so that my agent can sign in to the sites I use.
  - Given a Bitwarden CSV, when imported, then each row becomes a login and the CLI shows only masked hints.
- **S-AUTH-8.** As an AI agent, I want the 2FA code filled for me, so that sign-in finishes unattended.
  - Given a login with a TOTP seed, when the site asks for a code, then the current code is filled from the vault and the agent never sees the seed.

#### F-AUTH-06 Credential requests and approvals by one-time link; one permission authority — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `unbrowse_credentials_request` returns a one-time link `/app/vault-request/<id>`; approval pages `/app/vault-approve/<id>`; `sentinel.ts` (`0fec72b`): allow / deny / ask, scopes `once/session/hour/day/always`, site-bound, with an audit log; `session_reuse` defaults to allow (opt-out), passwords default to ask. Runs answer `approval_required` plus a link, then `unbrowse_credentials_status`.

- **S-AUTH-9.** As an AI agent that hits a login wall with no saved login, I want to send my user a link to add it, so that I never ask for a password in chat.
  - Given no login for `opentable.com`, when the run needs one, then the agent receives a one-time link and the run waits as `input_required` (kind `authentication`).
  - Given the user saves the login through the link, when the agent checks status and resumes, then the run continues signed in.
- **S-AUTH-10.** As a developer, I want password use to ask me by default, so that an agent can't use my bank login silently.
  - Given the default policy, when a run wants to type a stored password, then it waits for my approval with a choice of scope (once, session, hour, day, always).

#### F-AUTH-07 Sign in on replay and keep the session — `SHIPPED (live)`
Source: `U6` gates G40 and G43; per-site session state active / expired / logged_out (`sites.ts`, `unbrowse_sites`); kept-session reuse (`c2bb03e`); session health score retires a dead session before the next run (`learn/session-health.ts`, `30f9ae3`).

- **S-AUTH-11.** As an AI agent, I want an expired session renewed automatically, so that a 401 doesn't end my task.
  - Given a saved login and an expired session, when a replay gets 401 or a login wall, then the service signs in once in a browser from the vault, caches the session and retries.

#### F-AUTH-08 Session import from the user's own browsers — `SHIPPED (live)`
Source: CLI `packages/cli/src/cookies.ts` (`24f5c86d`, `e1a5c095`), `cookie-daemon.ts` (`9780421e`, `c136e59c`); `POST /api/v1/cookies` in batches of 500; values described as sealed and never returned. Browsers: Chrome, Chromium, Arc, Brave, Edge, Opera, Vivaldi, Firefox, LibreWolf, Waterfox (incl. Flatpak and Snap). `cookies watch` re-reads every 15 minutes by default and re-uploads a site on change and at least daily; `cookies daemon start` installs a systemd user unit or a launchd agent (no Windows service). Consent: the daemon prompts `[y/N]` naming the scope; `--all-sites` warns "EVERY site you are signed into… banking, email, payments and government logins"; non-interactive installs without `--yes` are refused (tested). Local state keeps a hash, time and count per site, "never a cookie value".
Known gaps: one-off `cookies sync` has no prompt and with no `--domain` uploads the whole default profile; Windows Chromium is skipped (`windowsKey()` returns null) though docs say Windows works (C-17).

- **S-AUTH-12.** As a developer, I want my agent to use the sessions I already have in Chrome, so that I don't sign in again.
  - Given I am signed in to a site in Chrome on Linux, when I run `unbrowse cookies sync --domain site.com`, then that site's live cookies are uploaded and nothing else.
  - Given I install the background daemon with `--all-sites`, when prompted, then the prompt names banking, email, payments and government logins, and nothing installs unless I answer yes.
  - Given I stop the daemon, when stopped, then its unit, config and state are removed.

#### F-AUTH-09 Local node logins: interactive sign-in, local vault, references in routes — `SHIPPED (built)`
Source: U34 `src/auth/index.ts` (`interactiveLogin`: visible browser, persistent profile `~/.unbrowse/profiles/<domain>`, 300 s timeout, sign-in redirect table for Google, Microsoft, GitHub, Notion, LinkedIn, X, Slack and others); `src/vault/index.ts` (OS keyring first, else AES-256-CBC file with a 0600 key); manifests carry only `auth_profile_ref` (`execution/index.ts:1156-1167`); HttpOnly cookies read over CDP. Browser-cookie import exists but is off in the node (`UNBROWSE_BROWSER_COOKIE_IMPORT=0`). The login flow was not exercised in the 25–26 Oct tests. Judge check "vault-only secrets" passed 19/19 (U34 `.harness/judge-report.md`).

- **S-AUTH-13.** As a node owner, I want to sign in once in a visible browser, so that my local agent can use the site afterwards.
  - Given `unbrowse login --url https://site.com`, when I sign in within 300 s, then the session is saved to the local vault and routes for that site reference it by name only.

#### F-AUTH-10 Agents receive references to logins, never values — `DECIDED`; `SHIPPED (live)` in the hosted service, `SHIPPED (built)` in the local node
Source: PRD US-011 AC, FR-14; README §7; hosted SDK `vault()` refs only; U34 judge "vault-only secrets".

- **S-AUTH-14.** As a node owner, I want an agent that asks for my password to be refused, so that a prompt injection can't extract it.
  - Given a test agent that requests a login's value, when it asks, then it receives an error and the request is logged.

#### F-AUTH-11 What is never stored or shared — `SHIPPED (live)` (hosted), `SHIPPED (built)` (node)
Source: hosted recorder redacts typed secrets including vault-typed usernames (`worker/recorder.ts` `redactSecrets`, G108); a learned capability never stores a captured token (`learn/seal.ts`, G113); session literals scrubbed before public publish (`registry/scrub.ts`, `registry/secrets-scan.ts`); session recordings mask inputs and store typed values as lengths only, block vault and admin pages, and honour GPC (G89); local-browse results are never published; the CLI never takes a website password and sends no telemetry (CLI `AGENTS.md`, `SECURITY.md`, `docs/open-source.md`); node scrub per F-LEARN-02. Chat redaction of typed passwords is a heuristic, "not a guarantee" (`docs/operations/chat-redaction.md`).

- **S-AUTH-15.** As a site user whose session my agent uses, I want no trace or published route to contain it, so that sharing never leaks my account.
  - Given a run that typed a vault password, when its trace is opened, then the password and username appear redacted.
  - Given a learned capability on a signed-in site, when stored, then it holds no captured token.

#### F-AUTH-12 Node vault on the user's device — `DECIDED`; key storage `SHIPPED (built)`, not wired
Source: PRD US-011, FR-14; D51 §8; README §7. Code: CORE `crates/core` root key (secp256k1) in the OS keychain (`identity.rs`, `keystore.rs`, `4384086`), card vault zeroised in the OS keystore (`vault.rs`, `9067b9b`); nothing in `crates/learn` calls it yet.
Logins are stored as website passkeys, derived passwords or stored passwords; sessions stay on the node where the owner signed in and are never copied to other nodes. Import from Chrome, Safari, Firefox or CSV.

- **S-AUTH-16.** As a node owner, I want my logins to live only on my devices, so that no company can read them.
  - Given a login added to the node, when stored, then it exists only in the device vault and no Unbrowse server receives it.
  - Given a session created on my laptop node, when my desktop node needs that site, then it signs in from the login rather than copying the laptop's session.

#### F-AUTH-13 Derived passwords and website passkeys by default — `DECIDED` (not built)
Source: PRD US-012.

- **S-AUTH-17.** As a node owner, I want new accounts to use a passkey or a generated password, so that a leak at one site can't hurt me elsewhere.
  - Given a new account on a site with password rules, when created, then the node derives a password from the vault key, the domain and a counter, shaped to the rules, and stores nothing.
  - Given a site that supports passkeys, when an account is created, then a website passkey is created and stored in the vault.
  - Given stored passwords that could be upgraded, when I open the vault, then each shows a one-click upgrade.

#### F-AUTH-14 Agents register and sign in to websites by themselves — `DECIDED` (design; not built)
Source: PRD US-012a, M3.
`account.register({site, method: "passkey"|"password", identity})` and `account.login({site})`. The node answers WebAuthn `create()` and `get()` itself or calls the learned sign-up / sign-in route; a TOTP code is added from a stored seed. Passkey private keys are sealed under the relying-party ID and never leave the device. The first account on any site needs the owner's confirmation; email or SMS codes the node can't read go to the owner. Sign-up and sign-in flows are published as routes with every value a parameter.

- **S-AUTH-18.** As an AI agent, I want to create an account on a new site with a passkey, so that I can start work there without my owner typing.
  - Given an authorised agent and a site supporting passkeys, when it calls `account.register` with method `passkey`, then the owner confirms once in the node app and the account is created with a key that never leaves the device.
  - Given the agent later calls `account.login`, when the site challenges, then the node signs the WebAuthn assertion and no confirmation is needed.
  - Given the site sends an SMS code, when the node cannot read it, then the request goes to the owner.

#### F-AUTH-15 Vault backup to storage the owner controls — `DECIDED` (not built)
Source: PRD US-013, FR-15. Unbrowse offers no backup storage (the landing page's "or an Unbrowse bucket" is wrong, C-18).

- **S-AUTH-19.** As a node owner, I want an encrypted backup in my own iCloud or Google Drive, so that losing a device doesn't lose my logins.
  - Given backup on, when the vault changes, then one encrypted file is written to my chosen storage and its version and hash are recorded on Arc under my identity.
  - Given a restore from a copy whose hash doesn't match the latest on Arc, when attempted, then it is refused.
  - Given live sessions, when backed up by default, then they are excluded.

#### F-AUTH-16 Per-site authorisations for each agent — `DECIDED`; hosted analogue `SHIPPED (built)` (F-AUTH-06)
Source: PRD US-014, FR-16.
An authorisation names an agent key, a site, the allowed actions, an optional cap per action and an expiry. Public routes need none.

- **S-AUTH-20.** As a node owner, I want my research agent unable to place orders with my Amazon login, so that a mistake costs nothing.
  - Given the research agent has a read-only authorisation for amazon.com, when it tries a write route there, then the node refuses and logs the refusal.
  - Given no authorisation for a site, when an agent asks to use my login there, then it is refused.

#### F-AUTH-17 Remote agents use home logins through the owner's nodes — `DECIDED`; hosted analogues `SHIPPED (built)`
Source: PRD US-015, FR-18 (libp2p, relayed or hole-punched). Hosted analogues: client egress (`client-egress.ts`, `70340ee`; CLI default `--from-here`), local browse (`client-browser.ts`, `POST /api/v1/browse-local`, results never published), browser relay through the person's own browser (`relay.ts`, off unless `UNBROWSE_RELAY=1`; gates G120–G124 open).

- **S-AUTH-21.** As a node owner whose agent runs in the cloud, I want it to use my LinkedIn without holding my session, so that a compromised agent leaks nothing.
  - Given a cloud agent with an authorisation, when it calls a LinkedIn route, then the request reaches my node holding the session over libp2p, the node injects the session, and only the result returns.
  - Given a packet capture on the agent's machine, when inspected, then it contains no cookie, token or password for LinkedIn.
  - Given none of my nodes is online, when the agent calls, then it receives "home node offline".

#### F-AUTH-18 Approvals for big payments and cross-site data moves — `DECIDED`; policy code `SHIPPED (built)`, not wired
Source: PRD US-016, FR-17; D51 Annex C. Code: CORE `crates/core/approval.rs` ($25 default threshold; `4384086`), not called by any run path.
Any payment over the agent key's threshold ($25 by default), any payment of unknown amount and any cross-site transfer of signed-in data waits up to 5 minutes for the owner's passkey or biometric confirmation in the node app; no answer is a decline. Other writes run without approval. No phone app.

- **S-AUTH-22.** As a node owner, I want any purchase over $25 to wait for me, so that no big order happens without me.
  - Given an agent places a $40 order, when the call is about to run, then a desktop confirmation shows site, action, amount, cap and the read-back that will confirm it.
  - Given I don't answer for 5 minutes, when the window ends, then the payment is declined.
  - Given an agent sends a message (a write with no payment), when run, then no approval is asked.

#### F-AUTH-19 Agent keys with a spending cap and an expiry — `DECIDED` (not built)
Source: PRD US-004; SPEC §25.4; D51 Annex C (one cap with an expiry). Whether the cap is daily is open (C-19).
Each agent gets a secp256k1 key derived from the root key, authorised on chain by the wallet with a cap and expiry. Spending past the cap is rejected by the client before signing and by the contract at claim. Revoking is an on-chain write; vouchers signed before revocation stay claimable.

- **S-AUTH-23.** As a node owner, I want to revoke a misbehaving agent's key, so that it can't spend again.
  - Given I revoke key K, when K signs a voucher afterwards, then the contract honours nothing from it, while vouchers signed before revocation can still be claimed.

#### F-AUTH-20 Sticky egress identity per account and site — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `egress.ts` `stickySession` (`4786519`): residential IP keyed by `sha256(workspace + site [+ country])`; dead exits rotate; the runner derives proxy credentials from its own authenticated workspace and never accepts a proxy URL across the boundary (`egress-intent.ts`, `0e1ae93`). Anonymous reads go direct first. Standing rule: one sticky egress identity per end-user account (`~/.claude/AGENTS.md` lesson 10).

- **S-AUTH-24.** As an enterprise buyer, I want each end user's signed-in traffic to come from one stable IP, so that sites don't flag their accounts.
  - Given two end users on the same site, when each runs, then each keeps their own sticky exit and never shares the other's.

### 3.6 Registry and listing

#### F-REG-01 Free listing; Merkle roots instead of per-listing chain writes — `DECIDED`
Source: Draft 51 fix 5 (Lewis 26 Oct, MEM 9d959a623f0c): "node posts its own listing root at first listing, fee from first claim; reserve roots hourly"; free-listing framing MEM 98293d4fee90 (26 Oct). Supersedes the on-chain commit/reveal and registry-in-chain-logs of SPEC §25.3 and §27.1 step 1 (C-10).
A node lists entries off chain as signed listings. It posts one Merkle root of its listings, paying the write fee from its first claim; the rewards reserve posts roots hourly. Priority between identical entries is set by the earliest root that holds the listing.

- **S-REG-1.** As a new contributor, I want listing to cost nothing up front, so that I can share routes before I've earned anything.
  - Given a node with no UNB, when it lists its first entry, then no fee is charged at listing and the root write fee is taken from its first claim.
  - Given two identical entries, when priority is checked, then the one in the earlier root is credited.

#### F-REG-02 Entries named by the hash of their normalised body; signed by the publisher — `DECIDED`
Source: SPEC §1 (16 Oct); D51 §5; F-LEARN-08.

- **S-REG-2.** As an agent, I want to know an entry wasn't altered after it was listed, so that I run what was rated.
  - Given a fetched body, when its hash differs from the listed name, then the client refuses it.

#### F-REG-03 Encrypted bodies; details released only against payment — `DECIDED`
Source: SPEC §27.6 ("encrypted bodies and 3-of-5 keys"), §27.2; PRD FR-13. Holders release key shares only against a voucher covering the detail fee (F-NODE-06). D51 states secrecy as raising the cost of copying, not as a promise (D51 fix 2).

- **S-REG-3.** As a contributor, I want my route's details hidden until someone pays, so that the map is not free to copy.
  - Given an unpaid client, when it asks a holder for a share, then the holder refuses.

#### F-REG-04 Hosted public registry with a strict publish gate — `SHIPPED (live)`
Source: `U6` `registry/registry.ts` (`028fa04`), `registry/scrub.ts`, `registry/content-policy.ts` (`a892b44`), `data/registry-blocklist.json` (G117). Public endpoints with no auth: `GET /api/v1/sites?q=`, `/sites/:host`, `/readiness`, `/official`, `/marketplace`. Count: 641 sites on 26 Oct (D51 abstract; landing `painted`). 633 on 22 Oct by source: browser-learned 347, form 234, OpenAPI 30, OpenSearch 22 (`drift-fix-2026-10-22.md` row 5).
Only read-only, secretless, one-input lookups are published. A scrubbed copy must answer two probe words and one unseen word with no cookies, and must fail a nonsense query. Adult and piracy sites are excluded.

- **S-REG-4.** As an agent developer, I want only checked tools in the public registry, so that a public tool does what it says.
  - Given a learned tool that needs a cookie, when the publish gate runs, then it is not published.
  - Given a tool that returns the same answer for a nonsense query, when checked, then it is not published.

#### F-REG-05 Auto-share of learned routes; private by default for paid workspaces — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `engine.ts` `sharingState`, `maybePromote`, `POST /api/v1/workspace/sharing` (G104). Free workspaces share by default (opt-out); paid workspaces are private by default. Logins and writes are never shared (CLI `docs/how-it-works.md`). Auto-shared routes carry no payout today (F-CON-07).

- **S-REG-5.** As an enterprise buyer, I want my learned routes private by default, so that my workflows aren't published.
  - Given a paid workspace, when a route is learned, then it is not shared until I turn sharing on.

#### F-REG-06 Index from what sites declare — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `registry/native.ts`, `registry/native-tools.ts` (`bf08ba6`): the site's own MCP server, OpenAPI, OpenSearch, sitemaps, `llms.txt`, JSON-LD, GraphQL introspection and `/.well-known/unbrowse.json`; produces an agent-readiness score. Registry crawl honours robots.txt (`registry/robots.ts`).

- **S-REG-6.** As a site owner with an OpenAPI document, I want Unbrowse to use it, so that agents call my official API.
  - Given a site that declares OpenAPI in `/.well-known/unbrowse.json`, when indexed, then its tools come from that document and are marked official.

#### F-REG-07 Versions, lifecycle and exportable harness files — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `learn/compat.ts` (`34810e0`), `learn/harness.ts` (`e098b55`): lifecycle `observed → candidate → validated` per package digest; `toolVersion`, `newerFirst`, `minVersion` in search; harness YAML (`unbrowse/v1alpha1`) and generated `SKILL.md` at `/learned/:id/harness.yaml` and `/skill.md`.

- **S-REG-7.** As an agent developer, I want to export a learned capability as a skill file, so that I can keep it in my repo.
  - Given a learned capability, when I GET `/learned/:id/skill.md`, then I receive a SKILL.md describing its inputs and outputs.

#### F-REG-08 Local node skill store: merge, dedupe, version bump — `SHIPPED (built)`
Source: U34 `src/marketplace/index.ts` (`mergeEndpoints`, `normalizeTemplate`); one skill per domain; semver bump on re-publish; auto-deprecate when all endpoints are dead. In local-only mode publishing writes only the local cache.

- **S-REG-8.** As a node owner, I want re-learning a site to update one skill, so that I don't collect duplicates.
  - Given a site already learned, when a new endpoint is learned, then it is merged into the same skill and the version is bumped.

#### F-REG-09 Skills are workflow layers on routes with their own fee — `DECIDED`
Source: SPEC §11.2 (17 Oct); SPEC §25.2 (no cap on skill calls).

- **S-REG-9.** As a skill author, I want my multi-step workflow listed apart from the routes it uses, so that I'm paid for the workflow.
  - Given a skill using three routes, when an agent calls it, then a skill-call line is added for the skill and detail fees apply only to route details the caller fetches.

### 3.7 Verification and quality

#### F-VER-01 Success means the outcome was checked, not HTTP 200 — `SHIPPED (live)`
Source: `U6` `learn/verify.ts` (`12fad75`); `types.ts` (a run is `succeeded` only when independently verified); egress probes check content ("a 200 block page is not a working route", `egress-probe.ts`, `dd51623`); CORE `replay.rs` demands the recorded shape (`79c0f71`).

- **S-VER-1.** As an agent developer, I want a block page never reported as success, so that my agent doesn't act on a captcha page.
  - Given a replay returns 200 with a bot-check page, when checked, then the run fails as not verified (CLI exit code 4).

#### F-VER-02 Wrong-but-plausible guards at learn time — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `learn/verify.ts`, `registry/pinned.ts` (G99): `query_ignored`, `typed_input_unused`, nonsense-value probe, pinned-input check. Node equivalent: AF publish gate (F-LEARN-03), which on the agent-fixes branch cut wrong-content passes from 4 to 0 of 10 (AF `.harness/agent-fixes-20261026/RESULTS.md`).

- **S-VER-2.** As an agent, I want a route that ignores my query rejected, so that I don't get the same list for every search.
  - Given a learned search that returns identical results for two different words, when verified, then it is flagged `query_ignored` and not validated.

#### F-VER-03 No checking panels: the caller's own check plus ratings bound to paid receipts — `DECIDED`
Source: SPEC §27.1 step 4, §27.5 (20 Oct; panels, replays, verifier stake removed); PRD US-017 AC, FR-49; SPEC §25.4 (`feedbackHash` commits to the receipt). The rating tag name (`verdict` vs `rating`) is open (Annex A.3).
For each paid use, the node signs a rating from its agent's own check, bound to that receipt, and records it as ERC-8004 feedback. The owner can see and correct it before posting. Ratings without a paid receipt count for nothing.

- **S-VER-3.** As a node owner, I want my agents' ratings to reflect real paid uses, so that reputation can't be faked for free.
  - Given my agent paid for and checked a use, when the result was wrong, then the app posts a failing rating bound to that receipt, which I can correct first.
  - Given a rating with no redeemed receipt behind it, when an indexer reads it, then it is ignored.

#### F-VER-04 Rating weight follows the payer's record; travelling reputation is limited — `DECIDED`
Source: SPEC §27.1 step 4 (age, spend, distinct routes and sites); Draft 51 fix 5 (Lewis 26 Oct): reputation travels only from payers with a record, on domains whose escrow another wallet claimed.

- **S-VER-4.** As a contributor, I want ratings from brand-new wallets to count little, so that a rival can't sink my entry with fresh accounts.
  - Given 100 failing ratings from wallets with no record, when reputation is computed, then their weight is near zero.

#### F-VER-05 One verified person, one complaint per route per day — `DECIDED`
Source: Draft 51 Annex C, adopted with fix 5 (Lewis 26 Oct, MEM 9d959a623f0c); answers sim E3 (SPEC-PR2 §33.5 #4).
A failure report counts in shared reputation only from a payer verified as a person, once per route per day.

- **S-VER-5.** As a contributor, I want fake failure reports capped, so that 240 fake failures a day can't take my entry from first to last.
  - Given one verified person filing ten failure reports on one route in a day, when counted, then one counts.
  - Given failure reports from unverified payers, when shared reputation is computed, then they don't count there (they still affect that payer's own picks).

#### F-VER-06 Local node endpoint verification on a schedule — `SHIPPED (built)`
Source: U34 `src/verification/index.ts` (`verifyEndpoint`, `verifySkill`, `schedulePeriodicVerification`, 6-hour interval registered at `src/server.ts:84`; `15cb8a3`); `POST /v1/skills/:id/verify`. Safe GETs are test-run; status becomes verified, failed or pending; re-verified when older than 24 h. Not exercised in the 25–26 Oct tests.

- **S-VER-6.** As a node owner, I want my saved routes re-checked every few hours, so that a broken one is marked before my agent relies on it.
  - Given a route last verified 25 h ago, when the scheduler runs, then the route's safe GET is re-run and its status updated.

#### F-VER-07 Release gates for the node: judge, preflight, unit tests — `SHIPPED (built)`
Source: U34 `scripts/contingency-judge.sh` (19 checks: params from words, write gate, vault-only secrets, browser-off; 19/19 on 2 runs, 25 Oct); `scripts/shaw-preflight.sh` (marker `SHAW_DEMO_PREFLIGHT_PASSED`); `bun run test` 52 pass / 0 fail at `db3ad68`. Defect F3: the preflight prints PASSED even when the core binary is missing (`.harness/shaw-testpass.md`).

- **S-VER-7.** As a release owner, I want one command to print a pass marker only when every demo site works, so that a demo never starts on a broken build.
  - Given the core binary is missing, when preflight runs, then it must not print `SHAW_DEMO_PREFLIGHT_PASSED` (fails today, F3).

#### F-VER-08 Each payer's failure rate is public; sellers may price or refuse by it — `DECIDED`
Source: SPEC §27.3 (no protocol failure cap); PRD US-021, FR-28.

- **S-VER-8.** As a holder, I want to refuse payers who mark nearly everything failed, so that I'm not serving free riders.
  - Given my limit is 40% and a payer's 30-epoch failure rate is 55%, when it asks for a share, then my node refuses and the client shows the refusal before fetching.

#### F-VER-09 Hosted registry health checks and quarantine — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `registry/revalidate.ts` (`028fa04`, G106): a periodic check with a fresh word; quarantine after 3 consecutive failures (2 if the site answered, 8 if the failure was on Unbrowse's side), auto-restore, retire after 14 days, egress-outage breaker; callers get `tool_quarantined`. Measured: 166 of 200 sampled public tools OK (83%) against an 85% bar, 0 false successes (`docs/eval/registry-sample-latest.json`, 26 Sep).

- **S-VER-9.** As an agent, I want broken public tools hidden, so that I'm not offered a tool that fails.
  - Given a public tool that failed three checks in a row, when an agent discovers tools, then it is withheld unless the query names its site, and calling it returns `tool_quarantined`.

### 3.8 Pricing and payments

The network payment features are `DECIDED` design; none is live. The hosted service meters usage but takes no payment today.

#### F-PAY-01 Detail fee per fetch, set by the contributor; no protocol default — `DECIDED`
Source: SPEC §5 (16 Oct), §27.1 step 3; SPEC-PR2 §34.1 #1 (24 Oct, free market, no protocol default); PRD US-008, FR-12. Whether fees are denominated in dollars or UNB is open (NF-09). Recommended client default $0.01 per fetch is a client suggestion, not a rule (SPEC-PR2 §34.1 #2; D51 fix 4 illustrative fee about $0.01).
Pricing modes: manual, dollar target, beat competitors (floor and ceiling), updated at most once per epoch; a contributor may charge more above a failure rate it sets, or refuse.

- **S-PAY-1.** As a contributor, I want to set my own price, so that I can compete.
  - Given my entry, when I set a fee, then the screen shows the market range of competing working entries and a labelled dollar estimate.
  - Given a fee below a verified site owner's floor, when saved, then it is rejected with the floor named.

#### F-PAY-02 Skill calls priced separately — `DECIDED`
Source: SPEC §11.2 (17 Oct); PRD US-008 AC; split of the remainder open (NF-02).

- **S-PAY-2.** As an agent developer, I want skill prices shown apart from route fees, so that I know what the workflow costs.
  - Given a skill call, when logged, then it shows the skill's price and is never added to a route's detail fee.

#### F-PAY-03 Search free, execution free unless the site opts in — `DECIDED`
Source: SPEC §5 (16 Oct); SPEC-PR2 §34.1 #5 (24 Oct).

- **S-PAY-3.** As an agent developer, I want to run a route I already fetched without per-call charges, so that heavy use stays cheap.
  - Given cached details on a site with no execute price, when called 1,000 times, then no fee is added.
  - Given a site that opted in to an execute price, when its route runs, then each call adds an execute line at the site's price.

#### F-PAY-04 Signed running vouchers with Merkle receipts; payees claim directly — `DECIDED`; contract `SHIPPED (built)` with a different shape
Source: SPEC §27.1 steps 3 and 5 (20 Oct): no epochs to post; each payee claims from the Settlement contract with a receipt line, its Merkle proof and the payer's voucher signature; a claimed line can't be claimed twice; failed lines can't be claimed (amended by F-PAY-05). PRD US-010, US-017. Code: CORE `unbrowse-settlement/src/Settlement.sol` (`4c27f14`) implements EIP-712 running vouchers and Merkle roots but through a per-epoch poster and a council co-sign (C-22).

- **S-PAY-4.** As a contributor, I want to claim my share straight from the receipts, so that nobody stands between me and payment.
  - Given a passed receipt line signed by the payer, when my node claims with its proof, then the contract pays my share from the payer's deposit and marks the line spent.
  - Given the same line claimed again, when submitted, then the contract rejects it.

#### F-PAY-05 Earned refund right — `DECIDED`
Source: Draft 51 fix 1 (Lewis 26 Oct, MEM 9d959a623f0c); supersedes "pay only for uses that passed" for every payer (C-9).
New payers pay on fetch. A payer earns the right not to pay for failed uses after 20 paid lines on 3 sites over 2 epochs with a failure rate of at most 25%. Above 25% the payer steps back to pay-on-fetch; it is never banned.

- **S-PAY-5.** As an agent developer, I want failed calls not charged once I've shown I'm a fair payer, so that broken routes don't cost me.
  - Given a payer with 25 paid lines across 4 sites over 3 epochs and 10% failures, when a fetched route fails, then the line is marked failed and the contributor and site cannot claim it.
  - Given a new payer with 5 paid lines, when a fetched route fails, then the fetch is still charged and the app shows how far the payer is from earning the right.
  - Given a payer's failure rate rises to 30%, when the next fetch happens, then it pays on fetch again until the rate falls.

#### F-PAY-06 Withdrawals wait two epochs — `DECIDED`
Source: SPEC §27.1 step 5 (20 Oct); PRD US-003; epoch = 24 h (SPEC §26.1).

- **S-PAY-6.** As a contributor, I want a payer unable to empty its deposit before I claim, so that signed payments are safe.
  - Given a payer requests a withdrawal, when processed, then funds become available two epochs later and the screen shows the date.

#### F-PAY-07 Fund in dollars; the node buys UNB; dollar estimates on screen — `DECIDED`
Source: SPEC §20.1 (19 Oct); PRD US-003, FR-5a; README launch guardrails.
Card or bank transfer (Stripe or an on-ramp partner), USDC on Arc, or USDC from another chain. Auto-buy keeps the deposit above a level the owner sets and can be switched off; earned UNB is used first. Every balance and price shows a dollar estimate at the pool's time-weighted price, labelled as an estimate; the app never promises stable dollar prices. Who runs the card on-ramp is open (Annex A.3).

- **S-PAY-7.** As an agent developer, I want to fund my agents with a card, so that I never buy a token by hand.
  - Given $20 added by card, when my agent needs to pay, then the node buys UNB through the pool, shows the purchase in Activity, and the agent pays from the deposit.
  - Given auto-buy is off, when the deposit is empty, then the agent's fetch is declined with "deposit empty".

#### F-PAY-08 On-chain writes relayed and paid in UNB — `DECIDED` (margin open, NF-11)
Source: SPEC §24.3 (19 Oct), kept by §27.6; PRD FR-42, US-027.

- **S-PAY-8.** As a node owner, I want never to hold USDC for gas, so that I manage one balance.
  - Given a claim to submit, when signed, then a relayer submits it, pays gas in USDC and is reimbursed in UNB from my deposit, shown as its own row in Activity.

#### F-PAY-09 Newcomer onboarding: sponsored first writes, eligibility deposit, trial credits — `DECIDED` (credit recipient open, NF-10)
Source: SPEC §25.1, §26.2 (owner confirmed 19 Oct); PRD US-028, FR-44, FR-46, FR-47. The starter pledge is removed (Annex A.4). Dropping the $5 deposit is proposed only (NF-25).
The first 3 writes per identity are gas-sponsored within $50 a day network-wide; a $5 deposit, kept as the node's own call deposit, makes the identity eligible; trial credits worth $0.10 per identity, non-transferable, usable only for route calls, within $20 a day. Credit-funded calls pay no contributor or website.

- **S-PAY-9.** As a newcomer, I want to make my first call without buying anything, so that I can try the network.
  - Given a new identity with a $5 deposit, when it registers, then its first 3 writes show "sponsored" and its trial credits are spent before the deposit.
  - Given today's sponsorship budget is used up, when I register, then the screen says so and offers the next epoch or a relayed write paid in UNB.

#### F-PAY-10 The split: 60% contributor, 30% website — `DECIDED` for these two shares; remainder Not final
Source: SPEC §27.1 step 5 (20 Oct) and SPEC-PR2 §33.1 #1 (24 Oct) agree on 60 and 30; D51 Annex D keeps the rest open (NF-01). Skill calls: 90% to the author on every version (NF-02 for the rest).

- **S-PAY-10.** As a contributor, I want 60% of every detail fee for my entry, so that my earnings are predictable.
  - Given a passed (or pay-on-fetch) line of 100 units on my entry, when claimed, then I receive 60 and 30 go to the site's escrow.

#### F-PAY-11 Hosted metering: verified successes only, free allowance, credit packs; card payments off — `SHIPPED (live)`
Source: `U6` `engine.ts` `recordUsage`, `chargeCall` (`763ea01`, G23): failed, refused, challenged, `input_required` and policy-denied runs cost nothing; billed once per run id. `src/routes/pricing.tsx` (`b990556`): "Free while we're in beta"; 500 verified calls a month; "After the beta: $10 per 10,000"; 1 credit = $0.001. Quota returns 402 `quota_exceeded` before any upstream call; two credit buckets with a top-up link (G66). Stripe packs $10 / $50 / $200 for 10k / 50k / 200k credits, granted only by a signature-verified webhook whose amount matches the table (`billing/stripe.ts`, `a9336a1`). Cards OFF: `beta.ts` (`604cf2a`) needs `UNBROWSE_PAYMENTS=on`; a user who runs out books a call with the owner. Rendered runs add the renderer's cost as passthrough (G22). 0 payers (MEM f1f422463aeb).

- **S-PAY-11.** As a developer, I want to pay only for calls that worked, so that failures cost nothing.
  - Given a run that ended `input_required` or failed, when usage is read, then it is not counted.
  - Given I used 500 verified calls this month on the free plan, when I run again, then I get 402 `quota_exceeded` and no upstream request is made.
- **S-PAY-12.** As the business owner, I want card payments switchable on without a deploy of new code, so that charging can start the day it's decided.
  - Given `UNBROWSE_PAYMENTS=on`, when a user buys the $10 pack, then 10,000 credits are granted only after the verified Stripe webhook.

#### F-PAY-12 x402 / USDC per-call payment — not shipped (removed)
Source: removed from the hosted service 26 Sep 2026 (`U6` `a9336a1`, "crypto payments move to a separate company"; G48: an anonymous `POST /api/v1/runs` answers 401, not 402); CLI docs "x402 is gone" (`7c4db604`). Older docs and the landing Roadmap's "Built, not live" are stale (C-14). No story: listed so nobody sells it.

#### F-PAY-13 Organisation billing — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `orgs.ts` (`ece2627`, G77): the org pays for all its end users (free allowance then credits, never billed per end user).

- **S-PAY-13.** As an enterprise buyer, I want one bill for all my end users, so that I don't manage thousands of accounts.
  - Given 50 end users under one org key, when they run, then usage draws from the org's allowance and credits.

#### F-PAY-14 Affiliate share on referred purchases — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `deploy/cloudflare/affiliates.js` (`1fc78db`): 20% for 12 months by default, 30-day hold, admin payout marking; console `/app/partner`. Pays nothing while cards are off.

- **S-PAY-14.** As a partner who refers developers, I want 20% of their purchases for a year, so that referring is worth it.
  - Given a referred user buys a $50 pack, when 30 days pass, then $10 shows as payable to me.

#### F-PAY-15 UNB unit facts — `DECIDED`
Source: SPEC §27.6 (1B minted once; no buyback, no price floor, no yield for holding; forfeits burned); SPEC §20.3 (market maker liquidity only, never volume, no coordinated buying); SPEC-PR2 §34.1 #6 (holding pays nothing); treasury time vesting 12-month cliff then 36 months linear (Draft 51 fix 3, Lewis 26 Oct). Launch date, allocation and pool fee are Not final (NF-05–NF-07).

- **S-PAY-15.** As a buyer of route details, I want the token unable to be inflated, so that prices aren't diluted.
  - Given the token contract, when deployed, then supply is 1,000,000,000 minted once with no mint function afterwards.
- **S-PAY-16.** As anyone reading product copy, I want no return promised for holding UNB, so that it isn't sold as an investment.
  - Given any page or screen about UNB, when published, then it states that holding earns nothing.

#### F-PAY-16 Settlement contract (testnet-targeted) — `SHIPPED (built)`, not deployed
Source: CORE `unbrowse-settlement/src/Settlement.sol`, `src/lib/Split.sol` (`4c27f14`, 24 Oct); 45 + 2 tests, commit message reports 47 passed; deploy script targets `arc_testnet`. Implements credits deposits, EIP-712 vouchers, Merkle roots, site escrow claimed after owner binding, burn to `0x…dEaD`. Diverges from the decided design (per-epoch poster, council `approveEpoch`, 7-day timelock, contributor vesting 25% now / 75% over 90 days with clawback, 60/30/5/5): see C-22. README "Not built yet": USDC→UNB deposits, voucher pro-rating, poster-liveness fallback, per-root escrow solvency.

- **S-PAY-17.** As a pilot node runner, I want the contract to match the published rules, so that I'm paid as the paper says.
  - Given the contract before pilot deployment, when reviewed, then it has no council, no admin keys, no per-epoch poster and a split matching the owner's final decision (not true today).

### 3.9 Contributors and rewards

#### F-CON-01 Contributors earn 60% of every detail fee for their entries — `DECIDED`
Source: F-PAY-10; PRD US-010.

- **S-CON-1.** As a contributor, I want to see each entry's earnings, so that I know which routes are worth keeping.
  - Given entries with fetches this month, when I open Earnings, then each shows detail fees earned in UNB with a labelled dollar estimate.

#### F-CON-02 Skill authors earn 90% of each skill call — `DECIDED` for the 90%; remainder Not final (NF-02)
Source: SPEC §27.1 step 5; SPEC-PR2 §33.1 #2; D51 Annex B.

- **S-CON-2.** As a skill author, I want 90% of my skill's calls, so that writing workflows pays.
  - Given a skill call of 10 units, when claimed, then 9 units go to me.

#### F-CON-03 No maintenance chores; earnings kept when a route breaks — `DECIDED`
Source: SPEC §1 (16 Oct: no repair role, no clawback, no grace period), §22 (19 Oct: no earning cap, no held amount, no lapse); PRD US-010 AC. How much of a claim is held back while stake is short depends on NF-04.

- **S-CON-3.** As a contributor, I want what I earned to stay mine when the site changes, so that I'm not punished for drift.
  - Given my entry earned 500 units and then broke, when I claim, then all 500 units are claimable and none is clawed back.

#### F-CON-04 First publisher credit — `DECIDED`
Source: F-LEARN-08, F-REG-01.

#### F-CON-05 Contributor leaderboard from on-chain claims — `DECIDED`
Source: PRD US-023, FR-33 (advisor recommendation adopted, SPEC §18).

- **S-CON-4.** As a newcomer, I want to see who earns from contributing, so that I know it's real.
  - Given the leaderboard, when opened, then identities rank by paid uses that passed, with this month's and all-time earnings computed from on-chain claims, and no stake or holdings column.
  - Given the testnet pilot, when shown, then amounts are labelled test-token.
  - Given no data yet, when opened, then the board is empty, never seeded with sample rows.

#### F-CON-06 Earnings claimed automatically and used for the owner's own agents — `DECIDED`
Source: PRD US-010 (claims batched; "Use for my agents"; cash out to USDC through the pool).

- **S-CON-5.** As a contributor, I want earnings to pay my own agents' calls in one tap, so that I don't trade tokens.
  - Given 200 claimable UNB, when I tap "Use for my agents", then they move into my deposit and are spent before any auto-buy.

#### F-CON-07 Hosted service today: no contributor payouts — `SHIPPED (live)` (current rule)
Source: CLI `docs/whitepaper/paper-vs-product.md` (`origin/main`): "Auto-shared routes carry no payout"; Eden's "mapper share on paid calls, USDC now, UNB later" (22 Oct) is a decision without code (drift ledger). Index-queue bounties are points only and flagged off (`U6` `index-queue/MODULE.md`).

- **S-CON-6.** As a developer whose free workspace auto-shares routes, I want to be told sharing earns nothing today, so that I'm not misled.
  - Given the sharing setting, when shown, then it says shared routes carry no payout in the hosted service.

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

## 5. Non-functional requirements

Rule: a number appears only if it was measured (source and date given) or decided. Targets from the PRD are labelled TARGET and are not results. Anything else is UNMEASURED.

### 5.1 Speed

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Cached route call vs a browser agent | about 67 ms vs about 7.1 s (median) | Measured | SPEC §15; README §1 |
| Mean call time vs browser automation, 94 domains | 950 ms vs 3,404 ms (3.6× mean, 5.4× median) | Measured, paper; not re-run against today's service | arXiv 2604.00694; drift ledger 22 Oct marks it sourced |
| Hosted lean eval, 5 tasks | warm median 1,974 ms vs browse 36,723 ms | Measured 24 Sep 2026 | `U6` `docs/eval/latest.json` |
| Local node replay, browser off (medians) | bsky 383 ms, jsdelivr 362 ms, deps.dev 98 ms, nominatim 67 ms, carousell 160 ms, zara 776 ms | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Local node cached resolve (MCP medians) | 39–206 ms | Measured 26 Oct 2026 | same |
| Local node first learn (median) | bsky 6.0 s, jsdelivr 4.1 s, deps.dev 3.4 s, nominatim 13.6 s, carousell 22.6 s, zara 21.4 s | Measured 26 Oct 2026 | same |
| Core walk behind bot walls | 7–13 s per site | Measured 20 Oct 2026 | CORE `b588665` |
| Core repeat calls on carousell | 12.4 s → 1.3 s → 0.4 s | Measured 20 Oct 2026 (captures gitignored, not reproduced) | CORE `0e4acfe` |
| Self-heal after a site change | cold heal 67 s once, then 2.4 s | Measured 20 Oct 2026 | CORE `be8cd1c` |
| Hosted decision model | about 0.4 s per browser decision | Measured | README §7 |
| Hosted run deadline | default 60 s; 5–300 s by header | Decided in code | `U6` `run-deadline.ts` |
| Hosted scrape deadline | 45 s fail-fast | Decided in code | `U6` G103 |
| Approval wait | 5 minutes, then declined | Decided | PRD US-016 |
| In-app approval answered | median under 15 s | TARGET (UNMEASURED) | PRD §10 |
| Install to first paid detail fetch | under 10 minutes | TARGET (UNMEASURED) | PRD §10 |
| Network detail fetch from holders (3 + hedge) | — | UNMEASURED | — |

### 5.2 Coverage and reliability

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Fresh real sites replayed correctly with no browser | 42 of 100 (prod), 44 of 100 (local) | Measured 23 Sep 2026 | `U6` `docs/eval/sites100-*-latest.json` |
| Public registry size | 641 sites | Measured 26 Oct 2026 | D51 abstract; landing `painted` |
| Public tool sample working | 166 of 200 (83%), 0 false successes; 85% bar not met | Measured 26 Sep 2026 | `U6` `docs/eval/registry-sample-latest.json` |
| Cold benchmark, 269 runs | 71% pass (incl. 51 pass-unverified), 0 false success, p50 135.6 s, p95 600 s | Measured, report 2 Oct 2026 | `U6` `docs/qa/benchmark-harness/results/baseline-2026-09-27_report.md` |
| Bot-walled sites browserless (core) | 11 of 11 | Measured 20 Oct 2026 | CORE `b588665` |
| Hard sites reached, out of 40, by egress path | deck 35, deck-proxy 30, prod3 29, prod 25, codegraff 24, prod2 18 | Measured 29 Sep 2026 | `U6` `docs/eval/egress-ab-*-latest.json` |
| Local node preflight, strict | 9 of 10 (KPI 10 of 10 not met); 9 of 9 walled runs passed | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Local node back-to-back preflights | 3 of 3, 182–189 s each | Measured 26 Oct 2026 | U34 `.harness/merged-test-20261026/RESULTS.md` |
| Unindexed sites, drop-in | 2 of 10 usable (6 of 10 mechanical); agent-fixes branch 5 of 10 usable plus 1 partial, target 8 of 10 not met | Measured 26 Oct 2026 | U34 and AF `RESULTS.md` |
| Judge harness | 19 of 19 on 2 runs | Measured 25 Oct 2026 | U34 `.harness/judge-report.md` |
| Hosted decision model | input filling 16/16; tool choice 10/10 | Measured | README §7 |
| Real agent on carousell through MCP | 4 turns, 34.6 s, $0.16 | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Programmatic sign-up and sign-in success | at least 90% | TARGET (UNMEASURED) | PRD §10 |
| Vault restore on a new device | at least 99% | TARGET (UNMEASURED) | PRD §10 |
| Failed fetches shown "not charged" with a reason | at least 95% | TARGET (UNMEASURED) | PRD §10 |
| Hosted service uptime | — | UNMEASURED | — |

### 5.3 Cost and size

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Tokens per task vs browser agent | 889 vs 181,256 (n = 70) | Measured, paper | drift ledger 22 Oct (sourced) |
| Replay answer size | carousell about 39 tokens; zara about 16.8–17.7k tokens | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| MCP result cap before spilling to a file | 16 KiB | Built (AF branch only) | AF `src/result-spill.ts` |
| Arc write cost | about $0.006 per write | Observed | SPEC §26.2 |
| Sponsored onboarding | first 3 writes, about $0.02; $50 a day budget | Decided | SPEC §26.2 |
| Trial credits | $0.10 per identity; $20 a day budget | Decided | SPEC §26.2 |
| Local node memory, core preflight | summed RSS 3.75–3.83 GB (Chrome 3.53–3.60 GB); 34 engine alone 1.48–1.68 GB | Measured 26 Oct 2026 | U34 `.harness/shaw-testpass.md` |
| Hosted price after beta | $10 per 10,000 verified calls; 500 a month free | Decided in code; not charged (cards off) | `U6` `src/routes/pricing.tsx` |
| Network detail fee | no protocol default; about $0.01 illustrative | Decided (no default); illustration only | SPEC-PR2 §34.1; Draft 51 fix 4 |

### 5.4 Limits and capacity

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Sign-in links | 5 per email, 20 per IP, per 15 minutes; link valid 15 minutes | Decided in code | `U6` `auth.js` |
| Local node API | 100/min global, resolve 20/min, execute 30/min, login 3 per 5 min | Decided in code | U34 `src/ratelimit/index.ts` |
| Replay retries | at most 2, 1–10 s backoff | Decided in code | U34 `src/execution/retry.ts` |
| Hosted free index jobs | 5 a day | Decided in code | `U6` `UNBROWSE_INDEX_PER_DAY` |
| Browser capacity full | queue 30 s, then 503 | Decided in code | `U6` |
| Quarantine | after 3 consecutive failed checks; retire after 14 days | Decided in code | `U6` G106 |
| Epoch; withdrawals | 24 h; 2 epochs | Decided | SPEC §26.1, §27.1 |
| Refund right | 20 paid lines, 3 sites, 2 epochs, ≤ 25% failures | Decided | Draft 51 fix 1 |
| Withholder penalty | off the ring 1, 2, 4 … 32 epochs | Decided | Draft 51 fix 2 |
| Complaints counted | 1 per verified person per route per day | Decided | Draft 51 Annex C |
| Holding toggle off | stops within 1 minute | Decided | PRD US-018 |
| Key threshold | 3 of 5 | Decided mechanism; value labelled proposed (NF-12) | SPEC §27.2; D51 Annex B |

### 5.5 Security and privacy

| Requirement | Number | Kind | Source |
|---|---|---|---|
| Credentials, cookies or sessions leaving a user's device (node) | zero incidents | TARGET (UNMEASURED) | PRD §10 |
| Sensitive headers and vault values in published manifests | 0 and 0 in the demo's scrub check | Measured 25–26 Oct 2026 | U34 `scripts/contingency-demo.sh` |
| Vault leases (hosted) | single-use, expire within a minute | Decided in code | `U6` `vault.ts` |
| Hosted vault zero-knowledge | No: the server can decrypt | Disclosed | `U6` `/security` |
| Telemetry | none from the CLI; opt-in on the node | Decided | CLI `docs/open-source.md`; PRD §8 |
| Telemetry retention (hosted) | counters 60 days, events 90 days | Decided in code | `U6` `telemetry.ts` |

### 5.6 Correctness proofs and tests

| Item | Number | Kind | Source |
|---|---|---|---|
| Economy theorems in Lean | 68 theorems; 510,000 Monte Carlo scenarios, 0 mismatches | Machine-checked, 26 Oct 2026 (on the unmerged Draft 51 branch) | D51 `CHANGES-v51.md` item 10 |
| Settlement contract tests | 45 + 2 test functions; 47 passed | Run 24 Oct 2026 (commit message) | CORE `4c27f14` |
| Local node unit tests | 52 pass, 0 fail | Run 26 Oct 2026 | U34 `.harness/core-merge-report.md` |
| Claim-site distributor tests | 10 pass | Run 22 Oct 2026 | `unbrowse-claim` `7b5bd47` |
| Typecheck as a gate (local node) | not a gate (pre-existing errors) | Known gap | U34 inventory |

## Appendix A. Not final

Everything below is proposed, open, recommended or contested. None of it is a requirement. It is listed so nothing is lost. Each row says why it is not final and what would make it final.

### A.1 Open decisions the owner has to make (contested between two dated decisions)

| ID | Question | Side 1 | Side 2 | Why not final | Source |
|---|---|---|---|---|---|
| NF-01 | What the last 10% of each detail fee pays | 60/30/5/5: contributor / site / buy-and-burn / platform, no holder payout. Steve decided, Lewis approved, 24 Oct 2026 | 60/30/10: contributor / site / holders. Draft 51 keeps it "until the owner decides", 26 Oct 2026; Draft 51 Annex D also lists 60/35/5 | The later paper reopened it; Lewis's 26 Oct decision covered five fixes and said "fee split still open" | SPEC-PR2 §33.1 #1; D51 Annex D "The split"; MEM 9d959a623f0c |
| NF-02 | Split of skill calls and opt-in execute prices | 90/5/5 (author or site / burn / platform), 24 Oct | 90/10 (author or site / holders), Draft 51 | Follows NF-01. The settlement branch `feat/split-60-30-5-5` carves the skill 5% out of the contributor's 60%, a third version | SPEC-PR2 §33.1 #2, §33.5 #2; D51 Annex B |
| NF-03 | Who pays for holding, serving and checking | Nobody, if the holders' 10% goes (24 Oct) | Holders' 10% (Draft 51); failed lines still pay holders under the refund right | Consolidation run lists it as D-holders: under 60/30/5/5, failed lines pay holders 10% but passed lines pay none | SPEC-PR2 §33.5 #1; MEM a27b8723fc31 |
| NF-04 | Form of stake for a node that lists or holds | One refundable entry bond per agent (later "per wallet"), start $10, floor $2, priced by join rate and fraud, capacity grows with clean fees, 14-epoch vesting, 24 Oct | Zero-stake start: nothing locked until an entry earns; half of each claim fills a pledge of max($1, one month of earnings) per entry and max($0.10, one month) per held route, 26 Oct | Consolidation run lists it as D-bond ($10 up front vs $0 start) | SPEC-PR2 §33.2; D51 §4, Annex B; MEM 98293d4fee90, a27b8723fc31 |
| NF-05 | Token supply allocation | 50% pool / 30% treasury / 20% rewards reserve; FDRY airdrop removed, 24 Oct | 50 / 30 / 10% FDRY airdrop (vested 6 to 12 months) / 10% reserve, Draft 51 | Draft 51 Annex B lists the airdrop as Constant without recording a reversal of the 24 Oct removal | SPEC-PR2 §33.1 #5; D51 Annex B |
| NF-06 | Company revenue on trading | Flat 3% of all UNB trading volume is company revenue (Lewis, 24 Oct) | Pool fee 4%, 3% at 20,000 daily agents, earned only by the liquidity Unbrowse supplies (24 Oct); Draft 51: 0.5% pool fee proposed, "4% LP fee on payments is gone" | Same-day conflict flagged in §34.5 and §35.3; Draft 51 adds a third value | SPEC-PR2 §34.1 #3, §35.1 #1, §35.3 #1; D51 Annex B |
| NF-07 | Token launch timing | Token Thu 29 Oct 2026, product Tue 3 Nov 2026 (Steve decided, Lewis approved, 24 Oct) | Mainnet token only after one calendar month of measured outside payers in the closed pilot (Lewis, 26 Oct, nested start) | The later decision implies 29 Oct is off, but the consolidation run still lists it as D-tge for Lewis | SPEC-PR2 §33.1 #7; MEM 9d959a623f0c, a27b8723fc31 |
| NF-08 | The team's 30% | Usage-unlocked treasury (now time-vested, see DECIDED) | Team buys through the dev wallet at launch and locks (said 20 Oct) | Both cannot be true; Lewis to pick (D-team / D1) | SPEC-PR2 §33.5 #6 |
| NF-09 | What prices are denominated in | Dollars, set by the contributor, settled in UNB; client suggests $0.01 per detail fetch (24 Oct, citing Lewis 16 Oct and 22 Oct) | UNB, set by the contributor (owner 18 Oct, spec §17); Draft 51 Annex B says "in UNB" | Both on dated records; no later call resolves it | SPEC-PR2 §34.1 #1–2; SPEC §17; D51 Annex B |
| NF-10 | Who trial-credit calls pay | Only the route's holders (spec §27.6, 20 Oct; Draft 51) | Nobody (24 Oct, with the holders' 10% removed) | Follows NF-01 and NF-03 | SPEC §27.6; SPEC-PR2 §33.4 |
| NF-11 | Relayer margin | 10% over gas (proposed, spec §24.3; Draft 51 Annex B "Proposed") | "A margin", no number (Lewis 19 Oct); counted $0 of company income (24 Oct) | Never set by Lewis | SPEC-PR2 §34.1 #4 |
| NF-12 | Who can claim a seat, and the key threshold value | 3 of 5 (spec §27.2, owner's lean design 20 Oct) | Draft 51 Annex B labels the 3-of-5 value "Proposed" | The mechanism is decided; the number is labelled proposed in the newest paper | SPEC §27.2; D51 Annex B |

### A.2 Proposed, not decided

| ID | Item | Status and source |
|---|---|---|
| NF-20 | Earned-only UNB with proof-of-stake seats: UNB released for paid use, per-seat fee at half the rebuild cost, earned seat bond, insider ban on seats, capped founder share, launch gate of $25k a month from 25 unrelated payers for 3 months | Proposal branch `proposal/earned-unb-2026-10-26` (PR #3), spec §33 there: "nothing here is decided" |
| NF-21 | Design-variable recommendations: release in dollars of UNB not a fixed rate, randomness-drawn seat positions, all-or-none seat assignment, 5% upkeep share, verified-payer gate, etc. | Branch `analysis/design-variables-2026-10-26`, `notes/design-variables.md`: "Nothing here is decided" |
| NF-22 | Private payments: stage 2 anonymous shielded-note mode after the pilot, stage 3 zero-knowledge records | SPEC §31 "proposed 2026-10-24"; D51 Annex D |
| NF-23 | Bounties for missed requests (requester-funded escrow, optional treasury match) | Lewis's idea, taken out of the rules in Draft 51; D51 Annex D, with red-team findings S4 and S4b against it |
| NF-24 | 5% exploration share for newcomers on gaps | D51 Annex D (the "gaps only" rule is decided; the 5% is not) |
| NF-25 | Drop the $5 eligibility deposit | D51 Annex D |
| NF-26 | Proofs of origin (TLS proofs) for failure reports | D51 Annex D |
| NF-27 | Welcome pack once per verified person, replacing first-come daily budgets | SPEC §29.5; D51 Annex D "Still proposed" |
| NF-28 | Contributor re-publishes a dead route as a new version to move it to a new holder set | SPEC §29.2; D51 Annex D "Still proposed" |
| NF-29 | Agent caps reserved against the deposit (over-signing fix) | SPEC §28.2 #3, §29.3; D51 Annex D |
| NF-30 | Credit crowd-out fixes (personhood, lottery, pay holders only after the newcomer pays) | SPEC §28.2 #5; D51 Annex D |
| NF-31 | Staked independent checking (if it ever returns): checker stake ≥ max($10, 1.5 × value of verdicts over 30 epochs) | SPEC §30.8; D51 Annex D |
| NF-32 | Retroactive funding of public goods from leftover reserve after 24 months | D51 Annex D |
| NF-33 | Site-level rules beyond floor, execute price and opt-out | D51 Annex D |
| NF-34 | DNSSEC proof of domain control for site escrow; `setSitePolicy` | SPEC §27.8 "proposed, owner to confirm"; carried into Draft 50 without a recorded owner decision |
| NF-35 | Settlement `registryHead` running hash for snapshot checks; receipt `servedBy`; `claimBatch` | SPEC §27.8 proposed; registry-on-chain-logs itself replaced by free listing (Draft 50/51) |
| NF-36 | Competition-based entry ($0 entry, 50% holdback into the bond, $0.50/day unbonded capacity) | Proposal file `/home/deck/work/launch-2026-10-26/proposal-competition-entry-2026-10-25.md`, MEM 6cad95242ffc: "not decided" |
| NF-37 | Paid plan for logged-in access (3 connected accounts free, then a monthly price per connected account) | Lewis chose the direction 12 Oct (MEM 1ab64368f3b2); built in unbrowse6 PR #623, still open, not deployed (MEM f1f422463aeb). Not shipped |
| NF-38 | Subscription: monthly dollar plan for a daily allowance of detail fetches | D51 Annex D "Open, no proposal yet" |
| NF-39 | Enclave handoff and zkTLS proofs for signed-in calls | PRD M4, Phase 2; D51 §8 offers TLS proofs "as an option"; not built |
| NF-40 | Rate-limiting nullifiers (RLN) for private quotas | SPEC §7.2, later: removed with the quota (§7d) |
| NF-41 | Arc Privacy Sector holding route keys | SPEC §25.5 "Future option, not planned" |
| NF-42 | Payouts to an email through Privy | SPEC §15 "design"; PRD FR-7b "planned" |
| NF-43 | Wallet and Privy sign-in on the website (SIWE) | SPEC §10, PRD FR-1b: "planned"; today's site uses an email magic link |

### A.3 Open, with no proposal yet

From D51 Annex D and SPEC-PR2 §36.2 / §37.2:

- Treasury and reserve governance: beneficiaries and release controls; the early partner's 0.5% (if confirmed, from the treasury, vested, disclosed with the partner named).
- Funding development while the network is small.
- The reserve after 24 months.
- Rating weights and decay; fallback depth; description length limit; UNB decimals.
- Whether a write's receipt line passes only after its read-back confirms the change (spec §27.8) or the read-back feeds only the rating (Draft 51).
- Domains without DNSSEC: how they prove control.
- Key re-deals: who runs and pays for them; whether a closer new holder displaces a sitting one.
- Paying index nodes and peer relays.
- Liquidity lock period; the founder's position; promotion rules beyond "no coordinated buying".
- Launch venue (Uniswap v4 pool; launchpad among Argus, Doppler, Uniswap tooling).
- ERC-8004 rating tag: `verdict` (Draft 51) or `rating` (Phase 1 spec).
- Buying UNB by card: whether Unbrowse runs an on-ramp, which partner and regions; who holds the dollar balance; default deposit level and slippage limits.
- Very personal sites (banking, health): publish signed-in routes by default, or ask the owner first.
- The fraud proof for "a credential in a body": how the contract decides it mechanically.
- Node app working-document conflicts: a daily cap per agent key and a receipt kind `outcome` (PRD) versus one cap with an expiry and line kinds detail / skill / execute (Draft 51). Draft 51's version stands unless the owner changes it.
- Node app choices: default caps; how the wallet explains price risk; how the app warns a payer near losing the refund right; operator recruitment; near-duplicate threshold; recovery guardians; first desktop platforms.
- Bot challenges against paying sites 30%, Web Bot Auth and credible neutrality; whether to disclose the node's browser settings.
- Legal scope: the Singapore opinion on the public sale, paying in the token, the pool fee, the airdrop, card payments, the market maker, delegation-like top-ups, the 5% burn and 5% platform share.
- Arc facts not yet confirmed from primary sources (validator admin, USDC roles, pause effect on gas, base-fee destination).
- `formal/UnbEconomy.lean` still models UNB-count prices (`dollar_cost_follows_price`).
- Bond after a crash (a posted UNB bond's deterrent shrinks when UNB falls).
- What counts as an audited payer (KYC, attestation or link analysis).
- Vesting length 14 vs 30 epochs.
- Fake-failure takeover not fixed by any bond (sim E3: 240 fake failures a day take the best entry from 96% to 2% of picks); the decided one-person-one-complaint rule is the current answer.

### A.4 Removed (were once decided, now superseded)

Kept so no one re-adds them by mistake. Each was removed by a later dated decision.

| Removed item | Removed by |
|---|---|
| Repair as a role, paid indexing jobs, bounties as protocol jobs, ERC-8183 jobs, 90-day escrow, grace period, clawback | SPEC §1 (16 Oct) |
| Per-call protocol price | SPEC §5 (16 Oct): search free, details paid, execution free unless site opts in |
| Breadth quota, free allowance 500, $5 breadth deposit, breadth stake, warm-up, RLN quotas | SPEC §7d (16 Oct) |
| Hosted node, hosted client, Unbrowse bootstrap list, launch activation rule (25 operators, 10% cap) | SPEC §8, §8.1 (16 Oct), §23 (19 Oct). Note: a hosted browser sold in dollars returns as the outer layer on 26 Oct (DECIDED, see F-OPS-04) |
| USDC payouts by default | SPEC §15 (18 Oct) |
| Earning cap, $50 free allowance, held earnings, lock-don't-lapse | SPEC §22 (19 Oct) |
| Panel weight cap, own-stake minimum for delegation, per-payer rating cap | SPEC §23 (19 Oct) |
| Checkers, replay panels, verifier stake, juried disputes, epoch posting, posting bonds, commit-reveal seeds, cost floor c_net, replay floor ρ, reserve top-ups, availability challenges, ERC-8004 Validation Registry, failed-call cap, published breadth signal, delegation in the protocol | SPEC §27.5 (20 Oct) |
| Phone approval app | SPEC §3 D1 amended; PRD US-016 (no phone app in Phase 1) |
| "Never solves CAPTCHAs", "never forges what a browser would report" | SPEC §32 (24 Oct) |
| Treasury unlock on paid-volume milestones ($100k / $1M / $10M) | Draft 51 fix 3, Lewis 26 Oct (time vesting) |
| 14-epoch demotion of under-staked entries (stake affecting the default pick) | Draft 51 fix 5, Lewis 26 Oct |
| $10 starter pledge lent by the reserve to every newcomer | Draft 50 (zero-stake start) and SPEC-PR2 §33.4 (bonds lent only to named partners): both later records remove it |
| Per-entry commit and reveal on chain; reveal events carrying descriptions; registry built from chain logs | Draft 50/51 free listing with Merkle roots (Lewis 26 Oct framing; Draft 51 fix 5 approved) |
| Unconditional "pay only for uses that passed" for every payer | Draft 51 fix 1, Lewis 26 Oct: an earned refund right |
| Bounties as a rule | Draft 51 (moved to Annex D) |

## Appendix B. Contradictions found

Rule applied: the later dated decision wins. Where the later record only reopens a question, the item is listed as Not final (Appendix A.1).

| # | Topic | Earlier record | Later record | Resolution in this PRD |
|---|---|---|---|---|
| C-1 | Fee split | 60/30/10, staging spec §27 and PRD (20–21 Oct) | 60/30/5/5 decided 24 Oct (PR #2); Draft 51 reopens it 26 Oct | Not final (NF-01). Decided part: 60% contributor, 30% site |
| C-2 | Stake form | Per-route pledges scaled to earnings, staging spec §30 (21 Oct) | One entry bond per agent (24 Oct) vs zero-stake pledges filled from claims (26 Oct) | Not final (NF-04). Decided part: stake never ranks, never confiscates earnings, call-only nodes stake nothing, fraud forfeits are burned |
| C-3 | Hosted service | "No hosted client", "Unbrowse runs no service on the network path" (spec §8.1, 16 Oct; PRD §6) | "The network starts nested inside the hosted browser, sold in dollars" (Lewis 26 Oct) | Later wins: the hosted browser is the outer product; the protocol itself still has no Unbrowse-only role |
| C-4 | Token timing | Token 29 Oct, product 3 Nov (24 Oct) | Token only after one measured month of outside payers (26 Oct) | Not final (NF-07); the pilot-first order is decided |
| C-5 | Treasury unlock | Paid-volume milestones (spec §14, 18 Oct; tightened to unlinked audited payers 24 Oct) | Time vesting: 12-month cliff, 36 months linear (Lewis 26 Oct) | Later wins: time vesting (DECIDED) |
| C-6 | FDRY airdrop | 10% airdrop (spec §11.3, 17 Oct); 5–7% (MEM, 15 Oct) | Removed into the reserve (24 Oct); kept as Constant in Draft 51 (26 Oct) | Not final (NF-05) |
| C-7 | Pool fee | 4% (16 Oct) → 0.5% (18 Oct) | 4%→3% and a flat 3% company take (24 Oct); 0.5% proposed again (Draft 51) | Not final (NF-06) |
| C-8 | Price unit | Dollars (16 Oct) → UNB (18 Oct) | Dollars settled in UNB (24 Oct); UNB (Draft 51) | Not final (NF-09) |
| C-9 | Failed calls | Pay only for passed uses, for everyone (spec §27, PRD FR-6) | Earned refund right: new payers pay on fetch (Lewis 26 Oct) | Later wins (DECIDED, F-PAY-05) |
| C-10 | Registry | On-chain commit/reveal, registry rebuilt from chain logs (spec §25.3) | Free off-chain signed listings plus Merkle roots (26 Oct) | Later wins (DECIDED, F-REG-01) |
| C-11 | Under-staked demotion | Lose default pick after 14 epochs to a staked rival within 0.05 (spec §30.3, PRD FR-53) | Removed; stake never affects a pick (Lewis 26 Oct) | Later wins |
| C-12 | Starter pledge | $10 lent to every newcomer (spec §26.2, PRD US-028) | Retired (Draft 50) / partner-only lent bonds (24 Oct) | Removed |
| C-13 | Public speed claims | "100× faster. 1000× cheaper." as the lead (spec §15, 18 Oct) | Draft 51 standing decision: not used in the paper; landing `painted` branch drops "any site" | Use measured figures only (§6 of this PRD) |
| C-14 | x402 | "Built, not live" (README §20, landing Roadmap); x402 $0.001 a call in older docs | x402 removed from the hosted API (`unbrowse-ai/unbrowse` 7c4db604, docs: "x402 is gone"); unbrowse6 GATES G48 | x402 is not a shipped payment path; see F-PAY-12 |
| C-15 | Licence | Apache-2.0 on the checked-out landing page | MIT client (`LICENSE` in `unbrowse-ai/unbrowse`; landing `painted` branch) | Client is MIT (SHIPPED); node/settlement licence open |
| C-16 | Registry size | 703 sites (13 Oct) | 641 sites (26 Oct, Draft 51 and landing `painted`) | Use 641 (26 Oct); the landing page fetches the live count |
| C-17 | Windows cookie sync | Documented as supported (`docs/cli.md`) | Chromium key on Windows returns null (`packages/cli/src/cookies.ts` `windowsKey`) | Not shipped on Windows for Chromium; Firefox only |
| C-18 | Vault backup target | Landing page: "or an Unbrowse bucket" | PRD US-013: "Unbrowse offers no backup storage" | PRD wins (no Unbrowse storage) |
| C-19 | Agent key cap | "Daily cap" (PRD US-004) | One cap with an expiry (Draft 51 Annex D) | Draft 51 stands unless the owner changes it (Annex A.3) |
| C-20 | Settlement contract audit | Landing Roadmap: settlement "audited" | No audit evidenced anywhere read; claim repo says contract "UNAUDITED" | Treat as not audited |
| C-21 | Holder 10% on the landing site | Landing "Where $1 goes": 60/30/10, "split is a constant the contract can't change" | Split open (NF-01) | Landing copy is ahead of a decision |
| C-22 | Settlement contract shape | Decided design: no epochs to post, direct claims, no council, no admin keys, earnings never clawed back (SPEC §27.1, §27.5, §22; README §17) | Built contract CORE `Settlement.sol` (`4c27f14`, 24 Oct): per-epoch poster, council `approveEpoch`, challenge window with dispute bonds, 7-day timelock, 60/30/5/5 split with the skill 5% taken from the contributor's 60%, contributor claims 25% at once and 75% vested over 90 days with clawback of the unvested part | Design wins; the contract must be changed before any pilot deployment (S-PAY-17). Contract is SHIPPED (built) only as code, not as the decided rules |
| C-23 | Zero-knowledge "Private vault" | CLI `docs/logins-and-vault.md` and whitepaper page `credential-sovereignty.md`: Private vault "rolling out" (keys derived in the browser) | Removed 26 Sep 2026 (`U6` `AGENTS.project.md`); `/security`: "It is not a zero-knowledge vault"; the server can decrypt | Removed. Hosted vault is server-sealed (F-AUTH-04); only the node design keeps logins off Unbrowse's servers (F-AUTH-12). The two docs are stale |
| C-24 | CAPTCHA handling in the hosted service | Hosted skill text (`U6` `skill/SKILL.md`, `fa6d809`): "Do not bypass CAPTCHA, MFA or human verification"; core `unbrowse-map` skill: "no stealth, no fingerprint spoofing, no captcha solving" | `U6` `browse/captcha.ts` (`ece2627`) solves Turnstile, reCAPTCHA v2, hCaptcha and DataDome through 2Captcha whenever `TWOCAPTCHA_API_KEY` is set; core has `SolverMint` (paid CapSolver), `solver-env.js`, `fingerprint-noise.js`. SPEC §32 (24 Oct) requires disclosure | §32 wins: disclose. The skill texts must be corrected; whether the key is set in production is not in the repo (UNMEASURED) |
| C-25 | Hosted deploy approval | `U6` `AGENTS.md`: standing owner approval to ship | `U6` `AGENTS.project.md`: standing approval revoked; deploys need an explicit request | Later wins: explicit promote only (F-OPS-06) |
| C-26 | Local node engine default | CORE-MERGE-BRIEF (25 Oct): default to core only if it passes 10 of 10, else the 34 engine | Test pass 26 Oct: 9 of 10; `DEFAULT_ENGINE` is still `"core"` (U34 `src/core/engine.ts`) | Open for Lewis (finding D2 in `shaw-testpass.md`); listed so the demo build is not called "10/10" |
| C-27 | Split in older code | June open-core docs: 50/35/15 platform / indexer pool / domain owner (pre-June `docs/HOW_UNBROWSE_PAYS.md`); `U6` `web4/types.ts` PARAMS: $0.01 fee split site $0.005 / indexer $0.004 / platform $0.001 | 60/30 decided parts (20 and 24 Oct) | Old code defaults are superseded; not used anywhere in this PRD |
| C-28 | "Draft 51 fix" numbering | `CHANGES-v51.md` numbers the five fixes as items 2–6 (item 1 is the Ostrom mapping, item 7 disputes) | MEM 9d959a623f0c lists the five as refund right, seats, vesting, nested start, stake removed from picks | This PRD uses fix 1–5 in the memory's order; see §0 |

## Appendix C. Glossary in plain words

| Word | Meaning |
|---|---|
| Route | A recipe for calling a website's own internal API for one job: which URL, method, parameters and headers, and what comes back. Not a copy of any data |
| Entry | One published version of a route by one contributor. Several entries can compete for the same route |
| Route details (body) | The part of an entry an agent needs to run it: header recipes, response schema, extraction rules. Encrypted; released only when paid for |
| Detail fee | What an agent pays to fetch an entry's details once. It may cache and reuse them while that version works |
| Execute price | A per-call price a website may set for running a route on its domain, only if it opts in |
| Skill | A multi-step workflow built on routes, fetched by its own skill call |
| Node | The Unbrowse CLI, SDK or desktop app an agent or person runs. It learns, pays, calls, earns and, optionally, holds routes for others |
| Light mode | A node that searches, pays and learns but stores and serves nothing |
| Holder / seat holder | A node that stores a route's encrypted details and one of five pieces of its key |
| Key shares, 3 of 5 | The route's key is split into five pieces; any three unlock it |
| Contributor | The node whose agent learned and published an entry |
| Site escrow | The website's share of every detail fee for its routes, held until the site proves it owns the domain and claims it |
| Voucher | A running payment note an agent key signs: who pays, how much in total so far, and a Merkle root over each use's receipt |
| Receipt line | One use inside a voucher: which entry, what kind, how much, passed or failed |
| Direct claim | A payee taking its share from the Settlement contract by showing a receipt line and the payer's signature |
| Refund right | A payer's earned right not to pay for a failed use, once it has a record of paid use |
| Settlement contract | The on-chain rules on Arc: deposits, vouchers, claims, stake, relayed writes |
| Arc | Circle's blockchain; gas is paid in USDC |
| UNB | The network's token: 1,000,000,000 minted once. Holding it earns nothing |
| Auto-buy | The node buying the UNB it needs from the owner's dollar balance, so the owner never trades the token |
| Relayer | Any node that submits another node's signed on-chain write, pays the USDC gas, and is paid back in UNB |
| ERC-8004 | A standard for agent identity and reputation on chain. One identity per wallet |
| Agent key | A key the wallet authorises for one agent, with a spending cap and an expiry |
| Vault | Where logins, passkeys, 2FA seeds and sessions live. On the user's device in the design; server-side in today's hosted service |
| Session | A live signed-in state (cookies, tokens) for one site |
| Protected route | A route on a site behind bot protection; its calls go out from the calling node's own browser context |
| Fallback | When the best entry fails, try the next best, then the browser |
| Drift / self-heal | A site changes its API; the node re-walks the page, recomputes the chain and retries once |
| Epoch | 24 hours, used only for timing |
| Pilot | A closed, unannounced test on Arc testnet with a test token, before any mainnet token |
| Hosted service | Today's Unbrowse at unbrowse.ai: a company-run registry, cloud browser and vault, sold with an API key |
| LIVE / BUILT / DESIGN | Runs in production / exists as tested code, not deployed / specified only |

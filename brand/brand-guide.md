# Unbrowse — Brand & Marketing Guide

**Version 1.1 · 24 October 2026 · Aligned with Phase 1 Spec Draft 46, Economy Draft 42, the Identity Design Note, the Node App PRD and Whitepaper Draft 55 (all 24 Oct 2026). Numbers follow `CANON-2026-10-24.md`.**

---

## 1. Brand Foundation

### The Core Insight
Every AI agent that uses a website opens a browser, renders the page, and reads it with a model—and then the next agent does it all over again. Yet every modern website already has an API: the internal HTTP routes its own front end calls. **Unbrowse learns that route once and lets any agent call it directly.**

### What Unbrowse Is
**A shared, verified map of the web's internal APIs.**
- **Every agent runs a node.** A person's browser or an agent's CLI/SDK is a node. Nodes learn routes while browsing, publish them to an append-only log, hold encrypted route details and threshold key shares (3-of-5) by choice, and relay for home nodes. When no route fits, the agent drives the browser itself through its node and the route is mapped on the fly.
- **One app, three jobs on the user's machine:**
  1. **The Node** — maps routes while browsing, serves encrypted bodies, and runs the user's signed-in calls locally.
  2. **The Wallet** — passkey-rooted smart wallet holding a UNB deposit in the Settlement contract for agent vouchers (funded in dollars; the node buys UNB automatically) and receiving UNB earnings.
  3. **The Vault** — local password, passkey, and session manager where agents see credential references only, never secrets.
- **Unbrowse writes the open-source software; the network runs on people's nodes.** Unbrowse runs no service on the network's path; the contracts have no admin keys, and the Settlement contract is active from deployment.

---

## 2. Positioning & Messaging Hierarchy

### One-Line Taglines
- **Primary (Descriptive):** A shared, verified map of the web's internal APIs.
- **Developer / Action:** Don't spin up a browser when the site already has an API.
- **Speed & Cost Hook:** ~100× faster when cached. ~39× cheaper than browser agents.
- **Network Principle:** Every agent runs a node. Search is free, route details cost about a cent a fetch, and calls run directly from your machine.
- **Identity & Privacy:** Secrets never travel; only signed requests and their results do.

### Elevator Pitches by Audience

#### 10-Second Pitch (All Audiences)
Every modern website already has an API—the one its own pages call. Unbrowse is an open protocol and local node where agents learn those internal routes once and call them directly in milliseconds instead of driving a headless browser for seconds.

#### 30-Second Pitch (Agent Developers & Builders)
85% of the sites agents need have no official API, and fewer than 5% of top sites run an MCP server. Driving a headless browser takes ~7.1 seconds and costs ~$135 per 1,000 tasks. Unbrowse lets your agent search a shared map of internal web routes for free, fetch a route recipe at a price its contributor sets (the client suggests $0.01 a fetch, about $0.002 a use when the details are reused), and call the site's API directly in ~67 ms when cached (or 950 ms live—3.6× faster across 94 domains). If a route breaks, the client automatically falls back to the next-best entry, and you never pay for details whose call failed.

#### 30-Second Pitch (Node Operators & Contributors)
Install the Unbrowse app and your browser becomes part of the network. As you or your agents browse, your node indexes internal API routes, encrypts their details into 3-of-5 threshold key shares, and publishes them. Whenever an agent anywhere fetches your route's details, you earn **60%** of the detail fee in UNB, the website earns **30%** (held in escrow for its domain), **5%** buys and burns UNB and **5%** goes to the platform. Skills you write earn **90%** of each skill call. Listing or holding needs one refundable entry bond per agent, priced by the network (proposed start $10); holding routes is unpaid for now (open).

#### 30-Second Pitch (Security & Privacy-Conscious Users)
Your root identity is a single hardware-backed passkey—no seed phrase. It derives separate keys for your wallet and your encrypted vault via WebAuthn PRF. Live cookies and website passkeys stay on your home node; remote agents receive only credential references and send signed requests through an encrypted relay. Big payments, unknown amounts, or cross-site signed-in data wait for your approval in the app.

---

## 3. Canonical Numbers & Proof Points

Always use these exact figures from the canonical sources (`launch-2026-10-26/CANON-2026-10-24.md`, `notes/unb-spec.md` §33–§37, Whitepaper Draft 55). Detail fees are a free market in dollars with no protocol default; quote **$0.01 a fetch** only as the client's suggested default. $0.001 and $0.0001 appear only as comparison rungs in a price ladder, never as the price.

| Metric | Canonical Value | Context / How to Cite |
| :--- | :--- | :--- |
| **Speed (cached)** | **~100× faster** (`67 ms` vs `7.1 s`) | Unbrowse cached median (`67 ms`) vs. browser automation (`7.1 s`) on the same task (GitHub trending repos). |
| **Speed (live mean)** | **3.6× faster** (`950 ms` vs `3,404 ms`) | Mean live route execution across 94 domains vs. browser automation [Tham, Garcia, Hahn, arXiv:2604.00694]. |
| **Cost per 1,000 tasks** | **~$3.50** (**~39× cheaper**) | ~$2 of route details (at the suggested $0.01 a fetch, reused 5 times; reuse assumed, not measured) + ~$1.50 model reading ~500 tokens of JSON. Compare against **$135** for a browser agent (~39×) and **~$47** for a scraping API + model (~13×). |
| **Tasks per $100** | **~28,600 tasks** | Compare against ~2,100 tasks for scraping API + model, and ~740 tasks for a browser agent. |
| **Web API coverage gap** | **85%** have no official API | Survey of 425 sites agents use; only 37 of 726 reachable sites in the Tranco top 1,000 ran an MCP server (1 Oct 2026). |
| **Live public registry** | **633 sites** (a start) | Live public registry count as of 22 October 2026. Browserless success on a fresh site: **42 of 100** (September 2026). |
| **Pricing steps** | **Search: Free** · **Details: Paid** · **Run: Free*** | Contributors price route details in dollars, free market, no protocol default; the client suggests `$0.01` a fetch; every payment settles in UNB. *Running the route is free unless the website opts in to an execute price. |
| **Detail fee split** | **60% / 30% / 5% / 5%** | **60%** route contributor · **30%** website escrow (claimed via DNS) · **5%** bought and burned · **5%** platform. No holder payout. |
| **Skill call & opt-in execute split** | **90% / 5% / 5%** | Skill call: **90%** skill author · 5% burn · 5% platform. Execute price (verified site opts in): **90%** website · 5% burn · 5% platform. |
| **UNB supply** | **1,000,000,000 UNB** | Minted once at launch; nothing minted after. 5% of every fee is bought and burned. Holding UNB earns nothing: stake to verify, earn from usage, no passive yield. |
| **UNB allocation** | **50 / 30 / 20** | **50%** public pool · **30%** treasury (team and investors), unlocked at paid-volume milestones from unlinked, audited payers · **20%** rewards reserve (onboarding only; includes the 10% once planned for FDRY). No FDRY airdrop. |
| **Entry bond** | **One per agent, ~$10 to start** | Refundable, priced by the network (floor $2; rises with join rate and proven fraud). Needed only to list or hold routes; callers and websites bond nothing. Stake never ranks routes. |
| **Pool fee & wash cost** | **4% per trade** (3% at 20,000 daily agents) | Paying your own route from another wallet loses at least 40% of every fake fee on a site you don't own, at least 10% on your own site, and buys no ranking. |
| **Launch** | **Settlement active from deployment** | No operator threshold and no launch switch; a closed testnet pilot comes first. Token launch planned Thu 29 Oct 2026, product launch Tue 3 Nov 2026. |
| **Bot challenges** | **Disclosed** | The reference implementation can pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Say so when asked; never claim otherwise. |

---

## 4. Voice, Tone & Strict Terminology Guardrails

### Voice Principles
1. **Plain, concrete, and mechanical.** Explain *how* a mechanism works in short, active sentences. Avoid hype words ("revolutionary", "supercharge", "next-gen Web3 AI", "autonomous economy").
2. **Honest about status and limits.** Distinguish what is **Live** today (hosted registry with 633 sites, browser capture, credential reference vault) from what is **Built** (extension relay, x402 admission) and what is **Design** (on-chain settlement, threshold shares, passkey PRF vault). State limitations plainly (e.g., walled sites remain hard; slow copying over many epochs is slowed, not impossible).
3. **Diagram labels stay 1–4 words.** Keep visual callouts immediate and scannable.

### Strict Terminology Rules (`notes/unb-spec.md` & `notes/parties.md`)

| Always Use | Never Use | Why |
| :--- | :--- | :--- |
| **"search"** (free), **"route details"** / **"the details"**, **"detail fee"**, **"running the route"** / **"executing"**, **"execute price"** (site opt-in) | "per-call protocol fee", "every call pays" | Agents pay when fetching route details (reusable within a task), not on every execution unless the site opts in. |
| **"You never pay for details whose call failed; search and running the route are free."** | Unqualified "failed calls are free" without noting the detail-fee mechanism | Vouchers charge only uses that passed the caller's check; a failed line can't be claimed. |
| **"Contributors set prices in dollars; the client suggests $0.01 a fetch"** | "protocol default price", "illustrative $0.0001", "prices set in UNB" | There is no protocol default. Prices are a free market in dollars; every payment settles in UNB. |
| **"Natural selection of an append-only log"** / **"index as you work"** | "Repair role", "repair bounties", "paid indexing jobs", "ERC-8183 jobs", "leases", "90-day escrow", "clawbacks" | Broken routes simply stop winning calls; the client falls back to the next-best entry, then the browser. |
| **"Contributors price bulk buying"** | Any protocol anti-copy limit, breadth stake or free allowance | There is no protocol anti-copy limit (removed 16 Oct 2026); contributors set their own price schedules. |
| **"Unbrowse writes the software; the network runs on people's nodes."** / **"Every agent runs a node (or a node in light mode)."** | "Unbrowse runs a hosted node / fallback store / key server / council / first poster" | Unbrowse runs no service on the network's path; the Settlement contract is active from deployment with no operator threshold. |
| **"One refundable entry bond per agent"**, **"60 / 30 / 5 / 5"**, **"no holder payout"** | "per-route pledges", "55 / 30 / 5 / 10", "60 / 30 / 10", "10% to holders / nodes", "verifier panels", "stake-to-earn" | Per-route pledges, the holders' 10% and verifier panels were removed (spec §27, §33); holding UNB pays nothing. |
| **"It can pass bot challenges without a person"** | Any denial that it passes bot challenges, uses a solving service or presents a browser-like handshake | Disclosed 24 Oct 2026 (spec §32): it can, including through a third-party solving service. |

### Channel-Specific Disclosure Rules (`notes/parties.md`)
1. **Public Website & Public Social Marketing:** Do **not** name Arc or Circle on the public marketing site. Refer to "the chain", "the Settlement contract", "on-chain deposit", and "smart wallet".
2. **Whitepaper, Technical Specs & Shared Docs:** May name **Arc**, **Circle Modular Wallet**, **Circle Gas Station**, **Circle Gateway**, and **ERC-8004**.
3. **Never State Internal Business Strategy Publicly:** Never write in public materials that the goal is to "commoditise/kill scraping APIs or RPA" or that a mechanism exists to "push UNB up". Public framing is always user value: fast, cheap, verified direct API calls, fair market pricing by contributors, and open-source nodes.

---

## 5. Visual Identity System

Unbrowse operates across two deliberate visual surfaces:
1. **Dark Product Surface (`prd/mock2/app.css`)** — Used for the Node desktop/mobile app, developer documentation, marketing website, and dark social cards. Precision dark carbon (`#0a0a0b` / `#131315`) paired with periwinkle-indigo (`#8b9cff`) and live emerald (`#4ade80`).
2. **Light Editorial Surface (`src/paper.css`)** — Used for the Whitepaper, Phase 1 Spec, Economy Paper, Investor Memo, and formal research PDFs. Crisp archival paper (`#ffffff` / `#f4f6fa`) paired with deep ink (`#16181d`) and cobalt (`#1f4fd6`).

### 5.1 Logo & Brand Mark
- **The Mark (`brand/assets/logo-mark.svg`):** A rounded squircle (`rx: 6px` at `22px`, or `27.3%` corner radius) filled with a `140deg` linear gradient from `#a9b6ff` to `#5b6cff` and a `1px` inner highlight (`rgba(255,255,255,0.15)`). Inside sits the route-bypass glyph: two endpoint nodes connected by a direct orthogonal path, bypassing the outer corner dots.
- **Wordmark:** Set in **Inter SemiBold (600)** with `-0.025em` tracking, sentence case (`Unbrowse`). Never set in all-caps (`UNBROWSE` is reserved for monospace kickers only; `UNB` is the token ticker).
- **Clear Space:** Minimum clear space around the lockup equals `0.5×` the height of the mark on all sides.

### 5.2 Color Palette

#### Dark Product Surface (App, Web, Developer Marketing)
| Role | Token | Hex / Value | Usage |
| :--- | :--- | :--- | :--- |
| **Canvas** | `--unb-bg-canvas` | `#050506` | Outer page backdrop |
| **Window** | `--unb-bg-window` | `#0a0a0b` | Main app window & primary dark banner background |
| **Sidebar** | `--unb-bg-sidebar` | `#0d0d0f` | Navigation rail & secondary panels |
| **Card** | `--unb-bg-card` | `#131315` | Primary data cards, metric blocks, list containers |
| **Card Elevated** | `--unb-bg-card-elevated` | `#18181b` | Site glyphs, badges, hover states, nested wells |
| **Hairline** | `--unb-line-subtle` | `rgba(255,255,255,0.07)` | Card borders, table dividers (`0.11` for interactive buttons/chips) |
| **Primary Ink** | `--unb-ink-primary` | `#ededef` | Headlines, primary numbers, active navigation |
| **Muted Ink** | `--unb-ink-muted` | `#8b8b93` | Body copy, subtitles, secondary labels |
| **Dim Ink** | `--unb-ink-dim` | `#5c5c64` | Table headers, breadcrumbs, footnotes, disabled states |
| **Brand Accent** | `--unb-accent` | `#8b9cff` | Charts, active toggles, accent chips, key highlights |
| **Accent Wash** | `--unb-accent-wash` | `rgba(139,156,255,0.12)` | Chip backgrounds (`border: rgba(139,156,255,0.35)`) |
| **Positive / Live** | `--unb-status-live` | `#4ade80` | Live node dot (with `0 0 8px rgba(74,222,128,0.6)` glow), pass rates, positive deltas |
| **Warning** | `--unb-status-warn` | `#f5b84b` | "Needs bond", "Losing ground", built-not-live indicators |
| **Negative** | `--unb-status-neg` | `#f87171` | Broken routes, failed checks, forfeited bond |

#### Light Editorial Surface (Papers, Memos, Print)
| Role | Token | Hex / Value | Usage |
| :--- | :--- | :--- | :--- |
| **Paper** | `--unb-paper-bg` | `#ffffff` | Page background |
| **Wash** | `--unb-paper-wash` | `#f4f6fa` | Abstract callout box, diagram node fills, KPI boxes |
| **Ink** | `--unb-paper-ink` | `#16181d` | Body text, headings, primary diagram strokes (`#14161b` in memos) |
| **Muted** | `--unb-paper-muted` | `#5d6370` | Subtitles, captions, bylines, secondary diagram text |
| **Rule** | `--unb-paper-rule` | `#d9dce2` | Table cell borders, figure rules (`#e3e6eb` in memos) |
| **Editorial Accent** | `--unb-paper-accent` | `#1f4fd6` | Kickers, section numbers, abstract left border, settlement diagram lines |
| **Status: Live** | `--unb-tag-live-*` | BG `#e5f4ea` / FG `#1c6b38` | Features live in production |
| **Status: Built** | `--unb-tag-built-*` | BG `#fdf2dc` / FG `#8a5a00` | Built in code, off in production |
| **Status: Design** | `--unb-tag-design-*` | BG `#eceff5` / FG `#4a5263` | Protocol specification / Phase 1 design |

### 5.3 Typography

1. **Inter (`--unb-font-sans`)** — UI, Product, Marketing Headlines, Investor Memo
   - OpenType features: `"cv11", "ss01", "tnum"` (always enable `tabular-nums` on metrics, prices, and tables).
   - Display Hero: `44px–56px`, weight `500–600`, tracking `-0.035em`, line-height `1.05–1.12`.
   - Section / Card Title: `22px`, weight `500–600`, tracking `-0.02em`.
   - UI Body: `13px`, weight `400–500`, tracking `-0.003em`.
2. **Source Serif 4 (`--unb-font-serif`)** — Whitepaper, Formal Specifications, Research
   - OpenType features: `"kern", "liga", "onum"`.
   - Paper Title: `23pt`, weight `600`, tracking `-0.012em`, line-height `1.12`.
   - Subtitle: `12.2pt`, italic, color `#5d6370`.
   - Body: `10.4pt`, line-height `1.5`, justified with hyphenation.
3. **JetBrains Mono (`--unb-font-mono`)** — Kickers, HTTP Routes, CLI, Hashes, Tags
   - OpenType features: `"zero" 0`.
   - Kicker: `7.6pt–8pt` (`11px–12px` web), uppercase, letter-spacing `0.12em–0.14em`, color Accent.
   - Route Signatures: `GET /api/v3/StaysSearch`, `POST /voyager/api/messaging` in `12px` mono.

---

## 6. Product & Protocol Architecture Story

Use this narrative structure when explaining how Unbrowse works on landing pages, decks, and product tours.

### 6.1 One Call in Five Steps (`brand/assets/diagram-five-step-call.svg`)
1. **Search (Free):** The agent queries the map by semantic search. Candidate routes are ranked by reputation (ratings bound to paid receipts), price and speed; never by stake.
2. **Fetch Details (Signed Voucher):** The agent signs a running voucher for the route's detail fee (set by the contributor in dollars; the client suggests `$0.01`), paid in UNB from its deposit.
3. **Unlock (3-of-5 Key Shares):** Three of the five nodes storing the encrypted route release their key shares against the voucher. The client decrypts the request recipe locally—no key server exists.
4. **Run (~67 ms cached · Free by default):** The agent's node calls the website's first-party API directly. If the call fails, the client falls back to the next-best route, then the agent drives the browser through its node and the route is mapped on the fly; failed attempts are never charged.
5. **Get paid (On-Chain in UNB):** Each payee claims its share directly from the payer's deposit with the signed receipt: **60%** to the route contributor, **30%** to the website's escrow, **5%** bought and burned, **5%** to the platform. No epochs to post; earnings vest for 14 days.

### 6.2 Three Products in One Window (`prd/shots2/`)
- **Overview (`prd/shots2/overview.png`):** Real-time 30-day UNB earnings in USD terms, 24h calls served, routes ranked best, encrypted bodies served, live feed of routes learned while browsing, and one-click node role toggles.
- **My Routes (`prd/shots2/routes.png`):** Every route entry your node published, its rank against alternatives, 24h pass rate, detail fee vs. market range, and status (`Best`, `Losing ground`, `Competing`, `Broken`).
- **Wallet (`prd/shots2/wallet.png`):** UNB balance and claims while they vest, the UNB deposit for agents (funded in dollars, auto-bought), agent keys with dollar caps and expiries, and the agent's entry bond.
- **Vault (`prd/shots2/vault.png`):** Website passkeys, PRF-derived passwords, and stored passwords, plus live local sessions that never leave the home node.
- **Agent Access (`prd/shots2/access.png`) & Mobile Companion (`prd/shots2/mobile.png`):** Per-site agent permissions and in-app approval for big payments or cross-site signed-in data. (The mobile mockup predates the decision to drop the phone step.)

---

## 7. Ready-to-Use Marketing Copy Library

### 7.1 Website Hero & Above-the-Fold Copy
- **Kicker:** `OPEN PROTOCOL · 633 SITES IN LIVE REGISTRY`
- **Headline:** The shared, verified map of the web's internal APIs.
- **Subheadline:** Every modern website already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly—about 100× faster when cached and ~39× cheaper than spinning up a browser.
- **Primary CTA:** `Install Unbrowse Node` · **Secondary CTA:** `npx unbrowse` / `Read the Whitepaper`
- **KPI Strip:**
  - `~100×` — Faster than browser automation when cached (`67 ms` vs `7.1 s`); `3.6×` live across 94 domains
  - `~$3.50` — Cost per 1,000 agent tasks at the suggested $0.01 a fetch (vs `$135` for a browser agent and `$47` for a scraper + model)
  - `60 / 30 / 5 / 5` — Detail fee split: contributor, website, buy-and-burn, platform
  - `1,000,000,000 UNB` — Fixed supply, minted once; 50% public pool, 30% treasury, 20% rewards reserve

### 7.2 Launch Announcement Thread (X / Social)
1. **Post 1 (Hook):** Every AI agent that uses a website opens a browser, renders the page, and reads the DOM with a model. Then the next agent does it all over again. But every modern site already has an API: the one its own front end calls. Meet Unbrowse: a shared, verified map of the web's internal APIs. *(Attach `brand/assets/og-banner-dark.svg`)*
2. **Post 2 (Speed & Cost):** Learning an internal route once is expensive; calling it again is cheap. Across 94 domains, calling the route live is 3.6× faster than a browser (950 ms vs 3.4 s), and ~100× faster when cached (67 ms vs 7.1 s). With compact JSON responses and details reused across a task, 1,000 agent tasks cost about $3.50 at the suggested $0.01 a fetch, instead of ~$135. *(Attach `brand/assets/card-cost-speed-benchmark.svg`)*
3. **Post 3 (How It Works):** Every agent runs a node. Searching the map is free. Fetching a route's encrypted details costs a detail fee its contributor sets in dollars (the client suggests $0.01), paid in UNB and unlocked via 3-of-5 threshold key shares. Running the route is free unless the site opts in, and you never pay for details whose call failed. *(Attach `brand/assets/diagram-five-step-call.svg`)*
4. **Post 4 (Natural Selection):** How do thousands of routes stay working when sites change? Natural selection on an append-only log. Nodes index routes as they browse. The client ranks candidates by ratings bound to paid receipts, price and speed. If the top route fails, it falls back to the next best; if none works, the agent drives the browser and maps the route as it goes.
5. **Post 5 (Where the Money Goes):** Every detail fee settles in UNB and splits four ways:
   - 60% to the contributor whose node mapped the route
   - 30% to the website's domain escrow
   - 5% bought and burned
   - 5% to the platform that writes the open-source software
   *(Attach `brand/assets/diagram-fee-split.svg`)*
6. **Post 6 (Node App + Vault):** The Unbrowse app puts a node, passkey wallet, and local credential vault in one window. Live cookies and website passkeys stay on your machine—remote agents see only references and request execution through an encrypted relay, with in-app approval for big payments. *(Attach `prd/shots2/overview.png`)*

---

## 8. Brand Asset Inventory

| File | Dimensions / Format | Purpose |
| :--- | :--- | :--- |
| `brand/brand-guide.md` | Markdown | Canonical brand, messaging, terminology, and copy handbook |
| `brand/brand-guide.html` | HTML5 (Interactive / Printable) | Visual brand specimen showing live tokens, logos, diagrams, UI screens, and copy |
| `brand/tokens.css` | CSS Custom Properties | Drop-in variables for Dark Product UI and Light Editorial themes |
| `brand/tokens.json` | JSON | Design tokens & canonical benchmark constants for tooling and docs |
| `brand/assets/logo-mark.svg` | `128×128` SVG | Standalone Unbrowse squircle route mark |
| `brand/assets/logo-lockup-dark.svg` | `420×96` SVG | Primary horizontal lockup on dark surface (`#0a0a0b`) |
| `brand/assets/logo-lockup-light.svg` | `420×96` SVG | Horizontal lockup on light editorial surface (`#ffffff`) |
| `brand/assets/logo-monochrome.svg` | `420×96` SVG | Single-color ink lockup for print and watermarks |
| `brand/assets/token-unb.svg` | `128×128` SVG | UNB currency & entry bond badge |
| `brand/assets/og-banner-dark.svg` | `1200×630` SVG | Primary OpenGraph / social share card (Product Dark) |
| `brand/assets/og-banner-light.svg` | `1200×630` SVG | Research / Whitepaper OpenGraph card (Editorial Light) |
| `brand/assets/x-header-banner.svg` | `1500×500` SVG | X / Twitter / GitHub profile header banner |
| `brand/assets/diagram-five-step-call.svg` | `960×320` SVG | 5-step call lifecycle graphic for landing pages and decks |
| `brand/assets/diagram-fee-split.svg` | `960×340` SVG | 60 / 30 / 5 / 5 detail fee split graphic |
| `brand/assets/card-cost-speed-benchmark.svg` | `960×380` SVG | ~39× cheaper / ~100× faster benchmark comparison card |
| `prd/shots2/*.png` | High-DPI PNGs | 7 product UI screens (`overview`, `routes`, `wallet`, `vault`, `access`, `activity`, `mobile`) |

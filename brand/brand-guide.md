# Unbrowse — Brand & Marketing Guide

**Version 1.0 · Aligned with Whitepaper Draft 39, Phase 1 Spec Draft 33, Economy Draft 26, Identity Design Note, and Node App PRD**

---

## 1. Brand Foundation

### The Core Insight
Every AI agent that uses a website opens a browser, renders the page, and reads it with a model—and then the next agent does it all over again. Yet every modern website already has an API: the internal HTTP routes its own front end calls. **Unbrowse learns that route once and lets any agent call it directly.**

### What Unbrowse Is
**A shared, verified map of the web's internal APIs.**
- **Every agent runs a node.** A person's browser or an agent's CLI/SDK is a node. Nodes learn routes while browsing, publish them to an append-only log, store encrypted route details and threshold key shares (3-of-5), relay for home nodes, and verify routes on random panels.
- **One app, three jobs on the user's machine:**
  1. **The Node** — maps routes while browsing, serves encrypted bodies, and runs the user's signed-in calls locally.
  2. **The Wallet** — passkey-rooted smart wallet holding a USDC deposit for agent vouchers and receiving UNB earnings.
  3. **The Vault** — local password, passkey, and session manager where agents see credential references only, never secrets.
- **Unbrowse writes the open-source software; the network runs on people's nodes.** There is no central server on the network's path, no admin keys, and no manual launch switch.

---

## 2. Positioning & Messaging Hierarchy

### One-Line Taglines
- **Primary (Descriptive):** A shared, verified map of the web's internal APIs.
- **Developer / Action:** Don't spin up a browser when the site already has an API.
- **Speed & Cost Hook:** ~100× faster when cached. ~80× cheaper than browser agents.
- **Network Principle:** Browsers are the network. Search is free, route details cost pennies per thousand, and calls run directly from your machine.
- **Identity & Privacy:** Secrets never travel; only signed requests and their results do.

### Elevator Pitches by Audience

#### 10-Second Pitch (All Audiences)
Every modern website already has an API—the one its own pages call. Unbrowse is an open protocol and local node where agents learn those internal routes once and call them directly in milliseconds instead of driving a headless browser for seconds.

#### 30-Second Pitch (Agent Developers & Builders)
85% of the sites agents need have no official API, and fewer than 5% of top sites run an MCP server. Driving a headless browser takes ~7.1 seconds and costs ~$135 per 1,000 tasks. Unbrowse lets your agent search a shared map of internal web routes for free, fetch a verified route recipe for an illustrative $0.0001, and call the site's API directly in ~67 ms when cached (or 950 ms live—3.6× faster across 94 domains). If a route breaks, the client automatically falls back to the next-best entry, and you never pay for details whose call failed.

#### 30-Second Pitch (Node Operators & Contributors)
Install the Unbrowse app and your browser becomes part of the network. As you or your agents browse, your node indexes internal API routes, encrypts their details into 3-of-5 threshold key shares, and publishes them. Whenever an agent anywhere fetches your route's details, you earn **55%** of the detail fee in UNB, the website earns **30%** (held in escrow for its domain), the skill author earns **5%**, and the nodes storing, relaying, and checking earn **10%**.

#### 30-Second Pitch (Security & Privacy-Conscious Users)
Your root identity is a single hardware-backed passkey—no seed phrase. It derives separate keys for your wallet and your encrypted vault via WebAuthn PRF. Live cookies and website passkeys stay on your home node; remote agents receive only credential references and send signed requests through an encrypted relay. Payments over $25, unknown amounts, or cross-site signed-in data wait for a passkey tap on your phone.

---

## 3. Canonical Numbers & Proof Points

Always use these exact figures from the canonical specification (`notes/unb-spec.md` and Whitepaper Draft 39). Always label `$0.0001` as **illustrative** or **"for example"** (contributors set their own detail fees in dollars).

| Metric | Canonical Value | Context / How to Cite |
| :--- | :--- | :--- |
| **Speed (cached)** | **~100× faster** (`67 ms` vs `7.1 s`) | Unbrowse cached median (`67 ms`) vs. browser automation (`7.1 s`) on the same task (GitHub trending repos). |
| **Speed (live mean)** | **3.6× faster** (`950 ms` vs `3,404 ms`) | Mean live route execution across 94 domains vs. browser automation [Tham, Garcia, Hahn, arXiv:2604.00694]. |
| **Cost per 1,000 tasks** | **~$1.60** (**~80× cheaper**) | $0.10 route details (at an illustrative $0.0001/fetch) + ~$1.50 model reading ~500 tokens of JSON. Compare against **$135** for a browser agent (~84×) and **~$47** for a scraping API + model (~29×). |
| **Tasks per $100** | **~62,500 tasks** | Compare against ~2,100 tasks for scraping API + model, and ~740 tasks for a browser agent. |
| **Web API coverage gap** | **85%** have no official API | Survey of 425 sites agents use; only 37 of 726 reachable sites in the Tranco top 1,000 ran an MCP server (1 Oct 2026). |
| **Live public registry** | **703 sites** | Live public registry count as of 13 October 2026; 83% pass rate on unseen inputs in registry sampling. |
| **Pricing steps** | **Search: Free** · **Details: Paid** · **Run: Free*** | Contributors price route details in USD (protocol floor `$0.000001`, illustrative `$0.0001` / `$0.10 per 1,000`). *Running the route is free unless the website opts in to an execute price. |
| **Detail fee split** | **55% / 30% / 5% / 10%** | **55%** route contributor · **30%** website escrow (claimed via DNS) · **5%** skill author (contributor keeps if no skill used) · **10%** network nodes (storage, 3-of-5 key shares, relays, search, verifiers). |
| **Opt-in execute split** | **90% / 10%** | When a verified website sets an execute price per call: **90%** website · **10%** network nodes. |
| **UNB supply** | **1,000,000,000 UNB** | Minted once at launch; nothing minted after. No reserve, no emissions, no buyback, no burn. Holding UNB earns nothing. |
| **UNB allocation** | **0% team / investors** | **93–95%** to public liquidity pool; **5–7%** vested migration airdrop to existing Foundry (FDRY) holders. |
| **Pool fee & wash cost** | **4% per trade** | Every payment converts to UNB at settlement. Self-paying fake volume loses ~49% (route only) or ~17% (controlling route, site, and skill) and buys zero ranking. |
| **Decentralised launch gate** | **25+ staked operators, none >10%** | Immutable on-chain threshold. The Settlement contract switches from testnet to mainnet automatically when met. |
| **Client safety threshold** | **$25 default cap** | Payments over $25, unknown payment amounts, or signed-in data crossing to another site require a passkey tap on the user's phone. |

---

## 4. Voice, Tone & Strict Terminology Guardrails

### Voice Principles
1. **Plain, concrete, and mechanical.** Explain *how* a mechanism works in short, active sentences. Avoid hype words ("revolutionary", "supercharge", "next-gen Web3 AI", "autonomous economy").
2. **Honest about status and limits.** Distinguish what is **Live** today (hosted registry with 703 sites, browser capture, credential reference vault) from what is **Built** (extension relay, x402 admission) and what is **Design** (on-chain settlement, threshold shares, passkey PRF vault). State limitations plainly (e.g., walled sites remain hard; slow copying over many epochs is slowed, not impossible).
3. **Diagram labels stay 1–4 words.** Keep visual callouts immediate and scannable.

### Strict Terminology Rules (`notes/unb-spec.md` & `notes/parties.md`)

| Always Use | Never Use | Why |
| :--- | :--- | :--- |
| **"search"** (free), **"route details"** / **"the details"**, **"detail fee"**, **"running the route"** / **"executing"**, **"execute price"** (site opt-in) | "per-call protocol fee", "every call pays" | Agents pay when fetching route details (reusable within a task), not on every execution unless the site opts in. |
| **"You never pay for details whose call failed; search and running the route are free."** | Unqualified "failed calls are free" without noting the detail-fee mechanism or replay failure-rate cap | Vouchers only charge passed uses (plus claimed failures above the entry's replay-measured failure rate). |
| **"Illustrative $0.0001 per fetch ($0.10 per 1,000)"** | "$0.0001 protocol default price" | There is no protocol default price. Contributors price freely in dollars (floor `$0.000001`). |
| **"Natural selection of an append-only log"** / **"index as you work"** | "Repair role", "repair bounties", "paid indexing jobs", "ERC-8183 jobs", "leases", "90-day escrow", "clawbacks" | Broken routes simply stop winning calls; the client falls back to the next-best entry, then the browser. |
| **"Contributors price bulk buying (buyer breadth signal)"** | "Protocol breadth quota", "breadth stake `q_i`", "rate-limiting nullifier quota in Phase 1" | The protocol publishes each buyer's running breadth (`distinct routes fetched this epoch`); contributors set their own price schedules. |
| **"Unbrowse writes the software; the network runs on people's nodes."** / **"Every agent runs a node (or a node in light mode)."** | "Unbrowse runs a hosted node / fallback store / key server / council / first poster" | Phase 1 is decentralised from launch with 3-of-5 threshold key shares and automatic on-chain activation at 25+ operators. |

### Channel-Specific Disclosure Rules (`notes/parties.md`)
1. **Public Website & Public Social Marketing:** Do **not** name Arc or Circle on the public marketing site. Refer to "the chain", "the Settlement contract", "on-chain USDC deposit", and "smart wallet".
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
| **Warning** | `--unb-status-warn` | `#f5b84b` | "Needs stake", "Losing ground", built-not-live indicators |
| **Negative** | `--unb-status-neg` | `#f87171` | Broken routes, failed checks, slashed stake |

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
1. **Search (Free):** The agent queries the map by semantic search. Candidate routes are ranked by recent success rate, verified caller ratings, price, and latency.
2. **Fetch Details (Signed Voucher):** The agent signs a running voucher for the route's detail fee (set by the contributor in USD, e.g. `$0.0001`).
3. **Unlock (3-of-5 Key Shares):** Three of the five nodes storing the encrypted route release their key shares against the voucher. The client decrypts the request recipe locally—no key server exists.
4. **Run (~67 ms cached · Free by default):** The agent's node calls the website's first-party API directly. If the call fails, the client falls back to the next-best route, then the browser, and failed attempts are never charged.
5. **Settle (On-Chain in UNB):** Each epoch, redeemed vouchers convert into UNB and split **55%** to the route contributor, **30%** to the website's escrow, **5%** to the skill author, and **10%** to the nodes.

### 6.2 Three Products in One Window (`prd/shots2/`)
- **Overview (`prd/shots2/overview.png`):** Real-time 30-day UNB earnings in USD terms, 24h calls served, routes ranked best, encrypted bodies served, live feed of routes learned while browsing, and one-click node role toggles.
- **My Routes (`prd/shots2/routes.png`):** Every route entry your node published, its rank against alternatives, 24h pass rate, detail fee vs. market range, and status (`Best`, `Losing ground`, `Competing`, `Broken`).
- **Wallet (`prd/shots2/wallet.png`):** UNB balance and pending epoch payouts, USDC deposit for agents, scoped agent keys with dollar caps and expiries, identity stake, and epoch buyer breadth.
- **Vault (`prd/shots2/vault.png`):** Website passkeys, PRF-derived passwords, and stored passwords, plus live local sessions that never leave the home node.
- **Agent Access (`prd/shots2/access.png`) & Mobile Companion (`prd/shots2/mobile.png`):** Per-site agent permissions and instant passkey phone approval for payments over $25 or cross-site signed-in data.

---

## 7. Ready-to-Use Marketing Copy Library

### 7.1 Website Hero & Above-the-Fold Copy
- **Kicker:** `OPEN PROTOCOL · 703 SITES IN LIVE REGISTRY`
- **Headline:** The shared, verified map of the web's internal APIs.
- **Subheadline:** Every modern website already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly—about 100× faster when cached and ~80× cheaper than spinning up a browser.
- **Primary CTA:** `Install Unbrowse Node` · **Secondary CTA:** `npx unbrowse` / `Read the Whitepaper`
- **KPI Strip:**
  - `~100×` — Faster than browser automation when cached (`67 ms` vs `7.1 s`); `3.6×` live across 94 domains
  - `~$1.60` — Cost per 1,000 agent tasks (vs `$135` for a browser agent and `$47` for a scraper + model)
  - `55 / 30 / 5 / 10` — Detail fee split between contributor, website, skill author, and network nodes
  - `0%` — Token allocation to team or investors (`1,000,000,000 UNB` fixed supply)

### 7.2 Launch Announcement Thread (X / Social)
1. **Post 1 (Hook):** Every AI agent that uses a website opens a browser, renders the page, and reads the DOM with a model. Then the next agent does it all over again. But every modern site already has an API: the one its own front end calls. Meet Unbrowse: a shared, verified map of the web's internal APIs. *(Attach `brand/assets/og-banner-dark.svg`)*
2. **Post 2 (Speed & Cost):** Learning an internal route once is expensive; calling it again is cheap. Across 94 domains, calling the route live is 3.6× faster than a browser (950 ms vs 3.4 s), and ~100× faster when cached (67 ms vs 7.1 s). With compact JSON responses, 1,000 agent tasks cost ~$1.60 instead of ~$135. *(Attach `brand/assets/card-cost-speed-benchmark.svg`)*
3. **Post 3 (How It Works):** Every agent runs a node. Searching the map is free. Fetching a route's encrypted details costs a small detail fee set by its contributor (e.g. $0.0001), unlocked via 3-of-5 threshold key shares. Running the route is free unless the site opts in, and you never pay for details whose call failed. *(Attach `brand/assets/diagram-five-step-call.svg`)*
4. **Post 4 (Natural Selection):** How do thousands of routes stay working when sites change? Natural selection on an append-only log. Nodes index routes as they browse. The client ranks candidates by recent pass rate, verified ratings, price, and speed. If the top route fails, it falls back to the next best, then the browser.
5. **Post 5 (Where the Money Goes):** Every payment converts into UNB at settlement and splits four ways:
   - 55% to the contributor whose node mapped the route
   - 30% to the website's domain escrow
   - 5% to the skill author
   - 10% to the nodes storing, relaying, and verifying
   *(Attach `brand/assets/diagram-fee-split.svg`)*
6. **Post 6 (Node App + Vault):** The Unbrowse app puts a node, passkey wallet, and local credential vault in one window. Live cookies and website passkeys stay on your machine—remote agents see only references and request execution through an encrypted relay, with phone passkey taps for payments >$25. *(Attach `prd/shots2/overview.png`)*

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
| `brand/assets/token-unb.svg` | `128×128` SVG | UNB currency & identity stake badge |
| `brand/assets/og-banner-dark.svg` | `1200×630` SVG | Primary OpenGraph / social share card (Product Dark) |
| `brand/assets/og-banner-light.svg` | `1200×630` SVG | Research / Whitepaper OpenGraph card (Editorial Light) |
| `brand/assets/x-header-banner.svg` | `1500×500` SVG | X / Twitter / GitHub profile header banner |
| `brand/assets/diagram-five-step-call.svg` | `960×320` SVG | 5-step call lifecycle graphic for landing pages and decks |
| `brand/assets/diagram-fee-split.svg` | `960×340` SVG | 55 / 30 / 5 / 10 detail fee split graphic |
| `brand/assets/card-cost-speed-benchmark.svg` | `960×380` SVG | ~80× cheaper / ~100× faster benchmark comparison card |
| `prd/shots2/*.png` | High-DPI PNGs | 7 product UI screens (`overview`, `routes`, `wallet`, `vault`, `access`, `activity`, `mobile`) |

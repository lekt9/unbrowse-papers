# Content ideas: Unbrowse, 15 November 2026

Status: proposal. Written for Lewis. Nothing here is posted and no number here is new: each idea names where its facts live, or says what has to be measured first.

## The conversion gap

Who pays, and what is missing. Two buyers.

- **Agent builders** who pay for hosted browsers and for models that read pages. What is missing is a reason to believe a learned call is cheaper and still correct on their site. Content closes it with numbers they can repeat on their own machine.
- **Websites** that could be paid for requests agents already make. What is missing is any sign that Unbrowse treats a site as a partner. Content closes it with the door model, the polite-by-default rules and the 30% share, all said as coming where they are.

An idea with no reader who could act on it is out. Each row below says which fact it rests on, and a status.

## Status key

- **ready**: every fact is in a file or a merged page; it can be drafted today.
- **measure**: a run has to happen first, and its number is the article.
- **build**: a demo, a film or an image has to be made.
- **check**: a claim needs checking against `operating/claims.md`, a source or the owner before it ships.

## Rules every piece follows

Unbrowse brand voice at the volume its surface sets. The enemy is the browser, never a site or a company. No hype words, no "bypass", no "evade bot detection". Every number carries its condition. Nothing about UNB or a route coin promises a return. Current design is route coins only. No em dashes in X articles. Diagrams are stills unless motion carries the point.

## Part 1. The series from this session

One long draft ("How Unbrowse works", v7, kept in `source-draft/`) turned out to hold seven articles. Each stands alone, links to the others at the end, and is short enough for X (about 950 words, diagrams carrying the detail).

| # | Piece | Reader | Thesis | In hand | To produce |
|---|---|---|---|---|---|
| S1 | How Unbrowse works | Anyone new | Keep the how of reading a site, and your agent stops paying for the browser. The hub piece that links to the rest. | 94-domain numbers, install line, live and coming | Final cover, one diagram |
| S2 | A page is holes and strings | Agent builders | A request is a row of holes tied by strings to where each value comes from. | Draft section, lead diagram, x-ray image | Real example, one site, with its x-ray |
| S3 | Anti-bot, as crochet | Agent builders, sites | A signed call is a stitch worked into the loop before it. Keep the pattern and let the site's own code make the stitch. | Signed-replay doc; Trip.com flight route answering for 79, 74 and 49 itineraries; one challenged-marketplace test | Repeat the race 20 times; the survival number; Lewis's yes on the race claim |
| S4 | The x-ray | Engineers | The tool that let us build this: draw every hole and string, light the loose ones. | Tool on its branch; made-up-shop image | Live demo clip |
| S5 | No browser to run | Agent builders who pay for hosting | No browser means no machine to host it. | Qualitative list | Measured cost per call against a hosted run, same site |
| S6 | Why peer to peer drops the cost again | Builders, sites | The first agent pays to learn; everyone after pays to fetch. | Paper argument, fee split | Cost per call as callers grow |
| S7 | The 59-search scoreboard | Everyone sceptical | We publish what fails. About 36 of 59 answer with no browser; 20 pass five of five; walls named. | PR 542 description, chart | A fresh run on the current build |

A short eighth, "What it costs you", gathers the drawbacks already written: rank can be bought by locking capital, a far larger copy can out-earn the original, a silent holder keeps a broken route ranked, prices can fall, the evidence is a model, and some sites still need a person.

## Part 2. One hundred more

### A. How a page is read: holes and strings

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 1 | A glossary, in crochet | Twelve words (hole, string, stitch, pattern, gauge, unravel) each mapped to the engine's term, one line apiece. | Series piece 2 and 3; x-ray layers | Explainer | ready |
| 2 | The eight places a value can come from | The caller, an earlier answer, the session, page storage, the clock, the sending script, the page, a person. One real example each. | x-ray layers (feat/xray-integration-2026-11-14) | Explainer | ready |
| 3 | Fixed text that moves | A value saved as fixed after one walk works once and fails later. The class of bug that looks fine in a demo. | x-ray flag 'fixed, but it moves' | Article | ready |
| 4 | Two walks are better than one | Why a second walk of the same page tells a constant from a derived value before any model is asked. | PR 554 (links, two walks measure a chain) | Article | ready |
| 5 | The clock is a string too | Timestamps and random ids as holes, and how a reading of the clock is told from a constant. | commit 4d54f77d (fresh: a reading of the clock) | Explainer | ready |
| 6 | A hole with no string | How a route admits what it does not know: it flags the open hole and refuses to guess. | x-ray flag 'open' | Essay | ready |
| 7 | Sometimes the API is the HTML | Some pages have no call to find: the answer is page state. Amazon's results live in the page itself. | docs/SIGNED-ROUTE-REPLAY.md, Amazon row | Article | ready |
| 8 | Seven ways to pick the wrong call | Each rule the picker has (words never beat records, a suggestion call is no answer, another site's ad call never answers the page) came from a measured wrong pick. | PR 542, picker and learning | Article | ready |
| 9 | Search words hide in odd places | A caller's word can sit in a POST body, in a JSON inside a query, or in the path. How a hole is found there. | PR 542, route-input rule | Explainer | ready |
| 10 | Personal strings stay home | How a route can travel with no login in it: placeholders that point into the vault on your machine. | docs/ARCHITECTURE.md; claims: say 'designed to' until the node is public | Explainer | check |
| 11 | Named by its bytes | A route's name is the hash of its body. What that lets a stranger verify, in git-commit terms. | papers/whitepaper.md, route naming | Explainer | ready |
| 12 | We never repair a route | A broken route is replaced by a better one with its own coin. Why in-place repair was dropped. | unbrowse-writing section 16 | Essay | ready |
| 13 | Unravel and re-walk | A stale signature producer, a refused call, and the route healing by walking the page again. Shown with a real capture. | docs/SIGNED-ROUTE-REPLAY.md, step 4 | Demo | build |
| 14 | A form sends what the route gives it | Why the template's own text is used only where nothing gives a value. A small rule that fixed a class of wrong requests. | commit b23c0a85 and the filler (fill.rs) | Article | ready |

### B. Doors and anti-bot, told straight

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 15 | A wall is a fact, not a bug | A 403 that names its class is information. The error says Cloudflare, not 'something broke'. | docs/DOORS.md, reading a failed call | Article | ready |
| 16 | Six kinds of door in one chart | Cloudflare, Akamai, Radware, DataDome, PerimeterX, a site's own signing: what each issues and what earns a fresh one. | docs/DOORS.md class table | Explainer | ready |
| 17 | One visit per credential, not per call | A clearance cookie lives until its Max-Age. How many calls does one browser visit buy on a live site? | docs/BROWSERLESS.md, phase 4 | Data post | measure |
| 18 | What we will not do | No forged vendor tokens, no replayed sensor samples, no emulating the browser a challenge scores. The line, and why it is a feature. | docs/DOORS.md, 'not here, on purpose' | Essay | ready |
| 19 | The wall was a URL shape | Two 'anti-bot' blocks that were an address: eBay's / against /sch/, OpenTable's /s against /s/. | docs/BROWSERLESS.md section 3 | Article | ready |
| 20 | The page was retired, the form was not | Trip.com's old deep link redirects. The site's own search form still works. Learn from the form. | docs/BROWSERLESS.md, Trip.com row | Article | ready |
| 21 | Request shape is a signature | Accept, sec-fetch and referer: send what a navigation sends, not what a script sends. A lab with the same URL both ways. | docs/ARCHITECTURE.md, the door | Data post | measure |
| 22 | The handshake nobody wrote | Why curl gets a 403 where Chrome gets a 200 on the same URL: the ClientHello. Run the same call from both. | docs/ARCHITECTURE.md section 4; our 15 Nov test | Data post | measure |
| 23 | A stub in front of the page | A script-only page that answers 202 is part of the door, not the page. How the walk tells them apart. | PR 542, doors and challenges | Thread | ready |
| 24 | Where we stop and ask a person | A challenge that says it wants a person is handed back, and the owner answers from their phone. | DOORS.md; UNB-147 and UNB-117 flows | Essay | check |
| 25 | Walk the door as the client that clears it | Why the walk meets the wall in a real browser, honestly, and the call later reuses what that browser earned. | docs/DOORS.md, the model | Essay | ready |
| 26 | Polite by default | Public, read-only data at human rates, opt-in per site. What the node does so it is a good guest. | docs/SIGNED-ROUTE-REPLAY.md, risks | Explainer | check |
| 27 | Why a scraper and Unbrowse are different things | Scrapers read pages. Routes call the request the site's own app makes. The legal and practical difference, stated carefully. | unbrowse-brand: never call it a scraper | Essay | check |

### C. Measured, with numbers a reader can check

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 28 | The 59-search scoreboard | A monthly post with the bank's table: what answers, how fast, what walls. | PR 542 bank run; test-banks/popular-sites | Data post | ready |
| 29 | What five out of five means | Why a case passes only if it passes five times. 20 of 59 do. The cost of honesty in a headline. | PR 542 description | Article | ready |
| 30 | Walls named, not faked | The list of sites we fail on and the exact class of failure, as a trust feature. | PR 542, walls and client-rendered classes | Thread | ready |
| 31 | Browser launches per call | One number: launches per call across the bank. Publish the baseline, then each phase's move. | docs/BROWSERLESS.md, phase 0 and the table | Data post | measure |
| 32 | The first visit costs 33 seconds, the second 0.9 | A games search learned in 33 s, answered in 0.9 s, then 0.5 s for a new word and 0.4 s for nonsense. Repeat on ten sites. | commit 8d3e0851 (hand run, 13 Nov) | Data post | measure |
| 33 | Does it know when there is nothing? | A route that answers 200 with the wrong body is worse than a refusal. Test the nothing-found answer on every site in the bank. | commit e19eac68; PR 542 page-answers | Article | measure |
| 34 | Cost per call as the callers grow | One site, 1 to 1,000 callers: the real curve of cost per call under shared routes. Fills the empty slot in the peer-to-peer piece. | Series piece 6 empty slot | Data post | measure |
| 35 | A hosted browser run against a learned call | Same site, same task: dollars, seconds and memory, side by side. Fills the empty slot in the no-browser piece. | Series piece 5 empty slot | Data post | measure |
| 36 | How long does a learned route last? | Fifty routes re-called weekly. The survival curve, with each death classified. | Series piece 3 empty slot | Data post | measure |
| 37 | The Cloudflare race, 20 runs each | A clean headless browser against Unbrowse on one challenged site, repeated, with the failure counts. | our 15 Nov single run; needs Lewis's yes on the claim | Data post | measure |
| 38 | Who actually publishes an agent interface? | Re-run the top-1,000 probe: MCP, WebMCP, OpenAPI, llms.txt. The paper's numbers were lost with a temp folder. | technical paper: 726 reachable, 37 MCP, 46 any; marked TODO | Data post | measure |
| 39 | The browser is the bottleneck | A GPT-4 agent finished 14.41% of WebArena tasks against 78.24% for people, and a hybrid with APIs reached 38.9%. | technical paper section 1 (Zhou 2024, Song 2025) | Essay | ready |
| 40 | Tokens: a page against its answer | Count what a model reads for ten rendered pages against the JSON of the call that answers them. | unbrowse-writing section 2 | Data post | measure |
| 41 | Mean and median, both | 3.6 times on the mean, 5.4 times on the median across 94 domains. Why we always print both and what the gap says. | technical paper section 1 (Tham 2026) | Explainer | ready |
| 42 | Where the 950 ms goes | A hop-by-hop latency breakdown of a learned call: resolve, handshake, request, response, parse. | 94-domain benchmark; needs instrumented run | Data post | measure |
| 43 | How many walks until a new site works | The learning curve: attempts to a first correct answer across 30 sites never seen before. | bank loop; docs/HARNESS.md rungs | Data post | measure |

### D. The network and the money, with the claims kept honest

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 44 | Learn once, fetch many | The amortised cost of learning a site, with real prices, as callers join. | docs/SHARING.md; Series piece 6 | Article | measure |
| 45 | The money map | Three balances and every action that needs funds, on one page. | docs/MONEY.md sections 1 and 2 | Explainer | ready |
| 46 | A failed fetch costs nothing | Why failures are free, and the price of that rule: fake failures cost nothing to cause either. | papers/selection.md; capture-audit E3 | Essay | ready |
| 47 | Rank is a square root | S equals the square root of Q times M, in plain words, and why a geometric mean resists one big lever. | unbrowse-writing section 0 (rank.score); modelled | Explainer | ready |
| 48 | Stake that expires | A stake counts only while its holder's own latest paid call passed. Skin in the game that cannot be left lying around. | rank.counted-stake | Essay | ready |
| 49 | When a bigger copy wins | Backing wins up to about three times the lister's stake. Far above that, copying wins. An honest cost, drawn. | unbrowse-writing section 0 and 17 | Article | ready |
| 50 | A bounty is a limit order | A standing order to map a site nobody has mapped, filled when someone does. | coin.bounty-limit | Explainer | ready |
| 51 | The website's 30% | A site is paid for the request an agent was making anyway. A pitch to site owners. Nothing pays real money yet, and the piece says so. | fees.website; claims.md | Article | check |
| 52 | Money waiting for an owner | Escrow that a site can claim when it shows up, and what 'claim your site' will look like. | docs/LISTINGS.md section 6; coming | Explainer | check |
| 53 | Anyone who paid may serve it | Why servers need no bond: the client checks every body against its hash, so a seeder cannot change a recipe. | unbrowse-writing section 13 (R2.4, R7.19) | Essay | ready |
| 54 | Pay in dollars, never touch UNB | What a caller experiences: a dollar price, paid once per version, free reuse after. | papers/economy.md; unbrowse-writing section 0 | Explainer | ready |
| 55 | Zero gas on the hot path | Running a node, learning, calling and fetching write nothing on chain. What does. | docs/LISTINGS.md section 5 | Article | check |
| 56 | A map one company owns can be withdrawn | The centralised-map risk, told with real cases of APIs closed or repriced. Each case needs a source before it ships. | technical paper section 1 | Essay | check |
| 57 | Freshness is under-supplied | A route known to be fresh helps every caller, and nobody is paid to keep it so. The public-goods problem behind the design. | technical paper section 1 (Samuelson 1954) | Essay | ready |
| 58 | What this is not | A level-zero note: no promised return, no floor, a design summary and not an offer. | claims.md; unbrowse-brand volume 0 | Explainer | ready |

### E. For people who build agents

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 59 | Two minutes to a learned site | Install, ask for one site, watch it go from learned to called. | README; npm install -g unbrowse | How-to | ready |
| 60 | Read Hacker News with one call | The control case: a plain route answers in 131 ms. Start here. | docs/BROWSERLESS.md, HN control | How-to | ready |
| 61 | A token receipt for one site | Before and after: what your model reads and what it costs, line by line. | unbrowse-writing section 3 (receipt pattern) | Article | measure |
| 62 | Fifty pages in one call | Pass many pages at once. A route learned on the first answers the rest: 50 listings in 2.7 s on one marketplace. | MCP guide (pages); our 15 Nov test | How-to | ready |
| 63 | called, learned or needs a browser | How to read the reply's 'how' field, as a decision tree for your agent. | unbrowse_do reply shape | Explainer | ready |
| 64 | Debug a failed call | A walk through the replay debug output, field by field, to the one with no producer. | docs/DOORS.md, reading a failed call | How-to | ready |
| 65 | What your vault holds | Sessions and passwords in plain words: what is stored, where, and what never leaves. | docs/guides/sessions-and-passwords.md | Explainer | check |
| 66 | Teach it a site that needs you | A sign-in the agent cannot do: the hand-off to you, answered from your phone. | UNB-147 | How-to | check |
| 67 | Approve a card payment from Telegram | A card payment asked in your DM, one tap, never in a dialog on a machine you are not at. | UNB-117 (in review) | How-to | check |
| 68 | The checkout inside a payment iframe | Why agents stall at the last step of a Stripe form and what changes. | UNB-119 (in review) | Article | check |
| 69 | A price watcher that costs cents a day | A scheduled agent on learned routes: the code and the bill. | unbrowse-sdk | How-to | build |
| 70 | From a Python script | Call a learned route from plain Python with the SDK, no agent needed. | unbrowse-sdk | How-to | build |
| 71 | Every session, the same patterns | The hosted brain: one server that gives each agent session the same house patterns, with a draft inbox. | our unbrowse-brain build (15 Nov) | Article | ready |
| 72 | 1,770 sessions, five fixes | What agents waste time on, mined from real sessions, and the five tickets that came out of it. | friction mining; UNB-144 to UNB-148 | Data post | ready |

### F. Engineering stories from the repo

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 73 | Why we rebuilt the engine | The case against adding one more special case. Written from the rebuild plan. | docs/REBUILD.md section 1 | Essay | ready |
| 74 | A pull request with 139 commits | How to review a change this large: the checks, the bank and the honest status block. | PR 542 | Essay | ready |
| 75 | A site's script, run without a browser | A real DOM, a module graph, workers, iframes and streams, in a sandbox. What it took. | PR 542, sandbox section | Article | ready |
| 76 | The last place the browser hides | The page bridge on the call path: what it is, why it exists, how it is being removed. | docs/BROWSERLESS.md, phases 1 and 2 | Article | ready |
| 77 | Trip.com takes 11 seconds | One sandbox boot, no browser, still slow. What it would take to get under 3. | docs/BROWSERLESS.md, table | Article | build |
| 78 | The stale cookie that opened a browser | Lazada: 12.6 seconds because a stale session launched Chrome. The fix: re-mint over HTTP from the root page. | docs/BROWSERLESS.md, Lazada row | Thread | ready |
| 79 | A cookie's reach | Why each cookie remembers the Domain it was set for, so a clearance goes down the site as the browser that earned it. | docs/ARCHITECTURE.md, on disk | Explainer | ready |
| 80 | The bank loop | Walk, x-ray, fix, bank, look again. How an engine improves without a roadmap. | docs/HARNESS.md; scripts/xray | Article | ready |
| 81 | No list of hosts | The rule behind every fix: gates are read from the walk's own traffic, never from a name. Why a named list rots. | docs/GENERALITY.md | Essay | ready |
| 82 | A test that fails when a name changes | The x-ray points at engine functions, and its test fails if one is renamed. A tiny pattern for tools that explain code. | scripts/xray test_xray.py | Thread | ready |
| 83 | Debug output with no values in it | The x-ray prints shapes such as '18 characters, token-like' instead of values. A pattern for logs that are safe to share. | scripts/xray README | Article | ready |

### G. Opinion, at volume four

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 84 | The browser was a detour | A manifesto in five short paragraphs. Pick the fight with the browser, never the site. | unbrowse-brand | Essay | ready |
| 85 | Stop renting a computer to read a website | The VM, the browser on it and the model paid to read the page, as one absurd chain. | unbrowse-writing section 3, absurdity list | Thread | ready |
| 86 | Your agent's memory is a tab | State that dies with the session is not memory. A learned route is memory that outlives it. | route as saved recipe | Essay | ready |
| 87 | Why every site will not ship an MCP server | Five percent of the top sites do today. Re-run the count first. | technical paper, probe (needs re-run) | Essay | measure |
| 88 | The agent web will be mapped, not published | Sites will not write agent interfaces for everyone, so agents will map the ones that exist. | technical paper, abstract | Essay | ready |
| 89 | A model should not read HTML | A division of labour: the model decides, plain requests fetch. | unbrowse-writing section 2 | Essay | ready |
| 90 | In defence of the boring request | Why a plain GET with the right headers beats a clever agent. | HN control, 131 ms | Thread | ready |

### H. Film, demo and image concepts

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 91 | Walk It Once | The launch film: a page walked once, one call kept, a thousand calls after. Draft 1 exists. | our draft 1 (sent) | Film | build |
| 92 | The race | Split screen: 1,000 browser runs against 999 direct calls and one walk. | x-article skill suggested clip | Film | build |
| 93 | A route being learned | Terminal command, a live walk, then 'Kept as a route'. 12 seconds, no voiceover. | x-article skill suggested clip | Film | build |
| 94 | Crochet, animated | One request stitched row by row, a signature stitch worked into the loop before it, a dropped stitch, an unravel. | Series piece 3 | Film | build |
| 95 | The x-ray, live | A wiring view on a made-up shop where one hole lights up and gets a string. | scripts/xray wiring view | Demo | build |
| 96 | Fifty listings, 2.7 seconds | A single screen recording of a challenged marketplace answering with the browser off. | our 15 Nov test (repeat for a clean take) | Demo | build |

### I. For the sites themselves

| # | Title | Angle | Rests on | Format | Status |
|---|---|---|---|---|---|
| 97 | What a learned route does to your logs | One request instead of a page load and its scripts. Count requests per task on a real site. | route replay | Data post | measure |
| 98 | Claim your site | How a website collects its share and sets its own price. Coming, said as coming. | docs/LISTINGS.md; claims.md | Article | check |
| 99 | Publish your own route | A site ships the call its own app already makes and gets paid for it. For sites that never ship an agent interface, we price the same calls as routes. | technical paper, people.md opening line | Article | check |
| 100 | What we read and what we do not | Public, read-only, human rates; never signed-in or paid content without the owner. A plain statement. | docs/SIGNED-ROUTE-REPLAY.md, terms and law | Explainer | check |

## Where to start

Three, in this order, because each unlocks others:

1. **Browser launches per call** (row 31, "measure"). One baseline number feeds S5 and S7.
2. **The Cloudflare race, 20 runs each.** It fills S3's empty slot, and it needs the owner's yes on the claim first.
3. **Cost per call as the callers grow.** It fills S6's empty slot.

## Open for Lewis

1. Whether "new design" in the first request meant the route-coin design (what S1 to S6 cover) or the site's new look. If the site, send the page or a screenshot and it becomes a new piece.
2. Who posts, and from which account.
3. The fee split to print: the technical paper's draft says 60/30/10; the claims table and the current design say 65/30/5.

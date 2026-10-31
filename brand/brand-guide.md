# Unbrowse brand guide

**Version 2.0 · 24 October 2026.** Built on the U-magnet, palette and type of the landing site and the film *Don't Browse, Unbrowse*. Supersedes v1 (the periwinkle route-glyph squircle, Inter and Source Serif), which is retired.

Sources, newest wins: `notes/unb-spec.md` for numbers and status, this guide for look and voice. The landing site's `public/` folder holds the master logo files; copies live in `brand/assets/`.

---

## 1. Brand core

- **What it is.** Unbrowse lets an agent use a website without a browser. It talks to the site directly, the way the site's own app does, to find things and get things done.
- **Promise.** 100× faster. 1000× cheaper. Always with its condition (§8).
- **Why it's true.** A browser agent pays for a computer, a browser and a model to read every page. A route call needs none of them.
- **For.** People who build and run AI agents, and the agents themselves. Second: site owners and node runners.
- **Is.** An open network of nodes and a shared map of site routes. Free and open source.
- **Isn't.** A scraper, a browser automation tool or a data reseller. Agents read *and act*: post, book, buy.
- **End line (from the film).** Every site, as an API your agent can call.

### The idea behind the mark
A website has a front door for people (the page) and a back door for its own app (the API). A magnet pulls what you need straight through the back door. That's the U.

### Personality
| Trait | Not | In practice |
|---|---|---|
| Direct | Blunt | One promise per page. Say what it does before how. |
| Proven | Braggy | Every big number has its condition and a "how we measure" link. |
| Open | Loose | Free, open source, anyone can run a node. Rules written down and checked. |
| Playful | Silly | Uni and the pixel bits carry the fun. The copy stays plain. |

---

## 2. Logo: the U-magnet

### Construction (64-unit grid)
- **Legs:** 12u wide, 16u apart inside.
- **Bend:** r20 outside, r8 inside, one centre at (32, 37).
- **Poles:** two 12 × 10u tips, the bare metal.
- **Gap:** 2u between tip and body. It keeps the poles readable in one colour.
- **Bounds:** 40 × 50u inside the 64u square.
- **Paths:** body `M12 19V37a20 20 0 0 0 40 0V19H40v18a8 8 0 0 1-16 0V19Z`, tips `M12 7h12v10H12zM40 7h12v10H40z`.

Use the files. Never redraw it by eye.

### Versions
| Version | Ground | File |
|---|---|---|
| Primary: blue body, paper tips | Night | `assets/logo-magnet.svg` |
| Primary: blue body, ink tips | Paper, white | `assets/logo-magnet-light.svg` |
| App icon: mark at 80% on a night tile, 14u radius | Any | `assets/app-icon.svg` |
| Mono (blue, white or ink) | Single-ink print, blue grounds, stamps | `assets/logo-magnet-mono.svg` |

Two colours when you can, one when you must.

### Lockup
- Mark + "Unbrowse" in Funnel Display Medium, −2.5% tracking.
- Mark 1.45× the font size; gap 0.36em.
- Files: `assets/logo-lockup-dark.svg` (night), `assets/logo-lockup-light.svg` (paper), `assets/logo-lockup-mono.svg`. The name is outlined, so no font is needed.
- Clear space: one leg width (12u) on every side.
- Minimum: 16 px mark, 14 px lockup name.
- Mark alone: avatars, favicons, app icons, anywhere the name is already nearby. Lockup: site header, decks, documents, first mentions.
- Placement: top left on pages and slides. Centred only on stickers, avatars and splash screens.
- Co-branding: our lockup left, a 1 px rule, the partner's logo at equal visual height. Never fuse the marks.

### Misuse
- No red tips. It's our magnet, not a cartoon one.
- No rotating. Poles point up.
- No gradients. Flat Unbrowse Blue only.
- No stretching, no outlines, no shadows, glows or bevels.
- Keep the gap.
- No mid-tone grounds. Use night, paper, white or blue.

In the film the mark is painted (ink outline, watercolour wash) and Uni's magnet glows. Those belong to the film and to Uni. The flat mark never glows.

---

## 3. Colour

**60% night · 30% paper and white · 10% blue.** Blue is the only accent: the logo, the primary button, the one number that matters in a section.

| Name | Hex | Use |
|---|---|---|
| Unbrowse Blue | `#1F5EFF` | Logo, primary button, key number, blue bands |
| Night | `#04060E` | Page ground |
| Field | `#7AA2FF` | Blue text and links on night |
| Paper | `#F4F6FB` | Light bands, logo tips on night |
| White | `#FFFFFF` | Light bands |
| Ink | `#0A0D16` | Text on paper |

**Neutrals** (blue-tinted, so nothing reads as plain grey): surface `#0A0E1A`, surface 2 `#101524`, line `#1C2438`, line+ `#232B44`, fg-2 on night `#A3ABBD`, fg-3 `#6B7389`, fg-2 on paper `#4A5163`, line on light `#E1E4EA` / `#C9CED8`.

**Support, small doses only:** Signal `#22D3EE` (pixel bits and Uni's eyes, nothing else), Wash `#E8EEFF` (blue tint on paper), Live `#4ADE80` and Caution `#FBBF24` (status only, never decoration).

### Contrast (WCAG 2.2)
| Pair | Ratio | Use |
|---|---|---|
| Paper on night | 18.7:1 | Body |
| `#A3ABBD` on night | 8.8:1 | Body |
| Field on night | 8.1:1 | Body, links, accent words |
| Blue on night | 4.0:1 | Large only: logo, display type, fills |
| White on blue | 5.1:1 | Buttons, blue bands |
| Ink on paper | 17.9:1 | Body |
| `#4A5163` on paper | 7.3:1 | Body |
| Blue on paper | 4.7:1 | Links on light |

Blue on night is too dark for body text. Use Field for blue words on dark grounds.

### The film's palette
The film paints the same arc: paper at the open, greige browser-land with warm warning colours (the enemy's world), night city with cyan routes, dawn back to paper. Its warm paper `#F3EBDC` and ink `#2B2233` are for painted work only. Flat brand work uses the table above.

---

## 4. Type

All four are free on Google Fonts.

| Face | Job | Setting |
|---|---|---|
| **Funnel Display** | Headlines, big numbers, the wordmark | Medium (500), −3% to −3.5% tracking |
| **Newsreader** | Lead paragraph under a headline, pull quotes | Regular |
| **Funnel Sans** | Body, buttons, UI | Regular and Medium |
| **Geist Mono** | Kickers, data, code, file names | Kickers: 12 px caps, +12% tracking, led by an 18 × 8 blue block |

Fallbacks: Helvetica Neue and Arial for the sans faces, Georgia for the serif, the system mono for code. Sentence case everywhere.

---

## 5. Layout and graphics

- **Bands.** Full-width bands alternating night, paper and white. Hero is night with the field lines. Close on a blue band.
- **Column.** One column of about 1120 px inside each band; 16 px side gutter on phones.
- **Shape.** 4 px radius on controls, 8 px on cards. No pill shapes. 4 px spacing base.
- **Field lines.** Dashed arcs rising from the poles, in Field on night or Blue on paper, fading outward.
- **Pixel bits.** Small squares in Field, Signal and white, drifting toward the poles: data being pulled in.
- **Icons.** 5 × 5 pixel icons for brand graphics; Phosphor Bold for UI.
- **Never.** Stock photos, AI-generated robots or circuit boards. Use real product, Uni, or the pixel graphics.

---

## 6. Uni and the film

**Uni** is the mascot: a rounded blue robot with a dark screen face, cyan pixel eyes, the U-magnet on a stalk on its head, round dark hands, white sneakers and a backpack with a folded paper map.

- Files: `assets/uni/uni-front.png`, `uni-happy.png`, `uni-action.png`, `uni-loading.png`, the painted mark `uni/mark-painted.png`, and ten moods in `assets/uni/moods/`.
- Uni wears the logo but never replaces it.
- Keep Uni whole, uncropped and unrecoloured, on white or paper. Other-coloured Unis appear only as Uni's crowd (the film's agent troupe).
- Uni's eyes may show the mark in pixels ("logo eyes") as a brand beat.

**The film**, *Don't Browse, Unbrowse* (96 s, hand-painted, 108 BPM), sets the story and tone. Stills in `assets/film/`: `jar.jpg` (the browser slams down over Uni), `rooftop.jpg` (the chorus on the night city), `dawn.jpg` (Uni on the route at dawn), `endcard.jpg` (lockup and end line).

Story rules from the film, for all brand work:
- **The enemy is the browser** and its spinner. Never people, never websites, never developers.
- **Sites are friendly shops.** People reading pages are happy. Uni waves to them and never mocks them.
- **Uni never breaks in, picks a lock or sneaks.** It uses the site's own app hatch, openly, next to the site's phone app.
- **The mark rhymes.** An ink drop blooms into the mark at the open; Uni's magnet flattens back into it at the close.

---

## 7. Voice: calm rebel

Three ingredients, in order:
- **Rebel.** We picked a side. Making agents drive a browser is a detour: a rented computer, a browser on it, a model paid to read every page. We fight the *browser*, never the website, developers or companies by name.
- **Speed.** Short lines. Verbs first. No warm-up sentence.
- **Aura.** Unbothered confidence. Numbers instead of adjectives. No hype, no begging.

Mantra: **Say less. Move faster. Pick a fight with the browser.**

### Volume by surface
| Surface | Volume | What changes |
|---|---|---|
| Social, launch threads, video, merch | 4–5 | Name the enemy, two-beat lines, a dry joke allowed |
| Homepage, landing heroes, decks | 3 | One sharp promise, then plain proof |
| Blog, opinion | 3–4 | Argue a position; show the evidence |
| Docs, READMEs | 1 | Exact and helpful |
| Product UI, errors, emails | 1 | What happens and what to do next |
| Token, payments, legal, network rules, papers | 0 | Careful, literal, no swagger |

### Signature moves (one or two per piece)
1. **The cut.** Two beats; the second turns. "Pages are for people. Your agent isn't one."
2. **Name the enemy.** "Stop renting a computer to read a website."
3. **Number as flex.** "67 ms." (cached; vs 7.1 s with a browser)
4. **The shrug.** "The browser was a detour. We took the shortcut."
5. **Imperatives.** "Skip the page." "Call the site."

### Never
- Hype words: revolutionary, game-changing, unlock, supercharge, seamless, leverage, empower, cutting-edge, next-gen, AI-powered, "the future of".
- Exclamation marks, rocket or fire emoji, all caps, "LFG".
- Fake edge: "hack", "break into", "bypass", "evade bot detection", "steal", "scrape anything". Sites get 30% of route calls.
- Clichéd frames: "Imagine a world where", "It's not just X, it's Y", questions you then answer yourself.
- Overclaiming (§8).

### Words
- **Unbrowse**, capital U, one word; lowercase only in code and URLs. **UNB** for the token.
- **×** in multipliers (100×). A space before units (67 ms, 7.1 s).
- **Route** = one learned way to talk to a site. **Route call**, **skill call** (never "skill fee"), **execute price**, **serving node**.
- Keep route, node, split and stake off the homepage; subpages can carry them.

---

## 8. Claims and numbers

Check `notes/unb-spec.md` and `git log` before copying a number. If this table and the spec disagree, the spec wins.

### Live (October 2026)
| Claim | Say it like |
|---|---|
| 100× faster | Only for learned, cached routes: 67 ms vs 7.1 s with a browser agent on the same task. Live: 950 ms vs 3,404 ms mean over 94 domains, 3.6× (5.4× median) [Tham, Garcia, Hahn 2026]. |
| 1000× cheaper | Because there's no VM, no browser and no page tokens. Show the three costs. |
| Sites mapped | 641 sites, 26 October 2026 (live registry). Always give the date. |
| Fresh sites | 42 of 100 fresh sites replay with no browser. |
| Works on unknown sites | Learned on first use, in a browser; after that, one call. |
| Interfaces | CLI, MCP, API. |
| Free | Free and open source. Search is free; running a route is free unless the site opts in. |

### Design (label "proposed" or "coming", or leave out)
- The peer-to-peer network, seeders, on-chain settlement. Never call it fully decentralised today.
- Detail fee split **55% contributor / 30% website escrow / 5% serving node / 5% platform / 5% bought and burned** (decided 27 October 2026, spec §47.2). Skill call 90% author / 5% burn / 5% platform. Execute price 90% site / 5% burn / 5% platform. A failed line pays nobody and costs the caller nothing, within a 25% cap on its failed lines (spec §70).
- Prices set and paid in dollars (USDC). UNB is the bond and what bounties pay builders in; no rule reads a price feed.
- One refundable bond per listing wallet, in UNB. It fills from bounty rewards and withheld earnings, and the wallet stakes it on routes it keeps checking, its own or others', where it earns part of their fees: 30% of each passed call's contributor share is pooled for the route's verifiers (spec §71, §73). Anyone may delegate UNB to a verifier. Stake never ranks an entry or moves a call. Never describe the pool share as a promised return.
- x402: built in the product only, not part of the protocol (spec §54). Don't present it as protocol payments.

### Never say
- A guaranteed return, a price target or price support. No price floor. The 5% buy-and-burn is a fixed fee rule, never described as price support. Do explain UNB's value through its mechanism: it is staked as the bond, paid use burns it, supply is fixed and only falls, so it can appreciate as use grows, and it can fall.
- That the node never solves CAPTCHAs or never passes a bot check. It can (spec §32). Public copy says nothing about bot checks beyond "learned in your own browser"; papers carry the full disclosure.
- Free-call quotas on marketing pages ("500 free calls"). It conflicts with "free and open source".

---

## 9. Channel rules

- **Public site and social:** never name Arc or Circle. Say "the chain", "the Settlement contract", "smart wallet". Papers and shared docs may name them.
- **Never state business strategy publicly** (what we aim to displace, anything about moving the token's price). Public framing is always user value.
- The seed deck is confidential, never public copy.
- Diagram labels: one to four words.
- Unshipped architecture carries a "protocol design" or "proposed" label on the graphic itself.

---

## 10. Copy library

### Hero (volume 3)
- **Kicker:** FREE AND OPEN SOURCE
- **Headline:** 100× faster. 1000× cheaper.
- **Sub (Newsreader):** Your agent uses websites without a browser. It talks to the site directly, the way the site's own app does.
- **Proof line:** 67 ms on a learned route (cached; 7.1 s with a browser). How we measure →
- **CTA:** Install Unbrowse · Read the docs

### Lines by surface
- Social: "Pages are for people. Your agent isn't one." · "Your agent is renting a computer to read a website." · "Stop paying a model to read HTML." · "67 ms. The browser hasn't finished loading the cookie banner."
- Homepage: "Your agent uses websites without a browser." · "Every site, as an API your agent can call."
- Product UI: "Learning airbnb.com. About a minute the first time." · "Route saved. Next call skips the browser." · "No route for this yet. Want to learn it now?"
- Network (volume 0): "No price floor. A bond lets you list; it never ranks you." · "Prices are in dollars, paid in dollars. UNB is the bond you stake to list."

### Tagline bank
Don't browse. Unbrowse. · Skip the page. · Pages are for people. · The web, minus the browser. · Faster than the page loads. · Built for agents. Paid to sites.

### Launch thread (volume 4)
1. Your agent is renting a computer to read a website. Then the next agent does it again. *(og-banner-dark)*
2. Every site already has a back door for its own app. Unbrowse learns it once. After that, your agent calls the site directly.
3. 67 ms on a learned route. 7.1 s with a browser. Live over 94 domains: 3.6× faster. *(card-cost-speed-benchmark)*
4. Never seen the site? It's learned the first time you use it, in your own browser. After that, one call.
5. Free and open source. CLI, MCP, API. Don't browse. Unbrowse.

### Network thread (volume 0, label "proposed")
1. Proposed: every agent runs a node. Nodes learn routes from pages they already load and list them on an open registry. *(diagram-network-abcd)*
2. One call: search free, pay a signed USDC voucher, fetch the route from any node that holds it and check it against its content identifier, call the site from your node. *(diagram-five-step-call)*
3. Where a detail fee goes: 55% to the node that learned it (70% of that to the entry that served, 30% shared with the wallets staked on the route), 30% to the website, 5% to the node that served it, 5% bought and burned, 5% to the platform. Nothing is minted for it. *(diagram-fee-split)*

---

## 11. Assets

| File | Size | Purpose |
|---|---|---|
| `brand/brand-guide.html` | page | Visual guide: logo, colour, type, Uni, film, assets |
| `brand/tokens.css`, `brand/tokens.json` | | Design tokens |
| `assets/logo-magnet.svg` | 64u | Mark for night grounds (paper tips) |
| `assets/logo-magnet-light.svg` | 64u | Mark for light grounds (ink tips) |
| `assets/logo-magnet-mono.svg` | 64u | One-colour mark |
| `assets/app-icon.svg` | 64u | App icon and favicon |
| `assets/logo-lockup-dark.svg`, `-light.svg`, `-mono.svg` | 420 × 93 | Lockups, name outlined |
| `assets/token-unb.svg` | 128 × 128 | UNB badge |
| `assets/og-banner-dark.svg` | 1200 × 630 | Social card: "Every site, as an API your agent can call." |
| `assets/og-banner-light.svg` | 1200 × 630 | Research card: "Mining the machine web." |
| `assets/x-header-banner.svg` | 1500 × 500 | Profile header, blue band; bottom left kept clear for the avatar |
| `assets/diagram-five-step-call.svg` | 1200 × 460 | One call in five steps (protocol design) |
| `assets/diagram-fee-split.svg` | 1200 × 560 | 55 / 30 / 5 / 5 / 5 detail fee split; the contributor's 55% splits 70 / 30 with the route's pool (protocol design, 31 October 2026) |
| `assets/diagram-network-abcd.svg` | | How a newcomer gets a route (README §6.0) |
| `assets/card-cost-speed-benchmark.svg` | 1200 × 630 | Measured speed, with sources |
| `assets/png/*.png` | | PNG exports of the cards and banners for upload |
| `assets/uni/` | PNG | Uni poses, ten moods, the painted mark |
| `assets/film/` | 1280 × 720 JPEG | Four stills from the film |

Retired with v1: `logo-mark.svg` and `logo-monochrome.svg` (the squircle route glyph), the periwinkle and carbon palette, Inter, Source Serif 4 and JetBrains Mono. The Node app concept screens in `prd/shots2/` and `prd/mock2/` still use the v1 palette; label them concept UI until they're redrawn.

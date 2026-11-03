# X article, 3 November 2026: Unbrowse: Get Paid While Your Agent Browses

Written using the structural blueprint of the viral Feb 4 post (*Unbrowse: 100x Faster Than Browser Automation*).

## Why the Feb 4 article worked (and how this replicates the pattern)

1. **One-line accusation hook + concrete verbs:**
   - *Feb 4:* "Your @openclaw agent is browsing the web like a human. That's the problem. Every time your agent needs to do something on a website — check prices, place a trade, submit a form — it launches Chrome..."
   - *This article:* "Your agent is mapping the internet for free. That's the problem. Every time your agent needs to do something on a website, check Polymarket odds, search Airbnb, submit a form, it launches Chrome... Then the task ends, and your agent throws that API away."
2. **The Side-by-Side Receipt (`01-loop.png`):**
   - *Feb 4:* `Launch Chrome 5s / Load page 3s ... Total 12s` vs `GET /api/markets/election — 200ms`, then scaled 10×.
   - *This article:* 1,000 isolated agents learning `GET /api/markets/election` (`$126.00 burned / $0.00 earned`) vs your agent learning it once (`$0.126`) and the next 999 agents fetching your route in 67ms and paying you in USDC.
3. **"It's Not Just Reading" → "It's Not Just One Route":**
   - Expands from a single `GET` call to `POST` actions, multi-step workflow skills (90% in USDC), and missing-site bounties (40% + 50% in UNB).
4. **3-Step Verb Mechanism ("How Unbrowse Works"):**
   - **1. Capture → 2. Publish → 3. Earn**, closed with a three-beat cadence: *One browse session. Permanent route income. No crawler to run.*
5. **The 6-Row Comparison Table ("The Numbers", `03-gas-and-bond.png`):**
   - Contrasts **Isolated Browser Agent** vs **Your Agent on Unbrowse** across discovery cost, upfront bond (`0 UNB`), listing gas (`0 gas`), sign-in (`None`, 12-word wallet), fee share (`38.5%–60%` / `90%`), and gasless claiming (`$0 gas` via payer backstop).
6. **"Skills That Compound" → "Routes That Compound":**
   - Concrete named examples (Polymarket, Airbnb) + how half of every payout stakes on the routes it came from so your agent's own daily traffic earns the 16.5% verifier pool.
7. **The 4-Step Absurdity Close ("The Bigger Picture") + 3-line Open Source install:**
   - Contrasts Scraper APIs, Cloud Browsers, and Isolated Local Agents (the 4-step waste list) before closing with `npm install -g unbrowse`.

## Rebuild and check

```
node ~/.claude/skills/x-article/scripts/build.mjs notes/x-article-2026-11-03-earn
node ~/.claude/skills/x-article/scripts/check-kit.mjs notes/x-article-2026-11-03-earn
```

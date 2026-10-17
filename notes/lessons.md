# What went wrong, and what changes (source for the investor memo; figures from Kata, dated)

## What happened
- **Launch spike, then decay.**
  - GitHub stars per month: Feb 393, Mar 198, Apr 46, then 13–47 a month; 767 in total by September 2026. About three quarters came in the first two months.
  - npm `unbrowse` downloads peaked at 17.6k in June 2026 and fell to 3.8k in September. Between releases there are only 10–30 a day; the release-day spikes look like mirrors and scanners.
  - Anonymous API keys: 2,054 created in July, 84 in August.
- **People activated, nobody paid.** 14 days to 12 October 2026, real people only:
  - 8,291 visitors → 90 sign-ups (1.1%) → 60 connected a key or MCP → 44 first successful call → 0 paid, 0 checkouts started.
  - MAU 107, DAU 8.
- **They did not come back.** As of 15 October, of 37 real accounts, 28 used it on one day only, 9 returned a second day, and 2 used it on three or more days.
  - 15% of "successful" scrapes returned under 2 KB (likely empty or walled), so the success rate overstated value.
- **Revenue ≈ $0 throughout.** Two v1 keys ever held a paid balance; the current service has 0 payers.

## Why it did not sustain
1. **Nobody could pay.** Card payments were off, x402 was not live, and per-account billing never shipped. The heaviest user made ~55 calls a month against a 500-call free tier, so the meter never triggered.
2. **The price kept changing.** Six or more competing price models in as many weeks.
3. **Hosted infrastructure ate the advantage.**
   - Cloud indexing cost ~$600 a month for 20 indexers, and total infrastructure $1.5–2k a month.
   - That made a hosted Unbrowse only slightly cheaper than running a browser.
   - Protected sites still broke unpredictably.
4. **The users we had did not need us.** Mostly coding agents reading GitHub, docs and blogs, where a plain fetch already works, so they had no reason to return.
5. **No chosen customer**, and engineering time went to deploy plumbing rather than selling. Of 662 commits after 2 October, 4 were about billing.
6. **Runway outran revenue.** About two months of runway on a $10k angel round. A large raise was unrealistic, so the business could not be carried on equity alone.

## What the new design changes, and what it does not
- **Changes the cost structure.**
  - Indexing moves onto users' own nodes as they browse, and calls run on the user's machine. The operator no longer pays for cloud indexers or browsers.
  - That is what makes commodity pricing possible: search free, running the route free, details at $0.0001.
- **Pays the supply side.** Contributors earn 55% of every detail fee and websites 30%, so mapping and upkeep no longer depend on one company's payroll.
- **Uses a payment rail that exists.** Circle Gateway nanopayments on Arc, so being paid no longer waits on a billing system we build ourselves. It still has to be shipped and tested end to end.
- **Does not create demand.**
  - At $0.0001, today's real usage (a few hundred calls a month) is worth about $0.03 a month to the whole network.
  - $1,000 a month of network revenue needs about 10 million detail fetches a month.
  - The plan therefore has to win volume: agent frameworks and hosted-client listings (e.g. Circle's Agent Marketplace) where agents already look for tools. A launch does not do that by itself.
- **Does not fix reliability on walled sites**, which remains the product's weakest point.

## Whitepaper (public): one paragraph only, in §16, no private numbers
Running the hosted service taught one lesson the protocol is built around. When one operator pays for cloud indexers, browsers and proxies, the service ends up only slightly cheaper than an agent driving a browser itself. So the protocol moves that work onto the machines that already do it, users' own nodes as they browse, and charges only for the result, the route's details. The infrastructure the operator pays for is then close to nothing, which is what lets search and execution be free and details cost a hundredth of a cent.

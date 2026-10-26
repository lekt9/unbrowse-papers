# Pricing and launch volume: reference points (2026-10-24)

**Recommend a $0.01 default per detail fetch.** Reused ~5 times it costs the agent 0.2c a use, inside the 0.06c–1.6c band for one scraped page, and it matches the median x402 listing and Cloudflare's own pay-per-crawl example. Expect open supply to push it down; 0.1c needs 10x the fetches for the same profit.

Charts: `pricing-benchmarks.png` (price ladder), `profit-by-when-v2.png` (3 scenarios). Model: `curve_v2.py` → `plot_v2.py`, reusing `../model/unit_econ.py`.

## 1. Price per request (normalised to $ per page/request)

| Comparable | Unit priced | $ / request | Src |
|---|---|---|---|
| The Graph (open network) | query | 0.00002 list; 0.000039 realised Q2'24 | [1][2] |
| RapidAPI | floor above 500k calls/mo; 20% marketplace fee | 0.00003 | [3][4] |
| Zyte API | HTTP / browser, tier 1→5, $500 commit→PAYG | 0.00006–0.0013 / 0.00048–0.016 | [5] |
| ScrapingBee | credit ($0.00006–0.0002); JS 5 cr, stealth 75 cr* | 0.00029–0.015 | [6][7] |
| Jina Reader | output tokens, ~$0.045–0.05/M; 10–30k tokens/page* | 0.00045–0.0014 | [8] |
| Firecrawl | 1 credit/page; Scale yearly → Hobby monthly | 0.0006–0.0038 | [9] |
| Browserless | 30 s unit, included → overage | 0.0008–0.002 | [10] |
| Browserbase | $0.10–0.12/browser-hour; 30 s/page* | 0.0008–0.001 | [11] |
| Apify Store actors | per result (sample listings)* | 0.001–0.007 | [12] |
| Bright Data Web Unlocker | successful request, Scale → PAYG | 0.0013–0.0015 | [13] |
| Exa | contents → search+contents → deep | 0.001 / 0.007 / 0.012–0.015 | [14] |
| Tavily | extract URL → basic search credit | 0.001–0.008 | [15] |
| SerpApi | search, 54M plan → Starter | 0.002–0.025 | [16] |
| x402 Bazaar | listing price, median / mean (n=27,803, 21 Oct 2026) | 0.01 / 0.139 | [17] |
| Cloudflare pay-per-crawl | publisher sets one per-request price; docs example | 0.01 | [18] |
| Skyfire | seller sets price per request; not public | — | [19] |
| **Unbrowse** | hosted call today / proposed fetch / per use at 5 reuses | 0.001 / 0.01 / 0.002 | memory |

\* our normalisation or third-party figure.

## 2. Launch volume and growth (real paid usage, not emissions)

| Project | Paid usage / revenue | Implied growth | Src |
|---|---|---|---|
| x402 (all sellers) | median seller $0.01–0.13/mo; 91 of 37,495 wallets earn organically; adjusted volume $1.19M/mo May 2026, −77% from Nov 2025 peak | falling | [20][21] |
| x402 top sellers (7 d to 23 Oct 2026) | #1 X Pay $2,851/wk; StableEnrich (data) $321/wk; Exa $110/wk; top-50 median $39/wk | — | [22] |
| Exa | ~$880k ARR Sep 2024 → ~$10M Sep 2025 (Sacra est.) | 11x/yr ≈ 22%/mo | [23] |
| Apify | revenue $6.4M 2023 → $13.3M 2024 (Latka) | 2.1x/yr ≈ 6.4%/mo | [24] |
| Apify Store | creators "tens of thousands $/mo" mid-2023 → >$500k/mo Nov 2025 | ≈ 7–11%/mo, unverified | [25][26] |
| Browserbase | >$3M revenue, 1,000+ customers at Jun 2025 Series B | n/a | [27] |
| Tavily | ~$2.8M 2025 revenue, inferred from $275M at ~98x (Sacra) | n/a | [28] |
| Firecrawl | 350k users Aug 2025; no revenue published | n/a | [29] |
| The Graph | query fees $113k/quarter vs $17.6M indexing rewards (Q2 2024) | +160% QoQ, from tiny base | [2] |
| Helium | data-credit burn ~$6.2k/day → $30.9k/day Q1→Q3 2025 (forum; DeFiLlama says inflated by peg) | unverified | [30] |
| Filecoin | ~95% of block rewards not tied to paid demand; FIP-0118 (Oct 2026) shifts rewards to paid storage | n/a | [31] |
| Grass, Kled, Ocean | no audited paid-revenue figures; Kled claims a $12M 2-yr licence deal | unverified | [32] |
| **Unbrowse today** | 0 payers; 72 real calls in 14 days (12 Oct 2026) | — | memory |

## 3. What sets the price

| Driver | Evidence | Effect on our default |
|---|---|---|
| **Open supply → price falls to cost** | The Graph: $4 → $2 per 100k queries; fees 0.6% of rewards. Bright Data cut Unlocker 50% (Jan 2025). x402: 31k listings, median seller earns cents | Default is a ceiling, not a floor. Plan for drift down |
| **Value of the result vs cost** | Plain HTTP 0.006c; browser + anti-bot 0.05–1.6c; search 0.1–2.5c. Price follows how hard the page is and what the answer saves | One default is wrong for hard sites; let contributors price up |
| **Reuse / caching** | SerpApi bills no cached searches; Graph and Exa bill per call. Our fetch is reused ~5x, so per-use price is fetch ÷ 5 | 1c fetch = 0.2c per use: competitive. 0.1c = 0.02c: below everyone but The Graph |
| **Unit: credit vs request vs subscription** | Firecrawl, Tavily, ScrapingBee, Exa sell credits/plans with 2–4x spread between top-up and volume tiers | Per-fetch is simplest for agents; volume tiers later |
| **Site-owner pricing** | Cloudflare pay-per-crawl: one flat per-request price per domain; docs show $0.01 | Verified site owners should set a floor (decided 16 Oct) |
| **Demand, not supply, is scarce** | x402: 164k endpoints listed, 63k down; top 1% of merchants take 79% of money | Volume, not price, decides break-even |

## Scenarios at 1c per fetch (profit-by-when-v2.png)

| | Month-1 fees (fetches) | Anchor | Growth | Anchor | Break-even | Cash to raise |
|---|---|---|---|---|---|---|
| High | $12.4k (1.24M) | #1 x402 seller | 22%/mo | Exa | month 8 | $0.10M |
| Mid | $1.4k (139k) | StableEnrich (x402) | 9%/mo | Apify Store | none in 10 yrs | $1.5M by m60, still falling |
| Low | $171 (17k) | top-50 x402 median | 6.4%/mo | Apify | none in 10 yrs | $1.7M by m60, still falling |
| High at 0.1c | same fetches, fees ÷10 | | | | month 22 | $0.46M |

Break-even once own routes dilute to 10%: ~$209k fees/mo = 21M fetches at 1c, about 1/6 of all x402 volume today. Growth is held 24 months, then halves yearly (assumption). Fetches = fee $ ÷ $0.01 (assumption: comparables price near the x402 median).

## Not verified
Apify Store growth (secondary); Browserbase, Tavily, Exa revenue (Sacra/press estimates); Jina per-page price; ScrapingBee credit multipliers; Helium burn; Grass/Kled/Ocean revenue; Skyfire fees; x402 seller data (self-published on-chain analyses, wash trading possible). No comparable publishes month-1 paid volume; all starts are mid-life numbers used as proxies.

## Sources (accessed 2026-10-24)
1. thegraph.com/pricing (updated 2026-05-28) · 2. cryptonews.net/news/analytics/29897186 (Messari Q2 2024, 7 Oct 2024) · 3. docs.rapidapi.com/docs/monetizing-your-api-on-rapidapicom · 4. docs.rapidapi.com/docs/payouts-and-finance · 5. zyte.com/pricing · 6. help.scrapingbee.com/en/article/available-plans-explained-kbinm · 7. firecrawl.dev/blog/scrapingbee-pricing · 8. jina.ai/reader; parallel.ai/articles/jina-ai-reader-vs-parallel (2026) · 9. firecrawl.dev/pricing · 10. docs.browserless.io/overview/unit-consumption; browserless.io/pricing · 11. sacra.com/c/browserbase · 12. apify.com/shirant/toxalinked/pricing; apify.com/hypebridge/eater/pricing · 13. brightdata.com/pricing/web-unlocker · 14. exa.ai/docs/changelog/pricing-update (3 Mar 2026) · 15. docs.tavily.com/documentation/api-credits · 16. serpapi.com/pricing · 17. dev.to/flezon0199466/state-of-x402-on-base-a-data-snapshot-october-2026-li2 · 18. developers.cloudflare.com/ai-crawl-control/features/pay-per-crawl/use-pay-per-crawl-as-ai-owner/crawl-pages · 19. docs.skyfire.xyz/docs/skyfire-api-service-direct-integration · 20. dev.to/scriptmasterlabs01/how-many-businesses-actually-earn-money-on-x402-91-of-37495-and-one-sellers-self-audit · 21. Artemis via CryptoSlate, cited in rzlt.io/blog/agentic-payments-2026-x402-explainer · 22. github.com/ciperx/x402-market-gaps (data 23 Oct 2026) · 23. sacra.com/research/exa-at-10m-growing-11x-yoy · 24. getlatka.com/companies/apify · 25. blog.apify.com/programmer-passive-income-web-scraping · 26. everydev.ai/developers/apify · 27. aimmediahouse.com/ai-startups/browserbase-raises-40-million-series-b-as-demand-for-ai-web-automation-accelerates · 28. sacra.com/c/tavily; nebius.com/newsroom (10 Feb 2026) · 29. firecrawl.dev/press/firecrawl-series-a-press-release.pdf · 30. blockeden.xyz/forum/t/…/883; defillama.com/fees/helium-network · 31. cryptobriefing.com/filecoin-fip-0118-block-rewards-paid-storage (16 Oct 2026) · 32. solanacompass.com/news/kled-ai-signs-12m-data-deal-calls-marketplace-officially-profitable

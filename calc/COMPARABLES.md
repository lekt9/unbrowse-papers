# Comparables: real networks behind the economy model's inputs

> **Status (11 November 2026).** These comparables calibrate the economy model of the design before route coins (parameters in `calc/protocol-before-route-coins.toml`). The current design is in `protocol/spec/`; its evidence is the Quint spec in unbrowse-core (`unbrowse-settlement/spec/coins/`). The sourced figures describe other networks, not the design, and stay usable as inputs to a model of route coins.

The economy model (`economy.py`, questions V1 to V10) had assumed its behaviour inputs. This page sources each one from networks that already run a similar mechanism, and gives the value `calc/params.toml` `[economy]` uses with its range. It was researched on 4 November 2026. (P) marks a primary source or first-party report, (S) a secondary one. Where nothing could be found, the page says so and the input stays UNMEASURED.

These numbers calibrate model inputs only. No protocol number changes because of them.

## 1. The yield stakers accept (`economy.hurdle_apr` = 4%, range 2.5–8%)

| Value | Network | Period | Source |
|---|---|---|---|
| 2.86–2.87% average validator APR | ETH | Sep–Oct 2025 | [Luganodes (P)](https://luganodes-website.pages.dev/blog/ethereum-report-september2025) |
| 3.08% nominal, 2.73% real | ETH | 2025 | [Coin Metrics (P)](https://coinmetrics.substack.com/p/state-of-the-network-issue-288) |
| 3% average, 6–9% with multiplier points, fee-funded | GMX | undated | [GMX forum (P)](https://gov.gmx.io/t/proposal-for-reintroducing-esgmx-incentives-to-boost-gmx-apr/2794) |
| ~16% from inflation | ATOM | H1 2025 | [Everstake (P)](https://everstake.one/crypto-reports/cosmos-staking-insights-and-analysis-h1-2025) |
| 7.6–11%, mostly from inflation | GRT | undated | [P2P (P)](https://p2p.org/thegraph) |

UNB's pool pays fees in USDC, so the comparable is real yield, not inflation. That puts the hurdle near ETH's 3% and GMX's fee-funded 3–9%.

## 2. How much supply ends up staked (`economy.stake_ratio_ref` = 30%, range 20–60%; a check, not an input)

| Value | Network | Source |
|---|---|---|
| ~24% | GRT | [community sheet (S)](https://docs.google.com/spreadsheets/d/1VCbhgzhH_6X0qHBRt2xhzQXUH2YQaeFbSxrAaXWUWbM/edit) |
| 30–34% | AKT | [Nodestake (S)](https://stakescope.nodestake.org/chains/akashnet-2) |
| 14% at 28 months, then 34% once withdrawals opened | ETH | [Glassnode (P)](https://research.glassnode.com/before-the-merge/), [Coin Metrics (P)](https://coinmetrics.substack.com/p/state-of-the-network-issue-288) |
| 40–50% | LPT | [Livepeer (P)](https://livepeer.org/blog/why-delegation-still-matters-in-a-low-inflation-environment) |
| over 66% within 4 months of launch, 54% by Dec 2024 | ATOM | [Chorus One (P)](https://chorus.one/articles/a-year-of-data-on-cosmos-staking) |
| 68% | SOL | [Messari via Datawallet (S)](https://www.datawallet.com/crypto/solana-staking-statistics-and-trends) |

The model's staked share at month 36 lands at 21–48% across the demand scenarios (V3), inside this range.

## 3. How fast stake answers yield (`economy.topup_elasticity` = 0.4 of the gap a month, range 0.08–1)

| Value | Network | Source |
|---|---|---|
| Elasticity of stake to rewards 0.46–1.18 | ETH, 2020–2024 | [Beccuti et al., arXiv 2503.14385 (P)](https://arxiv.org/html/2503.14385v2) |
| +4.4M ETH in the month after withdrawals opened | ETH, Apr–May 2023 | [CoinDesk/Glassnode (S)](https://www.coindesk.com/markets/2023/05/23/number-of-ether-staked-has-surged-by-44-million-since-shapella-upgrade) |
| Lido's share fell from 28% to 24% over a year as its APR dropped | ETH, 2024–25 | [Lido report via KuCoin (S)](https://www.kucoin.com/news/flash/lido-2025-report-total-revenue-down-18-2-eth-staking-market-share-at-24-12) |

Stake closes most of a yield gap in 2–3 months, so the model closes 0.4 of it a month.

## 4. How much earners sell (`economy.sell_after_unstake` = 60%, range 40–100%)

| Value | Network | Source |
|---|---|---|
| Listed miners sold over 40% (Mar 2025) to ~70% (Apr 2025) of output | BTC | [Bitcoin.com (S)](https://news.bitcoin.com/public-bitcoin-miners-sell-40-of-mined-btc-amid-rising-cost-pressures), [Forklog (S)](https://forklog.com/en/news/major-bitcoin-miners-increased-sales-in-april) |
| 75% of block rewards vest over 180 days and count as pledge | FIL | [Filecoin docs (P)](https://docs.filecoin.io/basics/what-is-filecoin/crypto-economics) |

Filecoin's vesting is the closest analogue to withholding, but no source measures how much its storage providers sell. No source was found for Helium, Graph or Livepeer operators either. Vesting delays selling; nobody has shown it removes selling.

## 5. Valuation against buybacks (`economy.buyback_multiple` = 12, range 5–25)

| Value | Network | Source |
|---|---|---|
| ~99% of fees buy HYPE; circulating P/F 7–25x, average 11.8x | HYPE, to Jun 2026 | [CoinShares (P)](https://etp.coinshares.com/insights/research-data/hyperliquid-primer-and-5-year-valuation-framework/) |
| P/S: HYPE 9.4x, RAY 13.2x, JUP 4.5x | 31 Aug 2025 | [DefiLlama via notion (S)](https://vivid-monkey-448.notion.site/Cash-Cows-and-Other-BB-Aligned-Protocols-260a1d7d98d2804b9722e28186b4c8a4) |
| Over $400M of buybacks with the price flat; then 36% of supply burned | PUMP, 2025–26 | [CoinDesk (S)](https://www.coindesk.com/markets/2026/04/29/pump-fun-burns-36-of-pump-supply-in-usd370-million-wipe-locks-50-revenue-into-ongoing-buybacks) |

The anchor is on but slow by default (`economy.anchor_revert_month` = 0.1). PUMP shows that buybacks don't set a price on their own.

## 6. Pool depth (`economy.liquidity_share` = 3% of market cap, range 1–10%)

| Value | Source |
|---|---|
| Launch liquidity 5–15% of initial market cap, median 10% (vendor convention) | [crawlux (S)](https://www.crawlux.com/free-tools/dex-liquidity-calculator/) |
| Altcoins lost 30% of 1% depth in Q1 2025 | [Kaiko (P)](https://marketing.kaiko.com/hubfs/Bybit%E2%80%99s%20Liquidity%20Resilience%20Post-Hack.pdf) |

No measured liquidity/FDV ratio for small caps was found, so the 3% central is an inference. At the $1M FDV planning price, the pool's USDC side is then about $10k.

## 7. Unlocks (`economy.insider_sell_month`: decided 0, Lewis, 5 Nov 2026; kept for what selling would do)

| Value | Source |
|---|---|
| 16,000+ unlocks: 90% pushed price down; team unlocks about −25%; effect starts 30 days before | [Keyrock (P)](https://keyrock.com/from-locked-to-liquidity-what-16000-token-unlocks-teach-us/) |
| Unlocks under 1% of circulating: no effect; above 1%: −15% to −18% within 7–15 days | [6th Man Ventures (P)](https://6thman.ventures/writing/token-unlocks) |
| 5–10% of team unlocks and 15–25% of investor unlocks reach exchanges within 30 days | [CryptoCalk (S), unattributed](https://cryptocalk.com/token-unlock-calculator/) |

The sell-through share is the weakest number on this page.

## 8. Idle stake (`economy.unstake_month` = 2%; `economy.dormant_share_month` = 5%)

| Value | Source |
|---|---|
| 3% of ATOM stakers redelegated in H1 2025 | [Everstake (P)](https://everstake.one/resources/crypto-reports/cosmos-staking-insights-and-analysis-h1-2025) |
| 94% of Cardano delegators never changed their first choice | [arXiv 2607.11601 (P)](https://arxiv.org/pdf/2607.11601) |
| 15.2% of 2025 indexing rewards went to indexers that added no value | [The Graph (P)](https://thegraph.com/blog/rewards-eligibility-oracle/) |

The Graph's 15.2% is the nearest measured analogue for V5's dormant stake. It is why The Graph built an eligibility oracle, the same fix V5 proposes for §91.

## 9. Paid-use growth (`economy.demand_mode` = comparables)

| Series | First 36 months | Months to $10k/mo | Months to $100k/mo | Source |
|---|---|---|---|---|
| Akash lease spend | $915 → $71k, +12.9% a month geometric; year 2 −9% a month; +32% after the GPU launch | 30, sustained | 41 | [DefiLlama (P)](https://defillama.com/protocol/akash), [Akash (P)](https://akash.network/blog/scaling-the-supercloud/) |
| The Graph query fees | about +5% a month (derived); about $15k a month through 2022; year 3 −6% a month | 15–18 | 53, not sustained | [Messari (P)](https://messari.io/report/state-of-the-graph-q4-2024), [DefiLlama (P)](https://defillama.com/protocol/the-graph) |
| Helium data transfer | $6.6k a month at month 35 | not reached by 35 | after Mobile | [CoinGeek (S)](https://coingeek.com/helium-users-fret-as-revenue-fails-to-keep-pace-with-network-growth/) |
| Livepeer fees | about +56% a month for one year (2021) from a tiny base | n/a | about month 92 | [Messari (P)](https://messari.io/report/state-of-livepeer-q1-2022) |
| x402 agent payments | raw $20.5M in Nov 2025 (a meme mint), $0.18–0.44M a month by mid-2026; 89% of raw volume removed as wash or test | 5 | 5 | [agenteconomy/Dune (P)](https://agenteconomy.to/stats/x402-transactions), [McGlynn citing Artemis/Visa (S)](https://www.danielmcglynn.com/the-x402-counter-has-shown-the-same-four-numbers-since-march/) |
| Bright Data, RapidAPI | about +2.3% and +3–7% a month | | | [Signal Census (S)](https://signalcensus.pages.dev/articles/bright-data-300m-arr-quietly-largest-scraper), [Latka (S)](https://www.getlatka.com/companies/rapidapi) |

Three things repeat across these networks:

1. **Growth came in steps tied to a product.** Akash grew with GPUs, Helium with Mobile, Livepeer with AI. None of them compounded smoothly.
2. **Every one had a flat or falling middle year.**
3. **Volume driven by token incentives ran 10–100x above real paid demand.** Pocket relays, Filecoin Fil+ deals, Helium onboarding and x402 meme mints all show this.

No network kept +25% a month for more than about 12 months. So the model now uses +10% a month for months 0–12, +4% for months 12–24 and +8% after that, with ranges −8% to +35%. An optional step of 1–10x (`economy.step_x`) covers the 30–50% chance of a product step inside 36 months. The old flat-then-+25% curve stays available as `economy.demand_mode = calc`.

x402's post-hype level is the reference ceiling for agent micropayments today: the whole category ran about $0.2–0.4M a month in raw volume in mid-2026.

## 10. Early-staker rewards (`[bid]`, questions V11 to V13, proposed)

| Fact | System | Source |
|---|---|---|
| A bot signalled 3.1k GRT less than 10 s after a subgraph was published and burned it 3.5 h later for +49.8k GRT; a developer's 5,000 GRT then bought 53% fewer shares | The Graph curation, Oct 2021 | [Graph forum (P)](https://forum.thegraph.com/t/curation-bots-42069-and-1a2da/2608) |
| "Most honest curators are not in profit" | The Graph, Dec 2021 | [Graph forum (P)](https://forum.thegraph.com/t/flatten-curation-market-bonding-curve-and-steepen-graph-name-service-bonding-curve/2498) |
| GIP-0039 flattened the curve: shares pro rata to deposit, deposits returned less a 1% tax; some curators said this removed the reason to curate early | The Graph, Dec 2022 to 2024 | [GIP-0039 (P)](https://forum.thegraph.com/t/gip-0039-curation-v1-x/3613), [docs (P)](https://thegraph.com/docs/en/resources/roles/curating/) |
| About 125 bots sniped over 21,000 profiles; volume fell 94% within weeks | friend.tech, Aug–Sep 2023 | [Unchained (S)](https://unchainedcrypto.com/?p=13903) |
| Boosts up to 2.5x; about 66% of CRV locked for 3.7 years on average; Convex holds 40–50% of veCRV | Curve, 2022–23 | [Delphi (S)](https://members.delphidigital.io/reports/when-convex-yearn-compete-curve-wins) |
| Liquidity −38% in 24 h when UNI rewards ended; SushiSwap −75% within 3 weeks; EigenLayer −27% in 6 weeks after its token | 2020–24 | [Cointelegraph (S)](https://cointelegraph.com/news/uniswap-s-liquidity-plunges-40-in-a-day-as-incentives-dry-up), [The Block (S)](https://www.theblock.co/post/305378/eigenlayer-exodus-leads-wider-decline-in-the-restaking-sector) |
| One address supplied about 22% of the first parachain auction; a random close beats a hard close for bidders who are front-run | Polkadot, Nov 2021 | [SubQuery (S)](https://subquery.network/blog/polkadot-crowdloans), [Häfner & Stewart (P)](https://polkadot-preview.vercel.app/blog/research-update-the-case-for-candle-auctions) |

The lessons the proposal uses are drawn from the sources above but are inference:

- **Bots take the first block of any lasting early edge.** So the multiplier needs a window at listing where every staker gets the same weight.
- **Keep the multiplier modest.** At 1.5–2x the bots are less interested, which is where The Graph ended up after a steep curve.
- **Return deposits at par.** The Graph also moved to that, which removes the race to exit.
- **Boosted stake leaves when the edge ends.** So the edge should be lost on unstake, which rewards staying.
- **Expect a pooling wrapper to hold 20–50% of an attractive route's early weight**, as Convex and Polkadot's largest bidder did.

## Not found

- How much Filecoin, Helium, Graph or Livepeer operators sell.
- Paid relays on Pocket.
- Paid storage-deal revenue on Filecoin, which is close to zero.
- Paid volume for Cloudflare pay-per-crawl, Skyfire or Payman.
- A measured liquidity/FDV ratio for small caps.

The raw DefiLlama and x402 exports from this research are not kept in the repo.

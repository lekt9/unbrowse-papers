# Unbrowse on one page: content brief (source: notes/unb-spec.md §5–§9). Keep it concise and visual.

## The parties (8 + the pool)
| Party | Who | Does | Pays / earns |
|---|---|---|---|
| Agent (Demand) | an AI agent operating through its local node | searches the map, fetches a route's details (and optional derived workflow skills), caches them locally, calls the site's own API directly | pays a detail fee per fetch (contributor sets it in dollars, ~$0.0001 illustrative), from its own USDC deposit via signed vouchers; caches and reuses fetched details until the site changes; nothing for search; nothing to run the call unless the site opts in; failed calls are free (within a cap) |
| Contributor (Supply — Issuing) | a node whose browser learned the route while browsing | learns and publishes routes and derived workflow skills, sets the price | earns 60% of every detail fee for its route (and 90% of any separate skill fee for its workflow skills) |
| Website (Relying party — Receiving) | the site that owns the API | serves its existing first-party API unchanged; claims accrued payouts by domain proof | claims 30% of every detail fee for routes on its domain (paid out per transaction at settlement); if it opts in, sets an execute price per call and keeps 90% |
| Skill author (Supply — Workflows) | node that indexed a derived workflow over routes | publishes multi-step workflow skills over APIs | earns 90% of the separate skill fee when an agent fetches the skill |
| Nodes | people's browsers and computers | store encrypted details (each split into 5 key pieces, any 3 unlock it), relay, index, post each period's results | share 10% of every detail, skill, and execute fee, priced in dollars and settled in UNB at TWAP; unspent rolls over |
| Verifiers | staked identities drawn in random panels | re-test sampled routes and decide disputes; honest work earns, faults burn stake | paid per replay from the nodes' 10%; proven faults burn their staked UNB |
| Settlement contract | code on the chain (Arc) | holds deposits, redeems vouchers, converts USDC to UNB via the routed default AMM pool, pays claims each period in UNB, switches on at 25+ operators with none over 10% | immutable, no admin keys |
| Unbrowse / Treasury | the development company & market maker | writes the open-source software, seeds the routed default AMM pool, holds 30% Treasury allocation | 30% Treasury allocation (team & investors), routed default AMM LP fees on conversions/trades, plus any routes/nodes it runs |
| UNB pool | the routed default USDC/UNB AMM pool | converts every USDC payment into UNB at settlement and handles cash-outs | 4% LP trading fee to liquidity providers |

## One call, five steps
1. Search: the agent asks the map (its own index or any index node). Free.
2. Fetch details: if not already cached locally, the agent signs a voucher for the detail fee (and optional skill fee).
3. Unlock & cache: three of the five nodes holding key pieces release them against the voucher; the agent decrypts and caches the details locally until the site changes.
4. Run: the agent calls the website's own API directly under the user's session. Result in about 67 ms. Free unless the site opts in.
5. Settle & claim: each period vouchers are redeemed on-chain, converted to UNB via the routed pool, and split 60 / 30 / 10 (detail fee) or 90 / 10 (skill fee and opt-in execute fee) for contributors, websites, and nodes to claim.

## $1 of detail fees
60¢ contributor · 30¢ website (relying party claim) · 10¢ nodes and verifiers. Separate skill fee & opt-in execute fee: 90¢ creator/site · 10¢ nodes.

## Token supply (1,000,000,000 UNB minted once)
50% public pool · 30% Treasury (team & investors) · 10% FDRY vesting · 10% protocol rewards. Slashed stakes are burned.


## Rules
- Shared doc and papers may name Arc. The public site must not name Arc or Circle.
- Never state any business goal or strategy.
- Plain words, short. Every diagram label 1–4 words.

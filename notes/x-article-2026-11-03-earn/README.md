# X article, 3 November 2026: Make money while your agent browses the internet

Companion piece to Part 1 (`../x-article-2026-11-01/`, why the map is peer to peer) and Part 2 (`../x-article-2026-11-01-part-2/`, how strangers keep the map honest). This article tells the earner story: how a developer's node turns the browsing its agent already does into route listings, verifier checks, skills and bounty claims, with $0 up front and 0 gas to list.

- **`article.md`**: the article, in X-safe markdown.
- **`diagrams/`**: the cover and 4 diagrams (browsing-to-earning loop, four ways a node earns, gas and bond costs, honest bugs vs provable fraud and wash bounds).
- **`images/`**: rendered PNGs.
- **`paste-kit.html`**: the paste kit (`open notes/x-article-2026-11-03-earn/paste-kit.html`).

Rebuild and check:

```
node ~/.claude/skills/x-article/scripts/build.mjs notes/x-article-2026-11-03-earn
node ~/.claude/skills/x-article/scripts/check-kit.mjs notes/x-article-2026-11-03-earn
```

## Spec rules reflected

- **Node joins on its own 12-word Arc wallet, no sign-in needed:** spec §86, R1.35.
- **Bond is stake only, starting at 0 UNB with no floor or opening price; 50% of every USDC payout is staked on the routes it came from:** spec §85, R6.8, R6.9, R6.24.
- **0 gas to list (`showAndClaim`, hourly reserve root poster) and payer backstop claim for gasless earners:** spec §76, §76.2 item 9, R2.20, R3.22.
- **No relayer and no pay on fetch:** spec §79.
- **Route split (55 / 30 / 5 / 5 / 5, with 70 / 30 entry-to-pool) and skill split (90 / 5 / 5):** R4.1, R4.9, R6.25.
- **Bounties as UNB stakes (40% to builder's bond on the route, 5% burned, 5% platform, 50% kept staked on the route in the poster's name; released by the poster's own named paid call):** spec §80, §84, R8.1–R8.31.
- **Provable fraud (equivocation, ZK credential leak, mislabelled website skill) and wash-trading bounds (`Unb.wash_never_free`):** spec §73.7, §76.2 item 7, R6.15, `formal/UnbEconomy.lean`.

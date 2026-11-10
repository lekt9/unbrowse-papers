# X article, 1 November 2026, part 2: How strangers keep a shared map of the web honest

*Records the design as of 1 November 2026, before route coins (10 November 2026). The current design is `protocol/spec/`. A draft; this repo records no posting.*

Part 2 of two. Part 1 (`../x-article-2026-11-01/`) tells the developer story and never names the token. This part explains UNB through one job: it is the stake behind route verification. The owner, 1 Nov 2026: "focus on token has a verifiability mechanism NOT investment".

- **`article.md`**: the article, in X-safe markdown.
- **`diagrams/`**: the cover and 4 diagrams (how a route earns trust, what each failure costs, why the stake is UNB, the split).
- **`images/`**: rendered PNGs. **`paste-kit.html`**: the paste kit (`open notes/x-article-2026-11-01-part-2/paste-kit.html`).

Rebuild:

```
node ~/.claude/skills/x-article/scripts/build.mjs notes/x-article-2026-11-01-part-2
node ~/.claude/skills/x-article/scripts/check-kit.mjs notes/x-article-2026-11-01-part-2
```

## Rules applied

- **Verification, not investment.** UNB appears only as the bond and the stake on routes: what it lets the network check, what a liar loses, and why it can't be a dollar deposit. There is no early-mover pitch, no supply-versus-demand argument and nothing about price. The burn is disclosed as a fee-funded buyback that plays no part in checking (spec §41.1). The wording follows spec §74.3: "verify routes, earn their fees", never "stake to earn".
- **Sources in the spec:**
  - checks and no ratings: §78, R3.17;
  - ranking margin and ties: §47.1 item 7, `ranking.switch_margin` and `ranking.switch_confidence`;
  - verifier pool, 4-day check window and "Earn from routes I use": §73.1, §74.1, `route_pool.check_every`;
  - fraud proofs: R6.15, including the zero-knowledge proof for a leaked credential;
  - the 25% reporter share, the 10× cap, the 90-day mark, self-reporting and backers only if they checked through the entry: §73.1 items 6 to 9, §73.5, R6.31, `fraud.*`;
  - retraction and the jury that can only lower a penalty: R6.31, R6.34;
  - why UNB and not USDC (freeze, no minting, builders earn a bond): §41, §67, §78;
  - bounties: §42 and §80 (bounty stakes any holder posts; released by the poster's own paid call at the route's fee whose signed line names the stake and the report, §84; no reserve pool).
- **Proposed values** are named in the footnote: 25% share, 4-day window, 90-day mark, 10× cap, 2-point margin.
- **Public copy:** Circle and the launch partner are never named. Nothing about strategy, a trade tax, a price, a floor or a return. No em dashes.

Before posting: add the paper's link, and link part 1 in the opening line once it is live.

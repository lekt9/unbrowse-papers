# Papers

Owner, 28 Oct 2026: keep the papers focused and concise, move unnecessary detail to appendices, and structure them the way Bitcoin, Bittensor, Morpheus, Sia and Filecoin structure theirs.

## The set

| Document | Job | Modelled on | Length |
|---|---|---|---|
| `abstract.md`: *Unbrowse in one page* | What it is, who pays, what UNB is for, tokenomics simplified, risks. For investors first. | Celestia's TIA overview, The Graph's tokenomics page (`STRUCTURE.md`) | about 1 page; numbers filled like the papers |
| `whitepaper.md`: *On Indexing the Entire Internet's APIs for Agents* | The case and the mechanism, for crypto researchers and agent builders. Thesis: the map of the web's internal APIs is a commons that rots as sites change; giving each route body its own coin, bought and staked by every paid fetch, makes a route's users its checkers, and a fix overtakes a broken route by natural selection. | Bitcoin, Sia, Filecoin, Chainlink 2.0 (`STRUCTURE.md`) | body about 3.5k words; appendices for measurements, the Quint model, proofs, the design history |
| `economy.md` (companion): *Paying for the Map: The UNB Economy* | The money: USDC fees and their split, route coins and their curve, how a fetch pays stake then buys, staking and checks, bounties as limit orders, supply, allocation, value flow, risks. No bond. | Morpheus's compute paper (one subsystem) | body ≤ 3.5k words + appendices |
| `selection.md` (companion): *Keeping the Map True: Rank, Checks and Serving* | Keeping the map true: checks, counted stake, the rank `√(Q·M)` and the pick, breaks and fixes, serving, liveness, credentials, attacks and the costs the design accepts. | Same | body ≤ 3.5k words + appendices |
| `../protocol/` | Every rule and number, normative. The papers fill their numbers from it. | Morpheus's yellow paper, Ethereum's specs | – |
| `../arxiv/` | The academic paper (*Mining the Machine Web*), written for the route-coin design alongside the executable Quint model (`arxiv/SUBMISSION.md`). | – | 21 pages |

Retired and frozen in `archive/`:
- whitepaper Draft 63 (78,500 words, 136 pages);
- economy paper Draft 50 (34,500 words, 56 pages);
- the proposal paper of 28 October (8,900 words).

## Rules

- **Structure (29 Oct 2026, `STRUCTURE.md`).** Each long paper opens with a 5–8 sentence "UNB in brief" block, then its abstract, and ends its introduction with a one-sentence map of the sections. The whitepaper runs problem, model, mechanism, contract or client, threat model, evaluation, limits; the economy paper runs who pays, what UNB and route coins do, supply, value flow, risks.

- **One concern per paper, one mechanism per section.** If a section explains two mechanisms, split it.
- **Body for the argument, appendices for evidence.** Measurements, simulation tables, derivations, theorem lists, worked examples and the history of the design go in appendices. A line with only `---` separates body from appendices.
- **No protocol number is typed.** Write `{{key}}`, `{{key:n}}` or `{{key:pct}}` for a parameter in `protocol/params.toml`. Measured and modelled numbers are written inline, labelled, and sourced in an appendix.
- **Lead with intention and "why" (`unbrowse-writing`, `writing-shape`, `stop-slop`).** Ground every concept before leaning on it, open every mechanism with the problem it solves and why simpler alternatives fail, keep body prose free of raw chat quotes and inline graph-ID clutter (mapping sections to graph nodes in an appendix), and use active voice with zero em dashes.
- **Public by default.** Arc may be named; never name Argus or the launch partner, and never name Circle; no strategy. Explain UNB's value through its mechanism (stake, burn, fixed supply, use); no guaranteed returns or price targets.

## Build

```
~/.local/bin/uv run tools/paper.py papers/whitepaper.md      # papers/build/whitepaper.{md,html}; fails on an unknown placeholder
cd src && node render.mjs <abs papers/build/whitepaper.html> <abs papers/build/whitepaper.pdf> "On Indexing the Entire Internet's APIs for Agents"
```

## What the reference papers do (measured 28 Oct 2026)

| Paper | Pages | Words | Shape |
|---|---|---|---|
| Bitcoin (2008) | 9 | 3,539 | 12 sections, one mechanism each; the math in one "Calculations" section; no appendix |
| Sia (2014) | 8 | 3,931 | structure, contracts, proof of storage, attacks, ecosystem, token (Siafunds), economics |
| Bittensor (2020, v2) | 17 | 5,264 | 12 short sections; proofs and derivations in an appendix |
| Filecoin (2017) | 36 | 15,992 | formal definitions, then protocols, markets, consensus, open questions |
| Morpheus | about 12 | 5,693 | concept white paper; contracts and distribution tables in a separate yellow paper; compute model in its own paper |

Their abstracts run 5–8 sentences: problem, solution, mechanism, security assumption. The token gets one section near the end. Local copies are in `~/work/reference-papers/` and are not committed.

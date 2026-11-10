# Unbrowse papers

> **Unbrowse in one page: [`papers/abstract.md`](papers/abstract.md)** (PDF in `papers/build/abstract.pdf`). Agents pay per use in dollars (USDC), at prices each lister sets, and each passed fee splits 65% to the route, 30% to the website and 5% to buy UNB and burn it (`R4.1`). UNB, a fixed-supply token minted once and live on Arc mainnet in its public pool (address not in this repo), is what every route coin trades against. Each route body has its own coin: a paid fetch pays the coins already staked and checked, in USDC, and spends the rest of the route's share buying the coin for its payer and staking it (`coin.fetch-pays`). A route ranks by that counted stake and its coin's market cap (`rank.score`), and bounties for missing routes are limit orders in UNB (`coin.bounty-limit`). UNB is never used to pay for calls, carries no vote, earns nothing for being held, and can fall. Supply: 1,000,000,000 UNB. Allocation (`R9.3`): public pool 67% (proposed), rewards reserve 10% in the utility contract (it pays no bounty; its remaining role is open), treasury 5% locked 3 months and 10% locked 6 months, team 8% locked 3 months, no airdrop. The team intends to buy up to 7% of supply at launch from disclosed wallets; that is insider UNB, not outside demand. A 4% trade tax on UNB trades goes to Unbrowse; it is the pool's own fee, so a swap pays it once (`R9.28a`). The route-coin design is chosen and not yet deployed. The page gives the fee split, the allocation and unlock tables, one flow diagram and the top risks. Why the papers are laid out this way: [`papers/STRUCTURE.md`](papers/STRUCTURE.md).

Unbrowse turns websites into API calls for agents. Each route is learned once in a browser, shared, and paid for per use in dollars. This repo holds the design as papers: three short papers and the normative protocol spec, written from the design graph (`unbrowse-ai/unbrowse-graph`), plus the proofs, simulations and calculator of earlier designs.

## Start here

| If you want | Read | Length |
|---|---|---|
| What it is, who pays, what UNB is for, the tokenomics and the risks | `papers/abstract.md`, *Unbrowse in one page* | about 1 page |
| The case and the mechanism | `papers/whitepaper.md`, *On Indexing the Entire Internet's APIs for Agents* (PDF in `papers/build/`) | body about 3,500 words (problem, model, mechanism, contract or client, threat model, evaluation, limits), then appendices |
| The money: dollars for use, the fee split, route coins, bounties, allocation | `papers/economy.md`, *Paying for the Map: The UNB Economy* | body about 3,200 words, then appendices |
| Keeping the map true: checks, counted stake, rank, serving, attacks and accepted costs | `papers/selection.md`, *Keeping the Map True: Rank, Checks and Serving* | body about 2,700 words, then appendices |
| Every rule and number (normative; wins over the papers) | `protocol/` (`spec/*.md`, `params.toml`, built to `protocol/build/spec.md`) | reference |
| The academic version, still on the design before route coins | `arxiv/main.tex` (`arxiv/SUBMISSION.md`) | 26 pages |
| How to use and build on Unbrowse: install, first call, guides, the code's four parts | `docs/` (GitBook; `docs/SUMMARY.md`, start at `docs/README.md`). Product docs for builders and users, not normative | 27 short pages |

The papers explain the protocol and take their numbers from `protocol/params.toml`, so they can't drift from it. `papers/README.md` sets their rules: one concern per paper, a body of about 3.5k words, evidence in appendices.

## Why it works

Each mechanism answers a stated problem, and each claim is labelled measured, modelled or proved. [`docs/concepts/design-rationale.md`](docs/concepts/design-rationale.md) has the table, and each paper ends with its own. In short:
- it works locally with no account, and a node joins the network on its own wallet with a few cents of USDC on Arc and no sign-in, so people get value before they touch crypto;
- agents learn routes during their own tasks, so no crawler has to map the web first;
- routes are named by their hash and served by anyone who paid for them, so nobody hosts the map and no seeder can swap a recipe;
- every paid fetch buys the route's coin for its payer and stakes it, so a route's users are its checkers: their stake counts in rank only while their own latest paid call passed;
- clients pick in proportion to rank, `√(Q·M)`, the counted stake times the coin's market cap under a square root, so when a route breaks its users' stake leaves its rank and a fix, a new body with its own coin, overtakes it (modelled);
- failed calls are free within a cap, so trying a route costs nothing and false failures stay bounded (proved);
- fees are in dollars; a line you pay your own entry is never a check, and paying yourself loses the burn's share, and the website's unless you own the site;
- staked coins earn only once their wallet has checked the route with a paid call, so nobody earns from a route it never used or served;
- recipes carry placeholders, never secrets: a node refuses to list a credential and a fetcher refuses a flagged recipe (`credential.never`);
- money rules sit in an immutable contract and picks stay in the client, so peers that don't update stay safe.

## Evidence

| What | Where |
|---|---|
| The route-coin model: the Quint spec, modelled with coarse sizes, simulated, not proved | unbrowse-core `unbrowse-settlement/spec/coins/` (core draft PR #540); results in the papers' appendices |
| Lean 4 proofs and Monte Carlo of the design before route coins (447 theorems; six still hold for the current rules, whitepaper Appendix C; the coin contracts are unproved) | `formal/` (README inside) |
| Simulations and measurements of earlier designs, one folder each, README inside | `sim/` |
| Economy calculator, pinned to the parameters before route coins | `calc/` (`MODULE.md`) |

## History and working notes

- **Design graph:** `unbrowse-ai/unbrowse-graph` is the source of truth for the design (`AGENTS.md`). `notes/unb-spec.md`, the numbered decision log up to 9 November 2026, is frozen.
- **X articles:** drafts in `notes/x-article-*`, each dated and written on the design of its date.
- **Archive:** `archive/` holds every superseded draft and is never updated. That includes the long whitepaper (Draft 63, 136 pages), the economy paper (Draft 50), the proposal paper, their change notes (`archive/changes/`), the 26 Oct consolidation record and older simulations.
- **Other papers:** `paper/` (Internal APIs Drift, a separate draft) and `arxiv/internal-apis-v2/` (arXiv:2604.00694 v2).
- **Brand:** `brand/`.

## Commands

- **Papers:** `uv run tools/paper.py papers/whitepaper.md` (fills the numbers; fails on an unknown one), then `cd src && npm ci && node render.mjs <abs papers/build/whitepaper.html> <abs papers/build/whitepaper.pdf> "<title>"`.
- **Protocol:** `uv run tools/protocol.py build`; `python3 -I tools/protocol.py check` must pass.
- **Proofs:** `sh formal/run_mc.sh` (Lean 4.35, core only, no `sorry`, 0 mismatches).
- **Calculator:** `python3 -I calc check`.
- **arXiv:** `sh arxiv/build.sh`, or `tectonic arxiv/main.tex` without TeX Live.

## How changes land

Every change is a branch from `staging` with one PR into `staging`. When the proofs pass on `staging`, it moves to `main` on its own; `main` refuses any commit without a passing `proofs` check. `AGENTS.md` says when an agent merges and when steefpls decides.

## Writing rules

- Plain words, short sentences, numbers with units, and built versus design labelled. No em dashes.
- Arc may be named on the public site; never name Circle or the launch partner.
- Explain UNB through its mechanism (route coins trade against it, fetches buy it, the burn, fixed supply); no guaranteed returns or price targets, and never a set price for a call.
- A decision is a node in `unbrowse-graph` first, then goes to `protocol/` and to any paper whose argument it changes, in the same pass.

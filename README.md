# Unbrowse papers

> **Unbrowse in one page: [`papers/abstract.md`](papers/abstract.md)** (PDF in `papers/build/abstract.pdf`). Agents pay per use in dollars (USDC). UNB, a fixed-supply token minted once and live on Arc mainnet in its public pool (address not in this repo), is the bond a route lister stakes on its routes (exactly its stake, from zero, with no price), the currency bounties are staked and paid in (a bounty is a dibs stake any holder posts, spec §80), and what a share of every fee buys and burns. It is never used to pay for calls and carries no vote. A wallet stakes its bond on routes it keeps checking and earns part of their fees (spec §71, §73); paid use burns it and locks it in bonds while supply only falls, so it can appreciate as use grows, and it can fall. Supply: 1,000,000,000 UNB. Allocation (spec §68): public pool 67% (proposed), rewards reserve 10% in the utility contract (it pays no bounty since spec §80; its remaining role is open), treasury 5% locked 3 months and 10% locked 6 months, team 8% locked 3 months, no airdrop. The team intends to buy up to 7% of supply at launch from disclosed wallets; that is insider UNB, not outside demand. A 4% trade tax to Unbrowse is proposed; whether it is the pool's 4% fee or on top of it is open. The page gives the fee split, the allocation and unlock tables, one flow diagram and the top risks. Why the papers are laid out this way: [`papers/STRUCTURE.md`](papers/STRUCTURE.md).

Unbrowse turns websites into API calls for agents. Each route is learned once in a browser, shared, and paid for per use in dollars. This repo holds the design: three short papers, the normative protocol spec, the proofs and simulations behind them, and the decision log.

## Start here

| If you want | Read | Length |
|---|---|---|
| What it is, who pays, what UNB is for, the tokenomics and the risks | `papers/abstract.md`, *Unbrowse in one page* | about 1 page |
| The case and the mechanism | `papers/whitepaper.md`, *On Indexing the Entire Internet's APIs for Agents* (PDF in `papers/build/`) | 17 pages, about 8 of them body (problem, model, mechanism, governance, threat model, evaluation, limits) |
| The money: dollars for use, UNB for the bond, bounties, allocation, launch | `papers/economy.md`, *Two Currencies for a Commons* | 19 pages, about 9 of them body |
| Keeping the map true: ranking, serving, checks, which hosts a route may call | `papers/selection.md`, *Keeping the Map True* | 16 pages, about 8 of them body |
| Every rule and number (normative; wins over the papers) | `protocol/` (`spec/*.md`, `params.toml`, built to `protocol/build/spec.md`) | reference |
| The academic version | `arxiv/main.tex` (`arxiv/SUBMISSION.md`) | 26 pages |
| How to use and build on Unbrowse: install, first call, guides, the code's four parts | `docs/` (GitBook; `docs/SUMMARY.md`, start at `docs/README.md`). Product docs for builders and users, not normative | 27 short pages |

The papers explain the protocol and take their numbers from `protocol/params.toml`, so they can't drift from it. `papers/README.md` sets their rules: one concern per paper, a body of about 3.5k words, evidence in appendices.

## Why it works

Each mechanism answers a stated problem, and each claim is labelled measured, modelled or proved. [`docs/concepts/design-rationale.md`](docs/concepts/design-rationale.md) has the table, and each paper ends with its own. In short:
- it works locally with no account, and signing in joins the network with USDC alone, so people get value before they touch crypto;
- agents learn routes during their own tasks, so no crawler has to map the web first;
- routes are named by their hash and served by anyone who paid for them, so nobody hosts the map and no seeder can swap a recipe;
- picks follow pass rates on paid use, never stake, so money can't buy traffic;
- failed calls are free within a cap, so trying a route costs nothing and false failures stay bounded (proved);
- fees are in dollars, and the 5% burn makes paying yourself lose money (proved);
- the bond is stake on routes, starting at zero with no price, so a fake identity has no stake: it earns nothing from route pools and backs nothing;
- stake earns only while its wallet keeps checking a route, so capital earns by doing work;
- recipes carry placeholders, never secrets, and a leaked credential is proven in zero knowledge, so the proof doesn't leak it again, then taken down at the cost of the leaker's bond alone;
- money rules sit in an immutable contract and picks stay in the client, so peers that don't update stay safe.

## Evidence

| What | Where |
|---|---|
| Lean 4 proofs and Monte Carlo (435 theorems; `UnbContest.lean` proposed and not counted) | `formal/` (README inside) |
| Simulations and measurements, one folder each, README inside | `sim/` |
| Economy calculator | `calc/` (`MODULE.md`) |

## History and working notes

- **Decision log:** `notes/unb-spec.md`, numbered sections; a later section wins over an earlier one. The X article draft is `notes/x-article-2026-10-27.md` (not posted).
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
- Explain UNB's value through its mechanism (stake, burn, fixed supply, use); no guaranteed returns or price targets.
- A decision lands in `notes/unb-spec.md`, then in `protocol/`, then in any paper whose argument it changes, all in the same PR.

# Unbrowse papers

> **Start on one page: [`papers/abstract.md`](papers/abstract.md)** (PDF in `papers/build/abstract.pdf`). Agents pay to fetch routes once per version in dollars (USDC) at prices set freely by each route's lister, and reuse cached routes locally for free. Every passed fetch fee splits **65%** to the route, **30%** to escrow for the website whose API it calls, and **5%** to buy and burn UNB. UNB has a fixed supply of 1,000,000,000 tokens minted once at genesis on Arc mainnet with zero post-launch issuance, serving as the base reserve asset for every route coin. Each distinct route body can launch its own fixed-supply coin on a bonding curve against UNB: when a fetch passes, verified prior stakers receive their share of the supply in USDC while the remaining share swaps into UNB to buy and stake that route's coin for the caller. Routes rank by `√(Q · M)`, pairing the verified collateral of callers whose latest paid call passed (`Q`) with time-weighted market cap (`M`), and bounties for unmapped sites work as price-capped limit orders in UNB. Allocation: 67% public pool (proposed), 10% rewards reserve (repays listing-root gas only), 15% treasury (5% locked 3 months, 10% locked 6 months), 8% team including investors (locked 3 months), 0% airdrop, plus up to 7% disclosed open-market team launch buy (counted as insider holdings, never outside demand) and a 4% public-pool swap fee funding Unbrowse. UNB carries no vote, pays nothing for passive holding, and can fall in value. The route-coin contracts are specified design awaiting review, audit and the closed pilot. How the papers are structured: [`papers/STRUCTURE.md`](papers/STRUCTURE.md).

Unbrowse lets software agents talk to websites directly over HTTP instead of driving a slow, expensive browser. An agent learns a site's underlying API request once while browsing, strips personal credentials into local vault placeholders, and shares the content-addressed recipe peer to peer so other agents skip the browser too. This repository holds the three core papers, the one-page summary, the normative protocol specification derived from `unbrowse-ai/unbrowse-graph`, the academic paper, product documentation, and formal verification artefacts.

## Where to start

| What you want to understand | Document | Length |
|---|---|---|
| What Unbrowse does, who pays, why UNB exists, tokenomics and risks | [`papers/abstract.md`](papers/abstract.md), *Unbrowse in one page* (`papers/build/abstract.pdf`) | 1 page |
| Why a shared API map is a commons and how route coins maintain it | [`papers/whitepaper.md`](papers/whitepaper.md), *On Indexing the Entire Internet's APIs for Agents* | ~3,800-word body + appendices |
| Two-currency design, pay-then-buy lifecycle, bounties, supply and value flows | [`papers/economy.md`](papers/economy.md), *Paying for the Map: The UNB Economy* | ~3,500-word body + appendices |
| How clients rank routes, verify responses, replace broken routes and seed bytes | [`papers/selection.md`](papers/selection.md), *Keeping the Map True: Rank, Checks and Serving* | ~3,000-word body + appendices |
| Every normative rule, enforcement boundary and parameter value | [`protocol/`](protocol/) (`spec/*.md`, `params.toml`, built to `protocol/build/spec.md`) | Reference |
| Academic treatment with formal propositions and full Quint model evaluation | [`arxiv/main.tex`](arxiv/main.tex) (`arxiv/main.pdf`, `arxiv/SUBMISSION.md`) | 21 pages |
| Installing, running and building with Unbrowse locally and on the network | [`docs/`](docs/) (`docs/README.md`, `docs/SUMMARY.md`) | 31 short guides |

Every paper pulls its protocol numbers automatically from `protocol/params.toml` so prose and specification cannot drift apart.

## Why the protocol is shaped this way

Every rule in Unbrowse solves a concrete failure mode of browser automation or decentralised marketplaces ([`docs/concepts/design-rationale.md`](docs/concepts/design-rationale.md) maps each one):

- **Value locally first, network second:** A node works on `127.0.0.1` with zero sign-up, and joins the peer network on its own locally generated Arc wallet with a few cents of USDC for gas, so developers get immediate utility before touching token mechanics.
- **Passive discovery instead of web crawlers:** Nodes capture routes as a side effect of pages their owners already visit, growing the map wherever real agent demand exists while keeping logins inside the owner's OS Keychain.
- **Content-addressed recipes seeded like torrents:** Naming each recipe by the cryptographic hash of its bytes lets any prior buyer re-serve it when the original author is offline, with zero risk of tampering and zero need for server bonds.
- **Callers become staked verifiers automatically:** Paying once in USDC to fetch a working route pays verified prior stakers in USDC and uses the remaining supply share to buy and stake that route's coin for the caller, turning ordinary buyers into owners with skin in the game.
- **Natural selection instead of repair committees:** Clients pick routes in proportion to `√(Q · M)`, combining checked stakers' last-out collateral (`Q`) with market cap (`M`). When a site changes, users' nodes unstake on their failed calls, which takes their stake out of `Q` at once, and zero yield pushes holders out of `M`, while an updated recipe launches a fresh coin that overtakes the broken one fetch by fetch.
- **Risk-free trials:** A failed fetch costs its caller nothing, however many fail (proved in Lean 4). The accepted cost: a payer that falsely marks fetches failed is not stopped on chain; each server may decline it.
- **Credential safety by construction:** Secrets become local vault placeholders, a pinned detector blocks unsourced credential-like strings before listing, and every fetcher scans incoming bytes before execution or payment.
- **Safe under voluntary client upgrades:** Immutable contracts on Arc enforce every rule that moves money or stake, while ranking and safety checks live in the client where following them directly benefits the node's own owner.

## Evidence and verification

| Artefact | Location |
|---|---|
| Executable Quint model of route coins, curves, bounties and ranking (bounded simulation, not formal proof) | [`experiments/quint-coins-rc-2026-11-10/`](experiments/quint-coins-rc-2026-11-10/) and [`arxiv/anc/coins.qnt`](arxiv/anc/coins.qnt); results summarised in paper appendices |
| Lean 4 machine-checked proofs and Monte Carlo checks (447 theorems on the pre-coin suite; six conserved theorems apply directly to current rules) | [`formal/`](formal/) (`formal/README.md`) |
| Standalone mechanism simulations and empirical website benchmarks | [`sim/`](sim/) |
| Parametric economy calculator (pinned to pre-route-coin baseline parameters) | [`calc/`](calc/) (`calc/MODULE.md`) |

## Repository history and notes

- **Source of truth:** `unbrowse-ai/unbrowse-graph` governs all active decisions, rules and parameters (`AGENTS.md`). `notes/unb-spec.md` preserves the chronological decision log through 9 November 2026 and is frozen.
- **Dated notes and X articles:** `notes/` holds point-in-time analyses and article drafts written against the design of their date.
- **Frozen archive:** `archive/` preserves retired whitepaper drafts (including Draft 63 and economy Draft 50) unmodified.
- **Related research:** `paper/` (*Internal APIs Drift*) and `arxiv/internal-apis-v2/` (arXiv:2604.00694 v2).
- **Brand assets and voice:** [`brand/`](brand/).

## Build and verification commands

- **Papers:** `uv run tools/paper.py papers/abstract.md papers/whitepaper.md papers/economy.md papers/selection.md`, then render PDFs via `src/render.mjs`.
- **Protocol spec:** `python3 -I tools/protocol.py check` and `uv run tools/protocol.py build`.
- **Lean proofs:** `sh formal/run_mc.sh` (Lean 4.35, zero `sorry`).
- **Calculator:** `python3 -I calc check`.
- **arXiv paper:** `sh arxiv/build.sh` (or `tectonic arxiv/main.tex` locally).

## Workflow and writing standards

Changes land via feature branches cut from `staging` into pull requests against `staging`, promoting automatically to `main` once CI's `proofs` suite passes (`AGENTS.md`). All prose follows `unbrowse-writing`, `writing-shape` and `stop-slop`: lead with causal "why", distinguish live software from protocol design, use zero em dashes, never name Circle or launch partners on public marketing surfaces, and explain UNB strictly through its mechanics with zero promised returns or fixed call prices.

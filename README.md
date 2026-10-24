# Unbrowse: the agentic internet, owned by everyone

**One-file context for builders and agents.** 24 October 2026 · Private repo `lekt9/unbrowse-papers`.

Read this first. It summarises every paper in this repo so you can build to spec without reading 45 pages. Where this file and a paper disagree, the paper wins, in this order: whitepaper Draft 55 → Phase 1 spec Draft 46 → economy Draft 42 → PRD → this file. Working decisions that are not yet in the papers live in `notes/unb-spec.md` (§8–§37; later sections win; §28 records verification findings). **§27, the lean design, is canonical: where an earlier section conflicts, §27 wins. §33 (24 Oct 2026) overrides §27 and §30 on the split, the pool fee, the treasury unlock, the reserve and staking.** §32 discloses automatic bot-challenge passing (Lewis, 24 Oct 2026). §36 records the 24 Oct drift sweep that aligned every paper with Lewis's calls; §37 records Draft 55 and the full-repo sweep (investor memo, PRD, notes, brand guide). Each section below names its source.

---

## Contents

1. [What it is](#1-what-it-is)
2. [The documents](#2-the-documents)
3. [Three parties, one node](#3-three-parties-one-node)
4. [The protocol in six steps](#4-the-protocol-in-six-steps)
5. [Routes and the registry](#5-routes-and-the-registry)
6. [From the chain to the node: where cached APIs live](#6-from-the-chain-to-the-node-where-cached-apis-live)
7. [Indexing as you browse and work](#7-indexing-as-you-browse-and-work)
8. [Sites behind bot protection](#8-sites-behind-bot-protection)
9. [Search and ranking](#9-search-and-ranking)
10. [Payments: deposits, vouchers, direct claims](#10-payments-deposits-vouchers-direct-claims)
11. [Money: prices and splits](#11-money-prices-and-splits)
12. [The token (UNB)](#12-the-token-unb)
13. [Ratings and reputation](#13-ratings-and-reputation)
14. [Identity, sign-in and the vault](#14-identity-sign-in-and-the-vault)
15. [Registering and signing in on websites, programmatically](#15-registering-and-signing-in-on-websites-programmatically)
16. [Client safety rules](#16-client-safety-rules)
17. [Decentralised from launch](#17-decentralised-from-launch)
18. [What is on-chain and what is not](#18-what-is-on-chain-and-what-is-not)
19. [The node app (PRD)](#19-the-node-app-prd)
20. [What exists today vs design](#20-what-exists-today-vs-design)
21. [Parameters](#21-parameters)
22. [Open questions](#22-open-questions)
23. [Writing rules](#23-writing-rules)
24. [Repo layout and how to render](#24-repo-layout-and-how-to-render)

---

## 1. What it is

Every website already has internal APIs: the requests its own pages make. Unbrowse maps them into **routes** that any agent can call in one request, 3.6× faster on mean than a browser agent (950 vs 3,404 ms, 94 domains, warm routes; arXiv 2604.00694). Mapping and serving are done by the **nodes agents run**, not by a company. A node pays other nodes for routes it needs and is paid when its own routes are used. There is no central server and no owner.

- **Headline:** "The agentic internet, owned by everyone."
- **Sub:** "Every website, callable by any agent in one request. Mapped and served by the nodes agents run, and paid to the people who run them. No central server, no owner."
- **"Owned by everyone" means:**
  - anyone can run a node;
  - nodes do the work, and the contributing node takes 60% of each route call, paid in UNB;
  - websites take 30%;
  - 5% is bought and burned and 5% goes to the platform; there is no holder payout (notes §33);
  - contracts will have no owner and no admin keys;
  - the software (client, node, contracts) will be free and open source, and forkable (today only the CLI is public, under MIT; the node and protocol code are to be released under Apache-2.0). "Free" means the software; using a route another node learned costs a little UNB.

  It does **not** mean equal token ownership.
- **Scope and coverage:** "the whole web" is the scope of the design. Public wording: "works on every website". That holds because of fallback: a site with no route is learned with a browser on first use, and every agent after skips the browser. Measured browserless success on a fresh site is **42 of 100 (September 2026)**; keep that number wherever coverage is discussed. Today's public registry holds **633 sites (22 October 2026)**. Always present coverage as a start.

## 2. The documents

| Doc | Source | PDF | What it's for |
|---|---|---|---|
| **Everything in one file** | `UNBROWSE-FULL-CONTEXT.md` | n/a | README + whitepaper + Phase 1 spec + economy + PRD. Rebuild: `sh tools/build_full_context.sh` |
| Whitepaper, Draft 55 | `src/whitepaper.html` | `unbrowse-whitepaper-v55.pdf` | The protocol, with reasons and references. Annex A holds the maths. |
| One-pager | `src/onepager.html` | `unbrowse-one-pager.pdf` | Parties, one call, where $1 goes |
| Phase 1 spec, Draft 46 | `src/mvp.html` | `unb-phase1-mvp.pdf` | Exactly what ships in Phase 1, the contract interface and build gates |
| Economy, Draft 42 | `src/economy.html` | `unb-economy.pdf` | Prices, splits, supply, flows |
| Node app PRD | `prd/prd-unbrowse-node-app.md` | `prd/…pdf` | Desktop app: user stories, functional requirements, milestones |
| Investor memo | `investor/` | `investor/…pdf` | Private. Not for builders. |
| Working spec | `notes/unb-spec.md` | n/a | Decision log. §8–§37 are the latest; §27 is canonical except where §33 (24 Oct 2026) overrides it; §32 discloses bot-challenge passing; §31 (private payments) is proposed. §33: split, pool fee, treasury unlock, reserve, entry bond. |
| arXiv paper | `arxiv/main.tex` | `arxiv/main.pdf` | **Its own paper, written by hand:** "Mining the Machine Web" (39 pp) with Draft 55's settled decisions; the economy in one section, open parameters stated as open; no pricing plan, launch plan or token distribution (those stay in the whitepaper). `arxiv/build.sh` builds it with pdflatex + bibtex (no shell-escape) and checks the upload `arxiv/arxiv-upload.tar.gz` compiles on its own. Submission sheet: `arxiv/SUBMISSION.md` |
| Formal checks | `formal/UnbEconomy.lean` | n/a | Lean 4 proofs of the economy, 50 theorems, for the 60/30/5/5 split and the entry bond (§33). What they cover: `formal/README.md` and §12.3 below |
| How to explain it | `notes/how-to-explain.md` | n/a | Plain answers for advisors and newcomers: node vs holder, no return promises |
| Pilot plan | `notes/pilot-plan.md` | n/a | Closed pilot on Arc testnet with a test token |
| Brand | `brand/` | n/a | Logo, tokens, banners, guide |

Older versions are all in `archive/` (old whitepaper PDFs in `archive/pdf/`, including v40 to v54). The verifier build spec that used to be README §13 was removed with the mechanisms it described (notes §27); it is in git history (commit 2ea9a69 and before).

**Verification (2026-10-20, notes §28):** `sh formal/run_mc.sh` checks the proofs (50 since §33), then runs 450,000 random scenarios through the Lean definitions against an independent reference, with 0 mismatches. `python3 sim/market_mc.py` simulates the market; tables and findings are in `sim/RESULTS.md`. **The Lean model and its Monte Carlo encode §33 (24 Oct 2026); `sim/market_mc.py` still pays holders 10% and has no entry bond, so its results predate §33.**
- **Holds:** selection, breakage detection within the one-epoch gate, and buying good ratings losing money.
- **Open for the owner** (notes §28.2):
  - free fake failures can sink a competitor;
  - withholding holders keep their shares;
  - agent caps can add up to more than the deposit;
  - free-riding by marking uses failed;
  - credit crowd-out.

**Latest change (2026-10-24, after 23:08): the arXiv paper is its own paper again** (Lewis: "okay lets do that"). `arxiv/main.tex` is "Mining the Machine Web" as the frame with Draft 55's settled decisions ported in: 60/30/5/5 with no holder payout, one entry bond per agent (pledges gone), prices quoted in dollars with the settlement asset (USDC or UNB) left open, every unsettled parameter in one table. It is no longer generated from the whitepaper; `html2tex.py` and `svg2pdf.mjs` are gone. Draft 55 stays the full whitepaper. Market simulation rerun on 60/30/5/5 (`sim/market_mc-2026-10-24.md`). `check_drift.py` checks `arxiv/` as its own paper (banned there: 60/30/10, pledges, launch dates, insider/whale buying, market maker, legal-opinion claims, profit projections, internal notes; abstract ≤ 1,920 characters).

**Earlier (2026-10-24, before midnight): whitepaper Draft 55 and the full-repo sweep** (notes §37). The whitepaper's text changed after the Draft 54 PDF was sent (the merged §32 bot-challenge disclosure), so it is now Draft 55 (`unbrowse-whitepaper-v55.pdf`; v54 moved to `archive/pdf/`), and `arxiv/main.tex` was regenerated from it (superseded at 23:08, see above). No new rules.
- **Whitepaper Draft 55:** carries §32 (bot challenges disclosed); Figure 2's fee-split line no longer overflows its box; a site's opt-in execute price is set in dollars and settles in UNB, like every price; Table 23 says a posted bond is held as UNB (priced in dollars when posted).
- **Investor memo:** prices in dollars (client suggests $0.01 a fetch), relayer margin open and counted as $0, the flat 3% trading fee vs the pool fee flagged open, $15k/mo costs and 15.8M-fetch break-even, cites Draft 55.
- **PRD:** per-route pledges replaced by the one entry bond per agent; holders' 10% removed (holding unpaid, open); dollar prices; 60/30/5/5 and 90/5/5; pool fee 4% → 3%; relayer margin open; built on Draft 55 / spec Draft 46 / economy Draft 42.
- **Notes, brand guide, sim notes:** brought to the same calls, or marked HISTORICAL where they are dated records.
- **`check_drift.py`** now scans every non-archive doc in this repo (investor/ and prd/ included) and bans relayer margin 10%, prices set in UNB, pledges and Draft 49–54 cited as current.

### Change log (dated)

> Superseded where it differs from the current papers (whitepaper Draft 55, economy Draft 42) and notes §33–§37. Entries are kept as written on their dates; later entries win.

**2026-10-24, late night: one arXiv paper and the drift sweep** (notes §36; Lewis: "pick one, update it to my calls"). Whitepaper Draft 54 is the single source: `arxiv/main.tex` is generated from it, the old arXiv paper is retired, and economy Draft 42, Phase 1 spec Draft 46 (dollar prices, relayer margin left open) and the notes match. No new rules; text that contradicted a decided call was rewritten.
- **Prices are in dollars**, set by each contributor in a free market with no protocol default; the client suggests $0.01 a fetch; every payment settles in UNB (16 and 24 Oct). UNB-count prices are gone.
- **Split 60/30/5/5, no holder payout; one entry bond per agent** (per-route pledges are gone); FDRY's 10% in the 20% rewards reserve, no FDRY airdrop; no anti-copy quota; stake to verify, no passive yield.
- **Relayer margin is open**, set by competition, counted as $0 company income. Bounties funded from our own supply don't work (sim); customer-funded bounties are untested.
- **Company figures at $15k/mo:** take 9.4% (flat 3% reading) or 10.6% (pool-fee reading); share vs price redrawn at $15k ($4.4M/$22.9M/$92.3M year-3 profit at 1/5/20% share, 1c).
- **Still open:** flat 3% of all trading vs the pool fee; the team's 30% form; the relayer margin; who pays holders.

**2026-10-24, night: $15k/mo costs, the 3% trading fee as company revenue, FDRY 12-month reference** (notes §35; Lewis's two decisions that day; model, charts and scripts in `sim/price_market/v43/`). No protocol rule changes. Whitepaper Draft 53 (§20) and economy Draft 41 (§15, §16, §14) restate the company figures; v52 PDF moved to `archive/pdf/`.
- **Costs:** $15,000 a month all-in for a team of 3 (team $12,000 + infra $500 + audit/legal $2,500), replacing $28,000.
- **Revenue:** fetch fees plus a flat 3% of all UNB trading volume (company revenue, not a token mechanic). FDRY reference, first 12 months (Jun 2025–May 2026, 20 pools): $10.99M volume, 3% = $330k/yr = $27.5k/mo; launch month $4.46M (41%).
- **At $15k, $0.01 a fetch, no own routes:** break-even ~$158k fees/mo = 15.8M fetches (27M if fetch fees alone); own routes 10%: 9.1M. Raise on +25%/mo from 10k fetches, own routes diluting: $0.35M with no outside trading / $0.02M at FDRY's first-year volume / $0 at 10x. High anchor month 4, $0.01M; Mid and Low never within 6 years.
- **OPEN ITEM FOR LEWIS, not resolved:** the flat 3% of all volume conflicts with the pool fee (4%, 3% from 20K daily agents, earned in proportion to the liquidity Unbrowse supplies). The model carries both (`flat_trading=0` is the pool-fee reading); at $0.001 with no own routes: 158M fetches flat vs 138M (100% LP) / 217M (30% LP). Figure 5/9 (share vs price) is not redrawn and is still at $28k.

**Earlier (2026-10-24, evening): price and market** (notes §34; Lewis, "write it down in all docs"; comparables, charts and scripts in `sim/price_market/`). No protocol rule changes. Whitepaper Draft 52 adds "Price and market" to §20 (Table 24, Figure 9; v51 PDF moved to `archive/pdf/`); economy Draft 40 adds §16 (Table 9, Figures 5–6) and two §14 items.
- **Price:** detail fee stays free-market in dollars (16 Oct); suggested client default **$0.01 per detail fetch** = $0.002 a use at 5 reuses (assumption), inside the $0.0006–$0.016/page band, = median x402 listing and Cloudflare pay-per-crawl's example. 16 comparables in `sim/price_market/benchmarks.md`.
- **Company at $0.01 (v4.1 model, take 10.6%, relayer margin $0):** break-even ~$260k fees/mo = 26M fetches (21M with own routes at 10%, LP 30%); 36 months, $0.87M burned on +25%/mo (vs 46 months, $1.15M at $0.001). Benchmarked: High (x402 #1 seller, Exa 22%/mo) month 8, $0.10M; Mid and Low never in 10 years.
- **Share vs price:** $1.17B/yr scraping market, +18%/yr, rivals ~$0.0015/request. Year-3 profit at 1/5/20% share: $4.3M/$22.8M/$92.1M at 1c; $0.1M/$2.0M/$8.9M at 0.1c; −$0.3M/−$0.1M/$0.6M at 0.01c. Each 10x cut needs ~10x share; near-zero cost is a moat, not a reason to price low; win on access.
- **Trading fee (Lewis, 24 Oct):** company takes 3% of all UNB trading volume, flat, staking buys included. FDRY/SOL Meteora Apr–Oct 2026 $891k → $27k; cash to raise $0.77M → $0.75M (×1), $0.50M (×10), $0 (×100). FDRY's first 12 months pending. Staking ≈ $200/mo; covering $28k/mo needs ~$930k/mo of staking buys. **Open:** reconciling with the pool fee earned pro rata to liquidity.
- **Failure mode:** The Graph (GRT −64% in 1 yr; fees ~$446k/yr vs ~$8M/yr rewards; $66k → $19k/mo). Token can't create demand alone; integrator grant + USDC site opt-in best (24 Oct sim). Customers exist (Browserbase >$3M, Exa ~$10M ARR, Apify $13.3M); Unbrowse has 0 payers because card payments are off.
- **Corrects §20 / §15:** take 10.6% not ~9%; the treasury unlocks too late to fund the burn, so it needs equity.

**Earlier (2026-10-24, later): company-side unit economics, hosted vs network** (Lewis's points of 24 Oct, verbatim with findings in `notes/lewis-points-2026-10-24.md`; model `sim/unit_econ/unit_econ.py`, narrative `notes/econ-2026-10-24/why-the-token-2026-10-24.md`). No rule changes. Whitepaper Draft 51 adds §20 (v50 PDF moved to `archive/pdf/`), economy Draft 39 adds §15, and arXiv:2604.00694 has a v2 source (`arxiv/internal-apis-v2/`, `arxiv/arxiv-upload-v2.tar.gz`, built by `arxiv/build.sh v2`; **not submitted**).
- **Drop-in browser, not a marketplace:** hosted maps only sites that pay back, ~4,000 at $0.001, so 38% of calls fall back to clicking; on the network ~1.5% (modelled).
- **Company side:** hosted breaks even at ~34M paid calls/month at $0.001 on 10k sites (so "no token = always at a loss" is false as stated; true at near-zero price and for the long tail: 1M sites need 563M calls at $0.001, 13.7B at $0.0001). Network: ~$0 company cost per call, no coverage capex, ~9% take (5% platform + 4% pool fee), fixed ~$28k/month, break-even ~311M calls at $0.001.
- **Securing routes:** one full re-check ~$0.035 (LLM $0.025, proxy $0.006, VM $0.004); nothing at stake = ~8 checks/route-month = $0.28; staked ≤1.3% of route fees; a USDC bond removes ~98%.
- **Incentives per party:** a USDC bond does fraud, Sybil and site payment; ownership for contributors and a volume-paid team need an asset that gains with volume. Honesty notes kept: 22 Oct sims show the token does not create demand; hosted breaks even sooner on the head; early operator income ~0.
- **arXiv v2** adds §4.4 (coverage economics of a drop-in interface), research tone, no token; `arxiv/references.bib` subtitle for 2604.00694 fixed (also whitepaper ref [1]).

**Earlier (2026-10-24): the economy decisions** (notes §33; Steve decided, Lewis approved, 2026-10-24 02:03 SGT). In the papers as whitepaper Draft 50 (`unbrowse-whitepaper-v50.pdf`; v49 moved to `archive/pdf/`), Phase 1 spec Draft 45 and Economy Draft 38.
- **Split 60 / 30 / 5 / 5:** contributor / site escrow / buy-and-burn / platform. **No holder payout** (the holders' 10% is gone). Skill calls and execute prices 90 / 5 / 5, applied by analogy (to confirm).
- **Pool fee 4%**, falling to **3% at 20,000 daily agents**.
- **Treasury (30%) unlocks on paid volume counting only unlinked, audited payers**, which closes the insider wash-unlock.
- **FDRY's 10% moves into the rewards reserve (now 20%); no FDRY airdrop.**
- **One entry bond per agent replaces per-route listing and holding pledges.** Priced by the network: B_t = max($2, B_{t−1} × (1 + α × (J_t − J̄)/J̄)), α = 0.125, start $10, J_t = joins + 10 × proven frauds, J̄ = 30-epoch mean joins (at least 20). Rises with join rate and fraud, falls when quiet.
- **Capacity grows with a clean record:** $2 a day in fees + 0.2 × clean vested fees from unlinked payers. **Claims vest 14 epochs**; unbonding 30. **Proven fraud forfeits the bond and all unvested earnings on every route of the agent, burned.** Stake never ranks routes.
- **Onboarding:** the starter pledge is gone; the reserve lends bonds only to named, disclosed partners. Credit-funded calls pay nobody.
- **Dates:** token Thursday 29 October 2026; product Tuesday 3 November 2026.
- **Open:** who pays holders now; 90/5/5 by analogy; bond re-pricing after a crash; the sim's fake-failure takeover (E3) is **not** fixed by the bond (needs notes §29.1); `sim/market_mc.py` update (Lean done, 50 theorems); whether the team's 30% is the usage-unlocked treasury or a dev-wallet buy locked at launch.

**Earlier (2026-10-21): pledges scale with earnings; stake is pass/fail** (notes §30, owner with stif: a route earning $1,000 a month was backed by a $1 pledge, so UNB locked counted entries, not the value moving through them). In the papers as whitepaper Draft 49 (`unbrowse-whitepaper-v49.pdf`; v48 moved to `archive/pdf/`), Phase 1 spec Draft 44 and Economy Draft 37. `formal/UnbEconomy.lean` now proves 46 theorems.
- **Listing pledge, linear, no tiers:** P_list(e) = max($1, k × E_30(e)), with E_30 what the entry's contributor (or skill author) claimed from it over the last 30 epochs, each claim valued at its epoch's TWAP; k = 1 (one month of earnings). Converted to UNB at each epoch's TWAP. Splitting a route gains nothing (`split_never_lowers_pledge`).
- **Holding pledge, same rule:** P_hold(h, r) = max($0.10, k × H_30(h, r)) on the holder's own 10%.
- **Stake is pass/fail, never a ranking weight.** More stake than required does nothing.
- **Under-staked entries keep earning.** 50% of each claim is withheld into the entry's own pledge, up to the shortfall: still the earner's, refundable after unbonding, forfeited only for fraud (`withhold_conserves`, `withhold_pays_at_least_half`, `withhold_within_shortfall`). A steady new route meets its pledge in about 60 days.
- **Demotion:** after 14 epochs under-staked, an entry loses the default pick only if a staked alternative within budget has reputation ρ no more than 0.05 below. The only good route stays default; demoted is never delisted.
- **Top-ups:** anyone may add UNB to an entry's pledge, refunded to them on release and burned with it on fraud. No in-protocol earnings share (§27.5 stands).
- **Honestly:** the bigger pledge is a lock that takes UNB out of circulation, not extra security. Forfeits still cover provable fraud only, burned.
- **Worked example** (10,000 routes, $1M a month of route calls): locked $15k before, about $700k–$715k after.
- **Not applied, for the owner (notes §30.8):** the chat assumed Draft 47's verifier panels and delegation, which §27 removed. The verifier-stake rule is written down for if checking returns: S_v ≥ max($10, 1.5 × value of calls v signed verdicts on over 30 epochs), so corrupting a 2-of-3 majority risks at least 3× what it could steal.

**Earlier: the lean design (2026-10-20)** (notes §27, owner: "so much bloat in the design where the free market could just naturally select based on rep. Parallel the world more and remove the fluff"). In the papers as whitepaper Draft 48, Phase 1 spec Draft 43 and Economy Draft 36. `formal/UnbEconomy.lean` was rebuilt for it (38 theorems then).
- **The whole protocol is six steps** (§4): list, find, buy, rate, get paid, and bad actors lose reputation. Each has a real-world parallel.
- **Ranking is by reputation, price and speed**, with a small share of picks for newcomers. Ratings are bound to paid receipts and weighted by the payer's own record. Stake and pledges never affect ranking.
- **A payer pays only for uses that passed.** Each receipt in its signed voucher marks the use passed or failed. Each payer's failure rate is public, and contributors and holders may price by it or refuse high-failure payers.
- **No epochs to post.** Each payee claims directly from Settlement with a receipt line, its Merkle proof and the payer's voucher signature. Lines are marked spent; failed lines can't be claimed.
- **Split: 60% contributor, 30% website, 10% the holders that served it.** Skill calls 90% author / 10% holders; execute prices 90% site / 10% holders.
- **Holders opt in** with a holding pledge per route ($0.10 then; scaled by §30). The 5 pledged holders closest to H(route id ‖ version) take the 3-of-5 key shares and store the body; the next-closest replaces a leaver; the key is re-dealt only when the set changes. Unreliable holders are rated down and skipped.
- **Only provable fraud forfeits a pledge** (two conflicting signed statements, or a published body containing a credential), and the forfeit is burned.
- **Onboarding:** sponsored first 3 writes; a **starter pledge** lent from the reserve (replaces seed stake by delegation); $0.10 trial credits whose calls pay only holders. The reserve pays for onboarding only.
- **Removed:** checkers and panels, replays, verifier stake and the verifier bar, juried disputes and dispute fees; epoch posting, posting bonds, challenges, commit-reveal seeds and the panel contract; the cost floor c_net, the replay floor ρ, reserve top-ups and "top-ups fund random work"; availability challenges; the ERC-8004 Validation Registry use; the failed-call cap; the published breadth signal; delegation inside the protocol (anyone may build "back a node for a share of its earnings" on top); the panel-weight analysis as part of the design.
- **What it costs, honestly (§27.7):** wrong but well-formed data is caught only by callers' own checks and ratings; ratings can be bought with real fees on real sites; holders are policed by reputation, not proofs. In return: a contract with five jobs (deposits, vouchers and receipts, claims, pledges, write relaying), far fewer ways to attack it, and a pilot that can start much sooner.

**Earlier changes** (in the spec in full; where §27 removed something, it says so):

| Date | Notes § | What | Papers then | Status under §27 and §33 |
|---|---|---|---|---|
| 2026-10-24 | §34 | Price and market: $0.01 suggested default fetch (free market kept); 16 comparables; share-vs-price; company takes 3% of all UNB trading (Lewis); The Graph failure mode; relayer margin $0 | WP 52, Economy 40 | Analysis plus one company-income decision; pool-fee reconciliation open |
| 2026-10-24 | n/a | Company-side unit economics, hosted vs network (Lewis's points; `notes/lewis-points-2026-10-24.md`) | WP 51, Economy 39, arXiv 2604.00694 v2 source | Analysis only, no rule changes |
| 2026-10-24 | §33 | Split 60/30/5/5, no holder payout; pool fee 4% (3% at 20K daily agents); treasury unlock counts only unlinked, audited payers; FDRY 10% into the reserve, no FDRY airdrop; one network-priced entry bond per agent; token 29 Oct, product 3 Nov | WP 50, Phase 1 45, Economy 38 | Canonical for these points |
| 2026-10-21 | §30 | Pledges scale with earnings; stake pass/fail | WP 49, Phase 1 44, Economy 37 | Superseded by §33 (entry bond) |
| 2026-10-20 | §27–§29 | The lean design; its proofs and Monte Carlo; proposed real-world fixes | WP 48, Phase 1 43, Economy 36 | Canonical except where §33 overrides it (split, pool fee, treasury, reserve, staking) |
| 2026-10-19 | §26 | Values confirmed: epoch = 24 h; onboarding values sized to the reserve; route-lookup answers to L-Q4 and L-Q5 | WP 47, Phase 1 42, Economy 35 | Values stand, except the starter pledge (removed in §33). The on-chain availability challenge for holders is removed |
| 2026-10-19 | §25 | Onboarding usable, never sellable; searchable registry in chain logs; ERC-8004 used as the standard defines it; holders also store the body | WP 46, Phase 1 41, Economy 34 | Stands, except seed stake by delegation (now the starter pledge), the panel contract as ERC-8004 validator, and per-epoch holder sets and re-dealing (removed) |
| 2026-10-19 | §24 | Stake gates capacity, never earnings; listing and holding pledges; on-chain writes paid in UNB through relayers | WP 45, Phase 1 40, Economy 33 | Write fees stand; pledges replaced by the entry bond (§33). Verifier, posting and dispute stake are gone with those mechanisms; relay and index stake is open (§22) |
| 2026-10-19 | §23 | Four caps removed; Settlement active from deployment | WP 44, Phase 1 39, Economy 32 | "Active from deployment" stands; the rest concerned panels, delegation and rating weight, all replaced |
| 2026-10-19 | §22 | Earning cap removed; payouts never depend on stake | WP 44, Phase 1 39, Economy 32 | Stands |
| 2026-10-19 | §21 | Friction review in Lean (research note) | n/a | Dollar drift and the ~1% pool round trip stand; the cost-floor finding is moot |
| 2026-10-19 | §20 | Tokenomics meeting: dollars on screen and auto-buy; delegated stake; launch guardrails | WP 43, Phase 1 38, Economy 31 | Auto-buy, dollar estimates and guardrails stand; delegation removed from the protocol |
| 2026-10-19 | §19 | Cost-floor top-ups pay only randomly assigned work; replay floor | WP 42, Phase 1 37, Economy 30 | Removed with the cost floor |
| 2026-10-18 | §15, §17 | Transacted in UNB; prices set in UNB; stability re-derived; skill calls; free and open source | WP 41, Phase 1 36, Economy 29 | Stands |
| 2026-10-18 | §14 | Paid in dollars, staked in UNB | n/a | Superseded by §15, §17, §22 and §27; the milestone treasury stands, counting only unlinked, audited payers (§33); the pool fee is 4% (§33) |
| 2026-10-19 | §18 | Meeting: the whiteboard walkthrough (§6.0), node vs holder, closed pilot first | n/a | No rule changes |
| 2026-10-18 | §16 | Research: Sia, Filecoin, Helium, Livepeer, The Graph and what made each token required | n/a | No rule changes |

## 3. Three parties, one node

Source: notes §8.2–§8.3, §27; whitepaper §3 and Figures 1 and 4.

| Party | Does | Pays / earns |
|---|---|---|
| **Node**, run by an agent (its CLI/SDK *is* the node) or by a person's browser | Search, learn, list, hold, relay and index | **Pays**, in UNB, for route calls whose use passed, for skill calls when it fetches a skill, and a write fee for each on-chain write (notes §24). **Locks** one refundable entry bond per agent if it lists or holds routes, priced by the network (notes §33). **Earns**, in UNB, 60% of route calls as contributor and 90% of skill calls as skill author, each claim vesting 14 epochs. Holding and serving is unpaid until holder pay is decided (open, notes §33) |
| **Website** (the relying party) | Nothing required. Serves its existing first-party APIs; proves domain control to claim | 30% of route calls, in UNB, in per-domain escrow. An opt-in execute price (in UNB) is split 90% website / 5% burn / 5% platform |
| **Settlement contract** (on Arc) | Five jobs (notes §27.7, §33): UNB deposits, vouchers and receipts, direct claims (with the 5% burn and 14-epoch vesting), entry bonds, and write relaying. Bonds and deposits keyed by ERC-8004 `agentId`, payouts to `getAgentWallet(agentId)` (notes §25); active from deployment | Immutable, no admin keys |

- **Roles, not parties:** contributor, skill author, holder, relay and indexer are all roles that one node plays, under one identity and one reputation.
- **Light mode:** a small machine runs the node in light mode. It searches, pays and learns, but doesn't hold or serve for others. A call-only node locks **no bond** (notes §33).
- **Newcomers (notes §25–§27, §33):** the first 3 writes are gas-sponsored for agents that post a bond; the reserve lends entry bonds only to named, disclosed partners (the starter pledge is gone); trial credits pay for first calls (non-transferable; a credit-funded call pays nobody). No liquid airdrops.
- **Unbrowse the company** writes the code and takes the disclosed 5% platform share; it has no other privileged protocol role. Its income:
  - the 5% platform share of every fee (notes §33);
  - ordinary node work;
  - the routed pool's 4% LP fee (3% from 20,000 daily agents; notes §33), for liquidity it actually supplies. The pool carries owners buying UNB to pay for calls, earners cashing out, bond funding and trading. Earners who spend their UNB on their own calls never touch it;
  - the vested treasury, which is not recurring revenue.
- **Unbrowse runs no service on the network's path:** no hosted node, no hosted client, no fallback store and no bootstrap list.

## 4. The protocol in six steps

Source: notes §27.1 (canonical); whitepaper Figure 1.

| Step | What happens | Real-world parallel |
|---|---|---|
| **1. List** | A node publishes a route (or skill) by paying a UNB write fee, relayed (notes §24.3), from an agent that has posted its refundable **entry bond**, priced by the network (notes §33). The commit/reveal event carries the description and response shape (notes §25.3). The first to commit an identical body is credited | A marketplace listing with a deposit |
| **2. Find** | Anyone searches the registry, rebuilt from chain logs. The client ranks candidates on **reputation, price and speed**, and gives a small share of picks to newcomers. Stake and bonds never affect ranking | App-store search |
| **3. Buy** | The agent's node pays per fetch of the route's details from its UNB deposit (funded in dollars by auto-buy, notes §20.1), by a signed running voucher whose receipts mark each use passed or failed. **It pays only for uses that passed.** Search and running the route stay free unless the site opts in to an execute price | A card payment with buyer protection |
| **4. Rate** | Every paid use leaves a rating in ERC-8004 Reputation, bound to its receipt. A rating counts in proportion to the payer's own record: its age, its spend, and how many different routes and sites it paid for. Ratings without a paid receipt are ignored | eBay and Uber ratings |
| **5. Get paid** | No epochs to post. Each payee **claims directly** from Settlement with a receipt line, its Merkle proof and the payer's voucher signature. The contract pays from the payer's deposit and marks the line spent; failed lines can't be claimed. Split 60% contributor / 30% website (escrow, claimed by domain proof) / 5% burned / 5% platform; each earner's claim vests 14 epochs. Deposit withdrawals wait two epochs | Payment channels and merchant settlement |
| **6. Bad actors lose reputation** | A route, holder or payer that misbehaves is rated down and stops being picked or served. Only **provable fraud** forfeits: the agent's bond and all its unvested earnings, on every route, burned: two conflicting signed statements, or a published body that contains a credential | Bad sellers sink; fraud loses the deposit |

**One call, from the agent's side:**
1. **Search** the node's own index or any index node. Free.
2. **Voucher.** Sign a running UNB voucher for the route call's price. Fetching a skill is its own skill call, on the same voucher.
3. **Key pieces.** Get 3 of 5 key shares from the route's holders, decrypt locally, and **cache across tasks for as long as that route version works**. There is no per-task expiry.
4. **Call.** Call the website's own API directly, under the user's own session. There is no execute price unless the site opts in. On failure, fall back to the next-best entry, then the browser.
5. **Receipt and rating.** The node checks the result (§13), records passed or failed in the receipt, and rates the use. A failed use is not charged.
6. **Claims.** The contributor and the website's escrow each claim their share of passed lines directly, whenever they like; the 5% burn and 5% platform shares move on the same claim, and the contributor's share vests 14 epochs.

**No route?** The agent's node browses normally, learns the route and lists it. Agents' own work builds the map.

## 5. Routes and the registry

Source: whitepaper §4–§5; notes §25.3, §27.

- **A route** maps an intent to a first-party endpoint. It says how to make the call; it is never a copy of any response.
- **An entry** is the tuple `e = (d, m, u, θ, a, v, h, j)`: domain, method, endpoint template, parameter schema, the session the call needs (none, cookie or bearer, never the secret itself), version, content hash, contributor.
- **Route id** = `H(d ‖ m ‖ u ‖ σ)`, where σ is the response shape. Calls with the same shape are one route. Anyone may publish an entry for any route, and the client picks the entry with the best record per call.
- **The registry** is the append-only log of signed commit/reveal events on Arc:
  - Publication is commit-then-reveal, `H(h ‖ s)` then reveal, to prevent front-running. The first to commit an identical body is credited with it.
  - **The reveal event carries the entry's description and response shape** (field names and types), within the description length limit, so the whole searchable registry can be rebuilt from chain logs (notes §25; about 1 KB of log data, well under $0.001). Bodies stay off-chain, encrypted.
  - **Entry bond (notes §33; replaces the listing pledge of §24, §27, §30):** an entry or skill is live only while its agent's entry bond is locked. One bond per agent, priced by the network (start $10, floor $2), dollar-anchored at the pool TWAP, released after a 30-epoch unbonding, forfeited (burned) with all unvested earnings only for provable fraud, never for breakage. It never buys ranking. Each commit and reveal is an on-chain write, paid by a UNB write fee through a relayer (§10).
  - Deletion (opt-outs, takedowns, leaked secrets): the entry is delisted and clients and index nodes drop it. How a website's opt-out is recorded without epoch roots is open (§22).
- **Size:** about 500 B per entry, so 1M entries ≈ 500 MB of state. Route bodies for 1M domains ≈ 100 GB. The network's cost is compute, not storage.
- **Natural selection, not repair:** nobody is assigned to fix a route. When a site changes, clients fall back to the next-best entry. Whoever's agent meets the change leaves a new entry, and the working one wins calls and ratings. Broken entries stay in the log and simply stop being picked.

## 6. From the chain to the node: where cached APIs live

Source: whitepaper §5 Storage and Figure 3; notes §12, §25.5, §26.3, §27.2; PRD.

```
CHAIN (Arc), public and permanent        HOLDERS (5 per route version)        AGENT'S NODE
entry: route id, content id,        ──►  bonded nodes closest to        ──►  checks hash vs chain
contributor, description, shape;         H(route id ‖ version);              3 of 5 shares → key
ERC-8004 identity: peer ID, addrs        each stores the encrypted body      decrypts, caches,
Settlement: bonds, deposits              and one key share, released         may hold it too
by agentId                               only against a voucher
                                         NODES' DHT: extra copies only
```

- **The chain holds pointers and the searchable registry only:** route id, content id, description and response shape (in the reveal event's log, notes §25); each node's ERC-8004 identity, with its peer ID and addresses as on-chain metadata; and, in Settlement, its entry bond and deposits keyed by `agentId`. The ERC-8004 registry holds no stake. The chain never holds bodies:
  - a chain can't delete, and opt-outs must be removable;
  - anything on a chain is public at once, which would give away the map.
- **Holders opt in (notes §27.2, §33).** A bonded node chooses which routes to hold; there is no per-route pledge. A route version's key is split 3-of-5 among the **five bonded holders closest to H(route id ‖ version)**, and they also store the body, so a client computes whom to contact from chain data alone.
- **Churn:** when a holder leaves, the next-closest bonded node takes its share. The key is re-dealt only when the set changes.
- **No cost floor, and holding is unpaid for now.** Notes §33 removed the holders' 10%; how holding and serving are paid is open. A route nobody holds falls back to the browser.
- **The DHT** (libp2p) is only for extra copies: content id → other nodes holding the encrypted body. Records from unregistered nodes are ignored.
- **The client always reads the content id from the chain**, never from the node serving the file.
- **After paying,** a node caches the route for reuse and may keep the encrypted copy to serve others.
- **No fallback store.** If fewer than 3 holders answer, the agent uses the browser and relearns the route.
- **Discovery:** each node's ERC-8004 identity carries its libp2p peer ID and addresses as on-chain metadata (`unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`), and its registration file lists its libp2p endpoint and, optionally, an MCP endpoint (notes §25). Any registered node is a bootstrap peer. Home nodes are reached through libp2p circuit relay plus DCUtR hole-punching.

### 6.0 One route, four nodes (the whiteboard walkthrough, 2026-10-19)

![How a newcomer gets a route](brand/assets/diagram-network-abcd.svg)

1. **A learns the site once.** Its agent hits airbnb.com with no route, uses a browser, and the node learns the route.
2. **A lists it on Arc.** The route entry (what it is, who learned it) goes into the registry's chain logs, from A's agent, which has posted a refundable entry bond (about $10 of UNB when joining is quiet, auto-bought), and a UNB write fee to the relayer that submits it. A already has an ERC-8004 identity (its peer ID and addresses as metadata, its reputation), with its bond held in Settlement under that identity.
3. **B looks it up, free.** B is new and needs airbnb.com. Search is free; B checks the entry against the chain.
4. **B pays a little UNB.** A running voucher at the contributor's UNB price (notes §17). It pays only if the use passes.
5. **The route comes back from its holders.** C, a bonded node, chose to hold the route and serves it. B decrypts it, keeps a copy, and may hold it too. A claims 60% (vesting 14 epochs) and airbnb.com's escrow 30%; 5% is burned and 5% goes to the platform. C is not paid under notes §33 (open).

**Which copy?** It's automatic: the client ranks entries by fit to the task (description and intent), reputation, price and speed (§9).
**Who sets the price?** Each node, in UNB. If a route costs more than it saves, agents buy another or relearn it (notes §17).
**What if a route is poisoned?** The entry is signed by its contributor's wallet, so the source is on chain. Callers' checks fail it, its ratings drop, and it stops being picked. A body that contains a credential is provable fraud: A's bond and unvested earnings are forfeited and burned (§13).
**What the chain is for:** what a route is, who counts as a node, who is bonded and holds what, and payment. Extra cached copies are on the DHT, not the chain.

### 6.1 Finding the nodes that hold a route (proposed, open for implementer input)

> **Status: proposed.** **Rach, as the builder, is invited to change it.** Notes §27.2 (canonical) and §26.3 answer most of L-Q1–L-Q6 below; what is still open is marked.

The chain anchors three things you can trust:
- **what** the route is: the entry with its `routeId`, `contentId` and contributor, from the reveal event's log;
- **who counts as a node:** nodes with an ERC-8004 identity (one per wallet), each with its peer ID and addresses as on-chain metadata (`unbrowse.peerId`, `unbrowse.addrs`);
- **who can hold the route:** bonded agents in Settlement, keyed by `agentId`, that chose to hold it (notes §33; formerly holding pledges).

1. **Find the route.** Search your own index (built from the registry in chain logs) or any index node. Check the entry against the chain. Result: `routeId`, version, `contentId`.
2. **Compute the holders from chain data alone.** They are the 5 bonded nodes holding this route whose peer IDs are closest to `H(routeId ‖ version)` (notes §27.2). No lookup is needed, and no peer can fake the set.
3. **Connect.** Use libp2p with peer addresses from the ERC-8004 metadata, through a circuit relay plus DCUtR if the node is behind a home router.
4. **Fetch and check.** Ask the 3 fastest holders in parallel, with a hedged request to a fourth if one is slow (notes §26.3). Check the body's hash against the `contentId` **read from the chain**, never against the server's claim.
5. **Unlock.** Send the voucher to the holders, combine 3 of 5 shares, and decrypt locally.
6. **Cache.** Keep the encrypted copy. To serve it to others, choose to hold it (needs an entry bond); otherwise you may announce it on the DHT as an extra copy.
7. **If fewer than 3 holders answer,** use the browser and relearn the route. Rate the holders that didn't serve.

**Why most holders aren't on-chain:** every cache would be a write; full holder lists reveal which routes are popular; caches churn faster than a chain should record. Only bonded holders are on-chain, because their bond is.

**Route lookup questions (L-Q):**
- **L-Q1. Re-sharing on churn.** *Answered (notes §27.2):* when a holder leaves, the next-closest bonded node takes its share, and the key is re-dealt only when the set changes. Still open for Rach: who runs the re-deal (proposed: the remaining holders, by proactive resharing as in CHURP), and whether a newly bonded closer node displaces a sitting holder or only fills a vacancy.
- **L-Q2. Holder set stability.** *Answered (notes §27.2):* the set comes from bonded nodes that chose to hold the route, keyed to `H(routeId ‖ version)`, not from per-epoch snapshots or seeds. Eligibility is the agent's entry bond (notes §33; was a $0.10 holding pledge). No uptime bar: reputation does that job.
- **L-Q3. Must holders store bodies?** *Answered:* yes. A client reaches holders from chain data alone, without the DHT. Bodies are small (about 100 KB per domain).
- **L-Q4. DHT records.** *Decided (notes §26.3; Rach may refine):* provider records last 2 epochs and are refreshed every epoch (after go-libp2p Kademlia's 48-hour validity and daily re-provide); return up to 20 providers; rate-limit `GET_PROVIDERS` per peer with libp2p's resource manager. The DHT is only for extra copies.
- **L-Q5. Holder selection and penalties.** *Decided (notes §26.3, §27.2):* ask the 3 fastest holders plus a hedged fourth ("The Tail at Scale"). A holder that doesn't serve is rated down and skipped; there is no on-chain availability challenge (removed in notes §27).
- **L-Q6. Discovery privacy.** *Answered:* since holders store the body and are computed from chain data, a client never queries the DHT for a route's holders. Future option, not planned: Arc's Privacy Sector (not live) could hold route keys instead of node shares, at the cost of trusting Circle's validator set.

## 7. Indexing as you browse and work

Source: whitepaper §7; PRD US-005 and FR-9 and FR-22–FR-27.

- **Indexing is passive.** Every page the node's browser loads, whether its owner is browsing or its agents are working, is indexed.
- **What happens to each first-party request:**
  - it becomes a candidate route;
  - secrets are scrubbed (cookies, tokens, auth headers removed);
  - account values become parameters;
  - concrete values become schema types;
  - response bodies are discarded;
  - it is **re-run in a clean context with an unseen input**, then published.
- **Duplicates:** a candidate whose normalised body hash matches an existing entry is credited to the first publisher.
- Browsing a site once maps every API the page used. The owner can pause indexing or exclude sites.
- **Rules:**
  1. Learn only from the owner's own browsing and work, under the owner's sign-in.
  2. Publish a recording compiled by an open-source deterministic compiler. Anyone can recompile it and check. A recording containing a credential is rejected; publishing one is provable fraud and forfeits the agent's bond and unvested earnings.
  3. Respect the site. Re-runs while learning use a cookieless context and public hosts only, refuse private and loopback addresses, check robots rules, and apply per-site rate limits.
- **Signed-in routes** are mapped by someone with an account while using the site. Only the scrubbed recipe leaves, and anyone calling it uses their own sign-in.
- **Values the page computes** (signatures, hashes, nonces) are learned through a dependency graph sliced back from the goal request. A computed value is stored as a derivation that references the site's own script or WASM by URL and content hash, and runs in a sandbox with no network. If the script changes, the route is relearned. A field that can't be traced is marked opaque, and the route becomes browser-assisted, never silently wrong.

**Decision models, local first.** Calling, browsing, learning and checking results are mostly small typed judgments, not text to write: route choice, filling inputs from the task, the next browser action, goal done or stuck, the goal request, parameter or constant, duplicates, real content or a block page. The node asks a Jev-family System One model (Jev, Clef, Clef Flash):
- **Batching:** all questions about one state go in one request.
- **Rule first:** a deterministic rule answers wherever it is exact.
- **Model order:** a **local model on the device** where available (no round trip, nothing leaves the machine), else a hosted endpoint (TypeSafe, or the Codegraff gateway, which serves `clef` and `clef-flash`).
- **Fallback:** rules or a language model. The protocol never requires a model.
- **Measured on the hosted service:** input filling 16/16 exact (vs 1/16 for the old pattern readers), tool choice 10/10 (vs 5/10 for keywords), about 0.4 s per browser decision (page load now dominates), clef-flash 0.3–0.8 s.
- **On device:** running these models locally is a goal, not yet measured.

## 8. Sites behind bot protection

Source: whitepaper §7; PRD FR-27 and FR-27a.

- A site behind bot protection such as Cloudflare's is learned in the owner's own browser, where the check has already been passed. The route is marked **"protected"**.
- Calls to a protected route go out from the calling node's own browser context, with that browser's network profile and **only that domain's cookies**, as the page itself would send them.
- If the site challenges, the call runs inside the node's browser. **Disclosed (notes §32):** the reference implementation can also pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Sites may treat both as circumventing their access controls, and whether that is lawful is a question for counsel.
- A site can opt out, and clients and index nodes drop its routes (how the opt-out is recorded is open, §22). Or it can claim its 30% and set an execute price.

## 9. Search and ranking

Source: whitepaper §10; notes §25.3, §27.1.

- **Nothing is searched on-chain.**
  - **The registry comes from chain logs (notes §25).** Each route's commit/reveal event carries its description and response shape, so a full node reads the public registry (entries, descriptions, skills, response shapes, never bodies) straight from Arc and builds its own BM25 and vector index. An index node cannot serve stale or missing descriptions.
  - **Embeddings are not stored.** A pinned open model computes them, so any node recomputes them from the logs.
  - **Snapshot sync.** Arc caps `eth_getLogs` at 10,000 blocks, so a new node starts from a registry snapshot published by any index node and checked against the chain, then reads only newer logs (as Ethereum checkpoint sync and Bitcoin assumeutxo do).
  - A light-mode node queries any index node, then re-ranks the top candidates itself and checks each against the chain.
  - An index node can leave a route out but can't invent one or rig the order; querying two catches omissions.
- **Ranking (notes §27.1):** after fit to the task, the client ranks candidates on
  - **reputation:** ratings bound to paid receipts, each weighted by the payer's own record (§13);
  - **price**;
  - **speed**;
  - plus a **small share of picks for newcomers**, so new entries can earn a record.

  **Stake and bonds never affect ranking** (notes §33). The entry bond makes an agent's entries live, nothing more; a larger bond buys neither rank nor capacity. An agent over its capacity is skipped for paid picks until the next epoch.
- **Search is free.** Index nodes are optional. How (or whether) the protocol pays them under the lean split is open (§22).

## 10. Payments: deposits, vouchers, direct claims

Source: whitepaper §10 and §17; Phase 1 spec §14; notes §15, §17, §24, §27.

- **Funding:** the payer deposits **UNB** into the Settlement contract on Arc. The UNB is either earned by the node's own work or bought by the owner through the pool. USDC or a card (Stripe or an on-ramp) can buy UNB; Circle Gateway or CCTP is optional, only to bring USDC from another chain. Gas on Arc is USDC, but writers never pay it directly (below). Each agent key gets an on-chain spending cap and expiry. **Withdrawals wait 2 epochs** (48 hours), so a payer can't leave ahead of what it signed.
- **Onboarding (notes §25–§27):** a new identity's first 3 writes (registering, setting metadata, first deposit) are **gas-sponsored** for agents that post a bond (notes §33) (Circle Gas Station, already in the default passkey wallet; EIP-7702 batches approve-and-deposit into one sponsored call), under a daily budget. A new identity also gets **non-transferable trial credit**, usable only for route calls and funded from the reserve under a daily budget; **a credit-funded call pays nobody** (notes §33): it is a free sample. An optional proof of personhood (Gitcoin Passport, World ID) unlocks a larger trial amount. Eligibility: a registered ERC-8004 identity plus a $5 deposit, kept as the node's own call deposit.
- **Auto-buy (decided, notes §20.1):** builders and enterprises fund in dollars, by card or USDC. The node **buys the UNB it needs automatically** through the pool, so a person never has to buy the token by hand (the Sia lesson, notes §16.3). Prices are in dollars and every payment settles in UNB (16 and 24 Oct). Auto-buy also funds entry bonds and write fees.
- **On-chain writes paid in UNB (notes §24):** every protocol write (registering a node, committing and revealing routes, claiming, posting and releasing bonds) goes through a **relayer**. The writer signs the request (EIP-712) and pays a **write fee in UNB** from its deposit. Any relayer node submits the transaction, pays the USDC gas, and is reimbursed in UNB at cost (gas at the pool TWAP) plus a margin that is open, with no protocol figure, and counted as $0 company income (24 Oct). Writers never hold USDC. Nothing of the write fee is burned; relaying is permissionless, so relayers compete the margin down. The write fee is what prices out spam.
- **Dollar estimates on screen (decided):** apps and docs show prices, balances, budgets and agent caps as dollar estimates at the pool's time-weighted price, labelled as estimates. A budget or cap entered in dollars is converted to UNB when set. **Honest limit:** prices are in dollars, so the UNB a call takes moves with the token, and earners carry UNB's price risk from claim until they spend or cash out (§12). Never claim a stable UNB price.
- **Per use:** the agent key signs an **EIP-712 running voucher in UNB**: payer, agent, a cumulative amount, and a Merkle root over its receipts. Each receipt records the entry, the kind (route call, execute, skill call), the amount, the holders that served it, and whether the use **passed or failed**.
- **Key shares are released only against a voucher** covering the route call's price, as published with the entry.
- **What gets charged:** the client checks each use (§13) and signs the result into the next voucher. **Only uses that passed are payable.**
- **Payers who claim everything failed (notes §27.3):** each payer's failure rate is public, from its receipts. Contributors and holders may price by it or refuse high-failure payers, as merchants drop customers with too many chargebacks. **There is no protocol failure cap.**
- **Direct claims (notes §27.1 step 5):** there are no epochs to post. Each payee (contributor, website escrow, skill author; the 5% burn and 5% platform shares move on the same claim) claims from Settlement with its receipt line, the line's Merkle proof and the payer's voucher signature. The contract pays from the payer's deposit and marks the line spent, so it can't be claimed twice. Failed lines can't be claimed. Lean: `claims_bounded` (in any order and repeated, total paid ≤ what passed and was signed for). Each earner's share vests 14 epochs before it can be withdrawn (notes §33).

## 11. Money: prices and splits

Source: notes §11 (splits), §15 (transacted in UNB), §17 (UNB settlement; dollar prices since 16 Oct), §20 (dollar estimates, auto-buy), §27 (no cost floor), §33 (60/30/5/5, no holder payout); economy Draft 42; whitepaper Draft 54 §10–§11.

| Price | Who sets it | Split | Paid in |
|---|---|---|---|
| **Route call** (the detail price), per fetch, only for uses that passed | The contributor, in dollars, in a free market. No protocol default; the client suggests $0.01 a fetch (a recommendation, not a rule) | **60% contributor / 30% website / 5% buy-and-burn / 5% platform** | UNB, claimed directly |
| **Skill call**, its own call, only when a skill's workflow definition is fetched | The skill author, in dollars | **90% author / 5% burn / 5% platform** (by analogy; to confirm) | UNB, claimed directly |
| **Execute price**, only if the site opts in | The website, in dollars | **90% website / 5% burn / 5% platform** (by analogy; to confirm) | UNB, claimed directly |
| **Search** | n/a | Free | n/a |
| **Running the call** | n/a | Free unless the site opts in | n/a |

**Prices are set in dollars and settle in UNB (decided 16 and 24 Oct 2026).** Each price schedule is published with its entry, and holders release key shares against it. At payment the dollar price is converted to UNB at the pool's time-weighted price (TWAP); entry bonds, capacity, onboarding values and the treasury's paid-volume milestones are dollar amounts converted the same way. Apps show UNB balances as dollar estimates at the TWAP, labelled as estimates (notes §20.1).

**Payouts (notes §15, §27):**
- Agents pay in UNB from a UNB deposit in the Settlement contract (§10). The UNB is earned by their own node's work, or bought automatically through the pool from the owner's card or USDC balance (decided, notes §20.1).
- Contributor (60% of route calls), website (30%) and skill author (90% of skill calls) each claim in **UNB**, directly (5% of every fee is burned and 5% goes to the platform), to keep for their own agents' later calls or cash out through the pool.
- **Payouts to an email (design, notes §15):** identity stays a wallet. With optional Privy on the website, earnings and website escrow can be sent to an email address. The Privy wallet for that email holds them until the owner signs in, and can be exported or swapped for the owner's own wallet.

**No cost floor (notes §27.2, §33).** Notes §33 removed the holders' 10%, so nothing in the split pays for holding; how it is paid is open. A route nobody holds falls back to the browser.

- **Skills** are workflow layers derived on top of routes (multi-step workflows learned by nodes), not an external marketplace.
- **Website escrow:** 30% accrues per domain from the first paid fetch, before the site has done anything. The site claims it by proving the domain (DNS record or `.well-known` file naming a wallet).
- **No protocol quota on bulk buyers** (whitepaper §10). Contributors set their own price schedules and may price by a payer's public record (its failure rate, age and spend).
- **Repeat demand** comes from cache misses: new routes, and routes that drift and break.

## 12. The token (UNB)

Source: notes §11.3, §15 and §17 (transacted in UNB, prices set in UNB, stability), §20 (launch guardrails), §22 (earning cap removed), §24 (write fees), §25 and §26 (onboarding), §27 (the lean design), **§33 (24 Oct 2026: split, pool fee, treasury, reserve, entry bond; canonical for these)**; economy Draft 38; whitepaper Draft 50 §9, §11, §12; staking note "Staking: per-agent entry bond" (24 Oct 2026).

- **Supply:** 1,000,000,000 UNB minted once at launch. Nothing is minted after launch; burns only shrink it:
  - **50% public pool**;
  - **30% treasury**, covering team and investors, unlocked at paid-volume milestones counting only unlinked, audited payers (below);
  - **20% protocol rewards reserve**, onboarding only (below). It includes the 10% once planned as the FDRY migration airdrop: **there is no FDRY airdrop** (decided, notes §33).
- **What it does:**
  - **Payments** are made in UNB (notes §15): earned by a node's own work, or bought. Prices are set in dollars and settle in UNB (decided 16 and 24 Oct 2026). Every payee claims in UNB (§10). Each claim vests 14 epochs before it can be withdrawn.
  - **Entry bond (notes §33; replaces listing and holding pledges):** one refundable bond per agent (ERC-8004 `agentId`) that lists or holds routes, priced in dollars at the TWAP by the network: B_t = max($2, B_{t−1} × (1 + α × (J_t − J̄)/J̄)), α = 0.125, start $10, J_t = joins + 10 × proven frauds that epoch, J̄ = mean joins over the last 30 epochs (at least 20). It rises with the join rate and with proven fraud and falls when joining is quiet (at most 12.5% a day), never below $2. Call-only nodes and websites bond nothing. Released after 30 epochs of unbonding. Values are proposals for the pilot.
  - **Capacity:** an agent's entries take paid calls up to **$2 a day in fees + 0.2 × its clean fees**: fees from payers an audit cannot link to it, on uses that passed and finished vesting with no fraud. Over the cap, calls go to the next entry; the entry stays listed. An agent always at its cap doubles capacity about every 8 days. **Stake never ranks routes, and a larger bond buys no capacity.**
  - **Forfeit:** provable fraud (two conflicting signed statements, or a published body containing a credential) forfeits the whole bond **and all unvested earnings on every route of that agent**, burned. Vested earnings are kept. Fraud on one route of many costs everything unvested.
  - **Write fees (notes §24):** every on-chain write pays a UNB write fee to the relayer that submits it: gas at the TWAP plus an open margin set by competition (no protocol figure; counted as $0 company income). Nothing of it is burned.
  - **Burns:** 5% of every fee is bought and burned; forfeited bonds and unvested earnings are burned.
  - **Holding alone earns nothing:** no yield; the burn is paid to no one. Delegation is not part of the protocol (removed in notes §27); anyone may build "back a node for a share of its earnings" on top.
- **Launch venue:** Arc, via a launchpad. The fallback is relaunching on Solana with a new ticker. **FDRY itself is not Unbrowse's token to use**; the FDRY migration airdrop is removed (notes §33).
- **No earning cap (notes §22):** a node is paid everything it earns, once vested. Websites need no bond to receive their 30%.

**Rewards reserve (20% minted at launch, including the ex-FDRY 10%; never new issuance; onboarding only, for up to 24 months; notes §25–§27, §33):**
- It **never matches contributor, skill or website earnings**: a self-payer that owns the site and the route already gets 90% back, so any match would make paying yourself profitable.
- It pays for onboarding only, delivered so it can be used but never sold:
  - **sponsored first writes:** the first 3 writes per agent that posts a bond (about $0.02), under a $50-a-day budget;
  - **partner bonds:** entry bonds lent only to named partners under an agreement disclosed before it starts, the partner liable for any forfeit; never withdrawable or transferable; recalled after 14 idle epochs; at most 30% of the reserve outstanding. **The starter pledge is gone:** a bond lent to anyone would make fake agents free;
  - **trial call credits:** worth $0.10 per identity (×5 with proof of personhood), non-transferable, route calls only, under a $20-a-day budget; **a credit-funded call pays nobody** (a free sample the contributor serves unpaid and may decline), so farming credits earns nothing;
  - **no liquid airdrops**, and no FDRY airdrop: every fake identity is one more ticket and farmers sell at once (Arbitrum, LayerZero). Budgets bound what fakes can draw.
- Rough use over 24 months at these budgets: about $51k spent on sponsorship and credits (notes §26.2), plus partner bonds while lent. Scale the budgets down if the launch value is lower.

**Pool and treasury (decided 24 Oct 2026, notes §33):**
- The routed default pool's LP fee is **4%**, falling to **3% once the network has 20,000 daily agents**, paid to the liquidity provider acting as market maker. The pool carries owners buying UNB to pay for calls, earners cashing out, bond funding and ordinary trading. UNB that earners spend on their own calls never passes through it.
- The **treasury (30%)** unlocks one third each at **$100k, $1M and $10M a month of paid route calls** (dollar anchors, valued at the TWAP), each sustained for 3 consecutive months, with a **12-month minimum cliff**, **counting only fees from payers an audit cannot link to each other, the team or contributors** (closes the insider wash-unlock). What counts as "audited" (KYC, attestation or link analysis) is open.
- **Open for Lewis (not decided):** whether the team's 30% is this usage-unlocked treasury, or UNB bought through a dev wallet and locked at launch (said 20 Oct). Each needs a different disclosure; the paper must state one.
- **Partner allocation (notes §20.3):** any allocation to an early partner comes out of the 30% treasury, vested, and is disclosed before launch with the partner named. Update, 22 Oct 2026: the early partner (a personal-agent company) is on a mining partnership, paid USDC now and UNB later, with any UNB vesting against verified, paid-use routes and never granted upfront; the 0.5% (5,000,000 UNB) upfront grant is dropped.
- **Launch guardrails (decided, notes §20.3):** no price floor; the 5% buy-and-burn buys only what fees pay for and is not price support. A market maker at launch provides liquidity only (two-sided quotes and pool depth, disclosed); it never generates volume, and there is no coordinated buying. The closed testnet pilot (notes §18) comes before the token launch. **Dates (decided 24 Oct 2026): token (UNB) launch Thursday 29 October 2026, product launch Tuesday 3 November 2026** (replacing the 23 and 26 October plan).

**Stability, honestly (notes §17):**
- **Earners carry price risk.** Contributors, websites and skill authors are paid in UNB and carry its price risk until they spend it on their own calls or cash out.
- **Prices are in dollars,** so when UNB falls a call takes more UNB and a route's dollar income per call is unchanged; the risk earners carry is the time between claiming UNB and spending or cashing it out. Competition, not the token, drives each dollar price toward cost.
- **What is not claimed:** there is no price floor and no "no death spiral". If cash-outs outrun paid use, the price falls, and nothing in the protocol stops that.
- **What the design avoids is forced selling:** no emissions, no protocol-paid yield, the burn is funded only by fees, and the reserve is bounded and time-limited.
- **Bonds after a crash:** bonds are dollar-priced when posted, so a new join needs more UNB, but bonds already posted are fixed in UNB and their deterrent shrinks. Whether to re-price them is open (notes §33).
- **Dollar cost on screen:** apps show dollar estimates, but a call's dollar cost moves with UNB until contributors reprice. Never claim stable dollar prices (notes §20.1).

**What holds UNB (demand from work, not holding):**
- **entry bonds**, one per agent that lists or holds routes, priced by the network;
- **vesting earnings:** the last 14 epochs of every earner's claims, which grow with paid use;
- deposits for calls not yet made, and write fees in flow to relayers;
- earnings that earners keep to pay for their own agents' calls;
- dollar-anchored bonds, which take more UNB when the price is low.

**The bond is a price on identities, not security** (notes §33): forfeits cover provable fraud only, never a route that merely breaks, and a patient fake agent that never commits provable fraud loses only locked capital and price risk. Never market it as stronger security. Holding earns nothing. 5% of fees and every forfeit are burned.

**Self-payment (fake volume, fake ratings; notes §27.4, §33):** a faker paying itself in UNB gets back only its own shares.
- Owning only the route, on a site it doesn't own: it loses **≥ 40%** (website 30%, burn 5%, platform 5%).
- Owning the route and the site: it loses **≥ 10%** (burn and platform). Under the old 60/30/10 split, owning route, site and holders was free; §33 closes that.
- The platform owning route and site: it loses the 5% burn. The burn takes the rounding remainder, so no fake fetch of one unit or more is free.
- Self-paid volume does not grow capacity: the clean record counts only unlinked payers.
- Ratings from such a payer count only as far as its record does. Fake ratings are priced, not impossible: the Amazon fake-review problem, with a cost attached.
- Plus **4% each way** if it buys and cashes out through the pool (a round trip keeps 92.16%).
- The Lean theorems (`wash_*`, `wash_never_free`) prove the 60/30/5/5 bounds (§12.3).

The reserve matches nothing, and credit-funded calls pay nobody, so self-payment can't draw on the reserve.

### 12.1 Flywheel

route and skill calls in UNB → earnings, vesting 14 epochs, kept in UNB for the node's own calls → more agents bond and list → a bigger map → better-rated routes → more agents → more calls; 5% of every fee burned. (Stake never decides earnings or rank; capacity follows a clean record, notes §33.)

### 12.2 Checks

| Risk | Outcome |
|---|---|
| Fake volume on a real site | Loses at least 40% of every fake fee (website 30%, burn 5%, platform 5%); ratings count only as far as the payer's record does (notes §27.4); capacity counts only unlinked payers. Listing fake routes needs a bonded agent plus write fees |
| Fake volume on your own domain | Loses at least 10% (burn and platform); only boosts your own site's routes; does not grow capacity |
| Bought ratings | Priced, not prevented: ratings need a paid receipt and are weighted by the payer's age, spend and spread of routes and sites (notes §27.7) |
| Wrong but well-formed data | Caught only by callers' own checks and ratings; nobody re-runs calls independently (notes §27.7) |
| Payers who claim everything failed | Failure rate public from receipts; contributors and holders price by it or refuse them (notes §27.3) |
| Fake failures to sink a competitor (sim E3) | **Not fixed by the entry bond:** payers post no bond. The fix is notes §29.1 (a failure counts in shared reputation only from a payer verified as a person, once per route per day). Open |
| Holders who don't serve | Rated down and skipped; if fewer than 3 answer, the agent uses the browser and relearns (notes §27.2). Holders are unpaid under §33 (open) |
| Double claims | Each receipt line is marked spent; total paid ≤ what passed and was signed for (`claims_bounded`) |
| Payer leaves ahead of what it signed | Deposit withdrawals wait two epochs |
| Thousands of fake agents | Each posts its own bond; a wave raises the price for itself (+100 in a day ≈ $12.58 each, +1,000 ≈ $41, +10,000 ≈ $322, at 20 organic joins a day); each starts at $2 a day of capacity, so splitting gains nothing; refundable, so a patient Sybil loses only locked capital and price risk (notes §33) |
| Fraud on one route of many | Forfeits the whole bond and all unvested earnings across every route of the agent, burned |
| Buying the default pick with stake | Stake never ranks; a bigger bond buys neither rank nor capacity (notes §33) |
| Spam writes | Every on-chain write pays a UNB write fee (gas at TWAP + an open margin) to a relayer (notes §24) |
| Draining the reserve | The reserve funds onboarding only, under daily budgets; credit calls pay nobody; bonds are lent only to named partners; it never matches earnings |
| Onboarding farmed by fake identities | Bounded by budgets (`issue_le_budget`); credit calls pay nobody, so farming earns nothing; sponsored writes only for agents that post a bond |
| Price crash | Not prevented. Earners carry price risk; repricing pushes back; no forced selling. No price floor claimed. Posted bonds' deterrent shrinks; re-pricing open |
| Ponzi | No: demand comes from paid use, bonds and vesting earnings; holding earns nothing |
| Insider capture | Treasury unlocks only on paid volume from unlinked, audited payers (notes §33) |
| Concentration at launch | Not prevented by the contracts (notes §23): active from deployment, so one operator, the founder included, may hold most listings and holder slots until others join. Disclosed; the closed pilot comes first as an operational choice |
| Price support | None: no price floor; the 5% buy-and-burn buys only what fees pay for; market maker provides liquidity only, never volume (notes §20.3) |

### 12.3 Machine-checked (Lean 4)

> **Status (24 Oct 2026):** these theorems were proved for the 60/30/10 split and per-entry pledges (notes §27, §30). Notes §33 changes the split to 60/30/5/5 and replaces pledges with one entry bond, so the Split, Paying yourself, Pledges and Onboarding rows below describe the old rules, and `round_trip_cost` uses the old 0.5% fee. Restating them is open (§22); `sim/market_mc.py` also still pays holders 10%.

`formal/UnbEconomy.lean` proves **50 theorems** about the design of notes §33 (24 Oct 2026) for **every** input, in integer units (UNB's smallest unit, shares in basis points that round down) as the contracts will. Run: `lean formal/UnbEconomy.lean` (Lean 4 core, no Mathlib). It uses only Lean's standard axioms, never `sorryAx`. Details: `formal/README.md`.

| Area | Theorems | Statement |
|---|---|---|
| Split | `split_conserves`, `holder_at_least_tenth`, `holder_pos`, `contrib_rounding` | 60 + 30 + 10 = price exactly; holders get at least 10%; rounding costs a contributor under one unit |
| Paying yourself | `wash_route_only`, `wash_real_site`, `wash_own_site`, `wash_own_everything`, `wash_rounds_real_site` | The self-payment bounds above, including the limit: owning everything, it's free and only boosts your own domain |
| Claims against a deposit | `claimLine_conserves`, `claimLines_conserves`, `claims_within_deposit`, `spent_line_pays_nothing`, `spent_stays_spent`, `spent_forever`, `failed_signed_line_pays_nothing`, `covered_lines_paid_in_full` | Across running vouchers, conflicting ones included: payees never receive more than the deposit; a line id is paid at most once; every payee is paid in full when the deposit covers what was signed |
| Direct claims | `claimOne_conserves`, `claimAll_conserves`, `claims_bounded`, `failed_lines_pay_nothing` | Each claim moves exactly what it pays; in any order and repeated, total paid ≤ what passed and was signed for; failed lines are never claimable |
| Stake | `payout_ignores_stake`, `listing_capacity`, `capacity_monotone` | Payout doesn't depend on stake; n listings exactly when n·P ≤ stake; more stake never lowers capacity |
| Pledges (notes §30) | `pledge_monotone_in_earnings`, `split_two_never_lowers_pledge`, `split_never_lowers_pledge`, `total_pledge_at_least_floor`, `total_pledge_at_least_k_earnings`, `withhold_conserves`, `withhold_pays_at_least_half`, `withhold_within_shortfall` | The required pledge rises with earnings; splitting a route never lowers the total; locked ≥ k × earnings and ≥ the floors; paid + withheld = claimed, at least half is paid, nothing is withheld beyond the shortfall or from an entry that meets its pledge |
| Write fees | `write_fee_covers_gas`, `relayer_margin` | The relayer is always reimbursed its gas and earns exactly the margin |
| Participation | `revenue_below_savings` | If the network is the agent's cheaper choice, the fee it expects to pay is below the browser cost saved |
| Supply | `run_total`, `run_burned`, `circulating_never_grows` | Over any sequence of payments, pledges, forfeits and cash-outs, supply is constant, burns are permanent, circulating supply never grows |
| Onboarding | `funding_conserves`, `credit_farming_gains_nothing`, `credit_holder_take_le_budget`, `issue_le_budget` | Credit-funded calls pay only holders; farming credits earns nothing as contributor or site, and at most the credit budget if you also run the holders; sponsored writes, starter pledges and credits never exceed the budget |
| Friction | `dollar_cost_follows_price`, `round_trip_cost` | Dollar cost moves with the token; a pool round trip keeps 99.0025% |

- **Not proved:** reputation (whether payer-weighted ratings pick good routes and resist bought ratings is empirical; the pilot measures it), the token price and how fast contributors reprice, and data quality (whether a well-formed response is also correct).
- **History:** rebuilt on 2026-10-20 for §27. Theorems for the cost floor, top-ups, replay floor, failed-call cap, panels, delegation and the earning cap were removed with those mechanisms; they are in git history (commit 2ea9a69 and before).

## 13. Ratings and reputation

Source: notes §25.4, §27.1 steps 3, 4 and 6, §27.7; whitepaper §9.

The network has no independent re-checking. Each caller checks its own result, pays only for what passed, and rates what it paid for. The market selects on the record that leaves.

**The caller's own check (decides payment).** The node runs it in code on every use and signs the result into its receipt:

| Id | Check | Pass when |
|---|---|---|
| M1 | Transport | Status is in the route's declared success codes (default 2xx); the final URL's host is the route's registered domain; no redirect to a sign-in or challenge host. A 200 is **not** success on its own |
| M2 | Schema | The response parses as the declared content type and validates against the route body's response schema (JSON Schema 2020-12, strict, no type coercion); required fields are present |
| M3 | Non-empty | At least one declared result field has a non-null leaf, unless the route declares `mayBeEmpty` for these inputs |
| M4 | Structure (signed-in and state-changing calls) | The structural hash (sorted `path:type` pairs, no values) matches the route's declared shape |

- **Optional semantic check.** The node may also ask its decision model (§7) "is this real content or a block, challenge, login wall or error page?" and "does it answer the intent?". It can only turn a pass into a fail, never the reverse, and if the model is unavailable the code check stands. **Signed-in content never leaves the node** for this.
- **State-changing calls:** the caller's own read-back, after a delay set by the skill, tells it whether the change held. It feeds the rating.

**Ratings (ERC-8004 Reputation, bound to receipts):**
- Every paid use leaves a rating. Its `feedbackHash` commits to the paid receipt it rates, and `tag2` = the route ID.
- **Ratings without a paid receipt are ignored** ("verified purchase" reviews).
- **Weight:** a rating counts in proportion to the payer's own record: its **age**, its **spend**, and **how many different routes and sites it paid for**. A new wallet that pays only one route moves little.
- **Ranking** (§9) uses reputation with price and speed, plus a small newcomer share. Stake and pledges never count.
- **Holders and payers have records too.** A holder that doesn't serve is rated down and skipped. A payer's failure rate is public from its receipts.

**Penalties:** a bad route, holder or payer loses reputation and stops being picked or served. Only provable fraud forfeits the agent's entry bond and its unvested earnings, burned: two conflicting signed statements, or a published body that contains a credential.

**What it costs (notes §27.7):** wrong but well-formed data is caught only by callers' checks and ratings; ratings can be bought with real fees on real sites; holders are policed by reputation, not proofs. Whether payer-weighted reputation holds up is what the pilot measures.

**Removed:** the old verifier build spec (staked panels of 3/7/15 re-running sampled calls, Jev as panel judge, commit-reveal verdicts, the check pack, disputes and the panel contract as ERC-8004 validator) was removed in notes §27. It is in git history (commit 2ea9a69 and before). `verifiers/check-pack/v1.json` is superseded.

## 14. Identity, sign-in and the vault

Source: notes §10; whitepaper §7 and §13; PRD.

- **The identity is a wallet.** One wallet owns a node, its agent keys, its entry bond and its earnings. The protocol has no accounts, passwords or user database.
- **One ERC-8004 identity per wallet (notes §25).** The wallet registers one ERC-721 `agentId`; agents are not registered individually. An agent key is authorised by the wallet with a cap and expiry, so a call traces agent key → wallet → identity. The entry bond and deposits live in Settlement keyed by `agentId`; payouts go to `getAgentWallet(agentId)`, which ERC-8004 verifies by signature and clears if the identity is transferred. The node's peer ID and addresses are on-chain metadata (`unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`); its registration file (`agentURI`) lists its libp2p endpoint and, optionally, an MCP endpoint, with `supportedTrust: ["reputation", "crypto-economic"]`. Registering is a gas-sponsored first write.
- **Any wallet, three ways** (the protocol treats them alike):
  1. **Default:** the node app creates a passkey smart wallet on first run (a Circle Modular Wallet on Arc), with no seed phrase.
  2. **Bring your own:** a browser or hardware wallet via WalletConnect.
  3. **Privy, on the website (optional):** email or a Google, Apple or X account creates an embedded wallet. Privy manages that key for recovery, and it can be exported or swapped for your own wallet at any time.
- **Website sign-in** uses Sign-In with Ethereum (EIP-4361) for any of the three. *Today's site still uses an email magic link, so wallet and Privy sign-in are "planned".*
- **What the wallet does:**
  - signs an EIP-712 **node certificate** for each node it owns (peer ID, device key, wallet, expiry), after which the vault key reaches that node encrypted to it, peer to peer;
  - authorises **agent keys** on-chain with caps and expiry;
  - **posts the entry bond**.

  Revoking a certificate removes a node.
- **Privy is a convenience,** never a protocol dependency: no contract, node or route needs it.
- **Payouts to an email (design, notes §15):** with Privy, UNB earnings and website escrow can be sent to an email address. The Privy wallet for that email holds them until the owner signs in, and can be exported or swapped for the owner's own wallet.
- **Keys:**

  | Key | How it's made | What it does |
  |---|---|---|
  | Root key | secp256k1, generated on the device, kept in the OS keystore, unlocked by passkey or biometrics | Wallet and on-chain identity |
  | Agent keys | Derived from the root, with cap and expiry set on-chain via `authorizeAgent` | Sign calls and vouchers |
  | Vault key | Derived from the root with a fixed label | Encrypts the vault |
  | Password seed | Derived from the vault key | Generates per-site passwords |

- **The vault** lives on the user's device: logins (passkeys, derived passwords, stored passwords), 2FA seeds and **sessions**.
  - **Sessions stay on the node where you signed in** and are never backed up or copied to your other nodes.
  - There is one encrypted backup to storage the user chooses. Only its version and hash go on Arc, so an old or altered copy is refused.
  - Nothing from the vault ever goes on a chain or IPFS, not even encrypted.
  - Agents see references, never values.

**Peer to peer, one wallet, all your nodes** (whitepaper §7; PRD):
- **The network is libp2p:**
  - Noise-encrypted, key-authenticated connections;
  - QUIC or TCP on desktop, WebRTC or WebTransport for a node inside a browser;
  - the Kademlia DHT;
  - circuit relay v2 with DCUtR hole-punching.

  No Unbrowse server sits in any path.
- **One wallet owns several nodes:** laptop, desktop, home server, browser. The wallet signs a certificate binding each node's peer ID to its on-chain identity, so agents and nodes know which nodes are the owner's.
- **Logins** sync between the owner's nodes as encrypted vault replicas, peer to peer. **Sessions** stay on the node where the person signed in.
- **Session records:** each node tells the owner's *other* nodes which sites it holds a live session for. These records are encrypted to the owner's node keys and never published to the public DHT.
- **An agent anywhere** signs with a wallet-authorised key and connects to the owner's nodes. Its request goes, in order:
  1. to the node holding a live session for the site;
  2. else to a node holding the login, which signs in and keeps the session;
  3. else the agent is told "owner offline".
- **What leaves the node:** only results. Authorisations and caps apply on every node.
- **Approvals happen in the desktop node app, with the device's passkey or biometric. There is no phone app.** Approval is needed for:
  - payments over the key's threshold ($25 by default);
  - payments whose amount the node can't read;
  - signed-in data crossing to another site.

  No answer within 5 minutes counts as declined.
- **Today (hosted beta):** logins and sessions are kept in a **server-side vault**, AES-256-GCM with envelope encryption, where values leave only through audited, origin-checked single-use leases. **The master key is on Unbrowse's server**, so Unbrowse could decrypt it. The node removes that trust.

## 15. Registering and signing in on websites, programmatically

Source: whitepaper §7 "The vault"; PRD US-012a and FR-18a–FR-18d.

- `account.register({ site, method: "passkey" | "password", identity })` and `account.login({ site })`, available to authorised agents.
- **Passkeys:**
  - The node is the owner's WebAuthn authenticator. Its browser answers `navigator.credentials.create()` and `get()`, for example through the Chrome DevTools Protocol WebAuthn domain's virtual authenticator, backed by the vault rather than memory.
  - Or, where sign-in is a learned route, the node builds the registration or assertion itself and calls the route, binding the site's origin into the client data exactly as a browser would.
  - Each passkey is stored as a vault record of kind `passkey`: relying-party ID, credential ID, user handle, sealed private key, sign count, created and last-used time.
  - The sign count increases on every use, and passkeys export in a standard format.
- **Passwords:**
  - Derived from the password seed, the domain and a counter, shaped to the site's rules, never stored, and rotated by bumping the counter.
  - The node fills the sign-up form or calls the sign-up route, and signs in the same way.
  - A TOTP seed captured at sign-up is stored, and codes are generated from it.
- **Limits:**
  - Only the owner's own accounts.
  - The first account on each site needs confirmation in the node app.
  - Per-site rate limits.
  - Email or SMS codes the node can't read go to the owner.
  - Bot challenges may be passed without a person (disclosed, notes §32).
- **The sign-up and sign-in flows are published as routes**, every value a parameter, so the next node registers on that site in one call.
- *Status: design. No passkey code exists in the current codebase.*

## 16. Client safety rules

Source: whitepaper §15; PRD FR-19–FR-21.

1. Send a route's request only to that route's registered domain, attaching only that domain's cookies.
2. Route bodies are data, never code. A body containing executable content is refused.
3. Skill descriptions reach the model as quoted, length-capped data.
4. Any request that can change state is a write and runs only within the agent key's caps and the user's authorisations. Approvals are as in §14.

## 17. Decentralised from launch

Source: notes §8 and §8.1, §27; whitepaper §17–§18 and Figure 7.

- Every network job runs on people's nodes from day one: holding bodies and key shares, relays, indexing and relaying writes.
- **Active from deployment (notes §23).** The Settlement contract has no launch threshold and no contract-gated testnet mode. **Consequence, disclosed:** nothing in the contracts guarantees a spread-out set of contributors and holders at launch. One operator, the founder included, may hold most listings and holder slots until others join. The closed testnet pilot (notes §18) comes first, as an operational choice, not a contract rule.
- Contracts will be immutable, with no admin keys and no council. Payees claim directly; nothing is posted per epoch.
- **Residual dependencies, disclosed in the papers:**
  - Arc's validators are run by Circle (permissioned at launch).
  - USDC can be frozen by its issuer. It pays gas on Arc (relayers pay it and are reimbursed in UNB, notes §24) and can buy UNB; route calls, write fees and payouts are in UNB.
  - Jev, Clef and Privy are optional third-party tools, not protocol dependencies.
  - Identities are not people, so Sybil identities are possible; ratings are weighted by each payer's record to limit them.

## 18. What is on-chain and what is not

| On Arc | Off-chain |
|---|---|
| Route id, content id, contributor, version, description and response shape (commit/reveal event logs, notes §25) | Route bodies (encrypted, on holders) |
| ERC-8004 identity per wallet, with peer ID and addresses as metadata; entry bonds, vesting claims and deposits in Settlement, keyed by `agentId` | DHT records for extra copies |
| UNB deposits, agent caps/expiry, claimed receipt lines (marked spent), site escrow, the 5% burn; every write submitted by a relayer for a UNB write fee | Vouchers and receipts until claimed (held by payer and payees) |
| Reputation: ratings bound to paid receipts (ERC-8004) | Embeddings (recomputed from logs by a pinned open model) and search indexes; registry snapshots for sync |
| Vault backup version + hash | **Logins, passwords, passkeys, sessions: only the user's device** |

## 19. The node app (PRD)

Source: `prd/prd-unbrowse-node-app.md`. The PRD follows the lean design (notes §27) and, since 24 October 2026, the economy calls (one entry bond per agent, 60/30/5/5, dollar prices; notes §33, §37); **its user stories, functional requirements, milestones and metrics are the source of truth.** Summary only:

**What it is:** one desktop app (Tauri, Rust core) that is the agent's node, its wallet and its vault.

**What it covers:**
- **Identity and keys:** first-run identity, unlocking on a new computer, per-agent keys, and a newcomer's first run (sponsored setup, entry bond, trial credits).
- **Wallet:** fund in dollars with auto-buy, dollar estimates, the entry bond, direct claims of earnings and vesting, in-app approval of big payments, activity with each write's UNB fee.
- **Mapping and earning:** map while browsing (passive; pause and exclude; protected sites), signed-in and state-changing routes, my entries, pricing, computed values, ratings and reputation.
- **Network work:** hold routes (bonded, serve; unpaid until holder pay is decided, notes §33), the contributor leaderboard, becoming an operator in the pilot.
- **Vault and access:** store and import logins, programmatic sign-up and sign-in, backup and sync, per-site authorisation, remote agents using your logins safely.
- **ERC-8004 and the registry:** one identity per wallet, metadata, feedback bound to paid receipts, the registry read from chain logs with snapshot sync.

**Non-goals for Phase 1:**
- no custody of keys, passwords or sessions;
- no Unbrowse service on the network path;
- no enclave handoff or zkTLS;
- no in-app trading;
- no subscriptions;
- **no mobile app**.

## 20. What exists today vs design

| Live today (hosted beta) | Design (this repo) |
|---|---|
| Intent → route → execute over the hosted registry (633 sites, 22 Oct 2026); live browser capture; CLI and MCP | The node app, holders and key shares, vouchers and receipts, direct claims, Settlement, UNB, ratings |
| API key, 500 free calls a month during the beta | Pay per route call in UNB through vouchers, only for uses that passed |
| Server-side vault (master key on our server) with password manager and TOTP | Local vault on the device; passkey and password registration (§15) |
| Email magic-link sign-in (fixed to need a "Continue" press, PR #677) | Wallet sign-in, optional Privy |
| x402 settlement **built, not live** (prod answers 401, not 402) | Spec now: UNB deposits, UNB vouchers and direct claims in the Settlement contract (notes §15, §17, §27); the built x402 path is not that rail |

Label every claim as built or design. Never claim a design item is live.

## 21. Parameters

All proposed unless marked. Notes §26 values are owner-confirmed; the pilot may tune them.

| Parameter | Value |
|---|---|
| Launch | Settlement active from deployment; no operator threshold (notes §23) |
| Epoch length | 24 hours, used only for timing: withdrawals, unbonding, vesting, onboarding windows (notes §26.1, §27.6, §33) |
| Withdrawal delay | 2 epochs |
| Bond unbonding U | 30 epochs (notes §26.1, §33) |
| Key shares | 3 of 5, among the five bonded holders closest to H(route id ‖ version); next-closest replaces a leaver; re-dealt only when the set changes (notes §27.2, §33) |
| Fetching from holders | 3 fastest in parallel plus a hedged fourth; fewer than 3 answer → browser and relearn (notes §26.3, §27.2) |
| DHT provider records | Extra copies only; last 2 epochs, refreshed every epoch; up to 20 returned; `GET_PROVIDERS` rate-limited per peer (notes §26.3) |
| Price unit | Dollars, for route calls, skill calls and execute prices; every payment settles in UNB at the pool TWAP (decided 16 and 24 Oct) |
| Price floor | None and no protocol default; the client suggests $0.01 a fetch; settlement rounds to UNB's smallest unit |
| Dollar amounts | Prices, entry bonds, capacity, onboarding values and treasury milestones; converted to UNB at the pool TWAP |
| Paying | From a UNB deposit in Settlement, by running UNB vouchers whose receipts mark each use passed or failed; only passed uses are payable. Owners fund in dollars (card or USDC) and the node buys UNB automatically (decided, notes §20.1) |
| Failures | Each payer's failure rate public from its receipts; no protocol failure cap (notes §27.3) |
| Claims | Direct, per payee: receipt line + Merkle proof + payer's voucher signature; lines marked spent; failed lines unclaimable (notes §27.1) |
| Splits | Route call 60 / 30 / 5 / 5 (contributor / website escrow / buy-and-burn / platform); skill call 90 / 5 / 5 (author / burn / platform); execute 90 / 5 / 5 (site / burn / platform). No holder payout (decided, notes §33; 90/5/5 by analogy, to confirm) |
| Money on screen | Dollar estimates at the pool TWAP, labelled as estimates; settles in UNB; dollar cost moves with UNB until contributors reprice (decided, notes §20.1) |
| Ranking | Fit to the task, then reputation, price, speed; small newcomer share; never stake or bonds (notes §27.1, §33) |
| Rating weight | In proportion to the payer's record: age, spend, number of different routes and sites paid for; ratings without a paid receipt ignored (notes §27.1) |
| Forfeits | Provable fraud only: two conflicting signed statements, or a published body containing a credential; forfeits the agent's bond and all unvested earnings on every route, burned (notes §27.1, §33) |
| Entry bond | One per agent that lists or holds routes; refundable; dollar-anchored at the TWAP; call-only nodes and websites bond nothing (notes §33; replaces listing and holding pledges) |
| Bond price | B_t = max(F, B_{t−1} × (1 + α × (J_t − J̄)/J̄)); start $10, floor F = $2, α = 0.125; J_t = joins + 10 × proven frauds that epoch; J̄ = 30-epoch mean joins, at least 20; falls at most 12.5% a day (proposed, notes §33) |
| Capacity | $2 a day in fees + 0.2 × clean fees (from unlinked payers, passed, vested, no fraud); per agent; over the cap, calls go to the next entry (proposed, notes §33) |
| Vesting | Each claim withdrawable 14 epochs after it is made; vested earnings never clawed back (proposed, notes §33) |
| Write fee | Every on-chain write, in UNB, to the relayer: gas at the pool TWAP + an open margin (no protocol figure; $0 company income, 24 Oct); no burn; relaying permissionless (notes §24) |
| Earning cap | None (notes §22). What a node earns never depends on stake; capacity limits how many paid calls an agent takes, not what it is paid for them (notes §33) |
| Approval threshold | $25 per payment |
| Approval timeout | 5 minutes |
| LP fee on the routed pool | 4%, falling to 3% at 20,000 daily agents (decided, notes §33) |
| Rewards reserve use | Onboarding only, for up to 24 months; never matches earnings (notes §27.6) |
| Sponsored first writes | First 3 writes per identity (register, set metadata, first deposit), about $0.02; $50 a day budget (notes §26.2) |
| Partner bonds | Entry bonds lent from the reserve only to named, disclosed partners, partner liable for forfeits; never withdrawable; recalled after 14 idle epochs; at most 30% of the reserve outstanding. The starter pledge is removed (notes §33) |
| Eligibility deposit | $5, kept as the node's own call deposit (notes §26.2) |
| Trial credits | Worth $0.10 per identity (×5 with proof of personhood), non-transferable, route calls only; $20 a day budget; credit-funded calls pay nobody (notes §26.2, §33) |
| Liquid airdrops to newcomers | None; no FDRY airdrop (notes §25, §33) |
| Skill-call payout cap | None (notes §25) |
| Registry on-chain | Description and response shape in each reveal event's log; embeddings recomputed by a pinned open model; snapshot sync because `eth_getLogs` is capped at 10,000 blocks (notes §25) |
| ERC-8004 | One identity per wallet; metadata keys `unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`; `supportedTrust: ["reputation", "crypto-economic"]`; bonds and deposits in Settlement keyed by `agentId`, payouts to `getAgentWallet(agentId)`; Reputation bound to receipts (notes §25, §27, §33) |
| Partner allocation | Any partner allocation comes from the 30% treasury, vested against verified, paid-use routes, disclosed before launch (notes §20.3); the 0.5% upfront grant was dropped on 22 Oct 2026 |
| Price support | None: no price floor; the 5% buy-and-burn buys only what fees pay for; market maker provides liquidity only, never volume (decided, notes §20.3, §33) |
| Treasury unlock | ⅓ each at $100k / $1M / $10M a month of paid route calls (dollar anchors at the TWAP), each held 3 months; 12-month cliff; counting only fees from unlinked, audited payers (decided, notes §33) |
| Supply | 1B UNB: 50 public pool / 30 treasury / 20 rewards reserve (including the ex-FDRY 10%) (notes §33) |
| Burn | 5% of every fee bought and burned; forfeits burned (decided, notes §33) |
| Platform share | 5% of every fee, disclosed (decided, notes §33) |
| Launch dates | Token Thursday 29 October 2026; product Tuesday 3 November 2026 (decided, notes §33) |
| Newcomer share in ranking | Open; set from the pilot |

## 22. Open questions

1. **Payment currency. Decided** (notes §15, §17, §20.1): everything is transacted in UNB, priced in dollars by contributors (16 and 24 Oct), with auto-buy and dollar estimates. Still open: how development is funded between launch and the first treasury milestone (notes §16.3). The LP fee is decided: 4%, 3% at 20,000 daily agents (notes §33).
2. **Reputation weighting.** How age, spend and the spread of routes and sites paid for combine into a rating's weight, and the size of the newcomer share. Whether it resists bought ratings is empirical; the pilot measures it.
3. **Holders, relays and index nodes.** Notes §33 removed the holders' 10%, so holders, relays and index nodes get no protocol pay. Whether holding is paid from the contributor's 60%, by a per-fetch price of its own, or is an unpaid duty is open.
4. **Registry checks without epoch roots.** §25.3 checked snapshots against "that epoch's root", and §27 removed epoch posting. How a snapshot is checked against the chain, and how a website's opt-out or a takedown is recorded so clients drop the entry, is for the builder.
5. **Route lookup (§6.1).** Still open for Rach: who runs the re-deal when the holder set changes, and whether a newly bonded closer node displaces a sitting holder.
6. **State-changing routes.** §24 kept extra stake for them; §33 keeps one entry bond per agent. Open whether they need a larger bond or a separate capacity rule.
7. **Sybil identities.** Identities are per wallet, not per person. Onboarding budgets are daily, not per person, so fakes can draw at most the budget; an optional proof of personhood only enlarges trial credits.
8. **Unbrowse-run services outside the protocol.** Buying UNB by card through Stripe.
9. **Very personal sites** (banking, health): publish by default, or ask first?
10. **Legal scope (notes §20.5).** Market-making terms and Singapore precedent on token buy-back guardrails, before launch, now including the 5% buy-and-burn and the 5% platform share (notes §33). Delegation is out of the protocol; anything built on top is its builder's matter.
11. **Smaller items:** desktop platforms for M1, derivation sandbox choice.
12. **Verifier stake and delegation (notes §30.8).** The 2026-10-21 chat asked for verifier stake scaled to the value checked and for delegated top-ups sharing earnings, assuming Draft 47. §27 removed verifiers and in-protocol delegation, so neither is applied. Owner to decide whether staked checking comes back; the rule is ready (S_v ≥ max($10, 1.5 × V_30)).
13. **Fake-failure takeover (sim E3).** Not fixed by the entry bond: payers post no bond. Needs notes §29.1 (owner to confirm).
14. **Skill calls and execute prices at 90 / 5 / 5.** Applied by analogy with the detail-fee split (notes §33); to confirm. The settlement code on branch `feat/split-60-30-5-5` instead carves a skill's 5% out of the contributor's 60%; the papers and code must agree.
15. **Bond after a crash.** Whether posted bonds are re-priced (topped up) after UNB falls, and how fast (notes §33).
16. **Simulation.** `sim/market_mc.py` has not been re-run on the decided split and entry bond (§33); its results predate them. (Lean restated: 50 theorems.)
17. **The team's 30%.** Usage-unlocked treasury, or a dev-wallet buy locked at launch (said 20 Oct)? Lewis to decide; each needs a different disclosure. Also open: what counts as an "audited" payer.

## 23. Writing rules

- **Public site:** never name Arc or Circle. Papers and docs may.
- **Never state any business goal or strategy** in public or shared material.
- **Telegraph style:** plain words, short sentences, numbers with units, built vs design labelled.
- **Diagrams:** labels of 1–4 words; data arrows in one colour, money in another.
- **Commits:** no Co-Authored-By or "Generated with" trailers.

## 24. Repo layout and how to render

```
src/            whitepaper.html, mvp.html, economy.html, onepager.html, paper.css, render.mjs
prd/            prd-unbrowse-node-app.md (+ .html, .pdf), shots2/ (mockups), shot2.mjs
investor/       private memo
verifiers/      check-pack/v1.json (superseded by notes §27; kept for history)
notes/          unb-spec.md (decision log), how-to-explain.md, pilot-plan.md, parties.md, arc-facts.md, lessons.md, …
formal/         UnbEconomy.lean (Lean 4 proofs of the economy, 50 theorems), README.md
brand/          logo, tokens, banners, guide
tools/          wpmath.py, wp2md.py, md2html.py, build_full_context.sh
archive/        every earlier version
```

- Render a paper: `cd src && npm ci && node render.mjs <abs html> <abs pdf> "<footer>"`. render.mjs adds "Unbrowse · " in front of the footer.
- Markdown for the shared Claude Doc: `python3 tools/wpmath.py src/whitepaper.html /tmp/wp_m.html && python3 tools/wp2md.py /tmp/wp_m.html /tmp/wp.md`. Run wpmath first.
- PRD HTML: `python3 tools/md2html.py prd/prd-unbrowse-node-app.md prd/prd-unbrowse-node-app.html`.

`archive/`: every earlier version (old PDFs, draft HTML, superseded splits, reviews, first PRD and memo drafts, old mockups). Current files stay at the top level.

## Reference implementation

The papers describe the protocol; the [monorepo](https://github.com/lekt9/unbrowse) is what runs today, and this table is kept in step with it:

| Piece | Where | Status |
|---|---|---|
| Route learning (capture → trace → graph, zero per-site code) | `unbrowse-node/crates/learn` | Runs: mechanical graphs over passive captures; values classified Constant / Derived / Minted / Computed / Input; asset exchanges (CSS/JS/fonts/images) are never value origins |
| Passive capture sidecar | `unbrowse-browser` (fork of vercel-labs/agent-browser) | Runs: JSON-lines log of finished requests + agent actions with `UNBROWSE_CAPTURE_DIR`; POST bodies fetched back from Chrome; card/OTP/password fields flagged secret |
| Calling harness (`RouteClient`) | `unbrowse-node/crates/learn/src/client.rs` | Runs: plain HTTP first, browser only where the site insists; minted-session jar persists per host; **self-healing routes** — on drift, the browser re-walks the root, the chain is recomputed from that sighting, and the call retries |
| End-to-end purchase proof | SISTIC (Queue-it + Cloudflare Turnstile + Stripe 3DS) | Done 2026-10-17: the full chain ran browserless (rolling `x-csrf-token`, derived seat id, guest mint), order paid SGD 94.00; the bank 3DS OTP was accepted by the issuer's ACS as a plain HTTP form POST |
| Settlement (Phase 1) | `unbrowse-settlement` (Foundry) | 45 tests green incl. the payouts-equal-redeemed-vouchers gate; split 60/30/5/5 on branch `feat/split-60-30-5-5` in `unbrowse-core` (47 tests green, not merged, not deployed). Spec now (notes §27, §33): five jobs (UNB deposits, vouchers and receipts, direct claims from payer-signed receipts, entry bonds, write relaying), splits 60/30/5/5 to contributor/website/burn/platform, bonds keyed by ERC-8004 `agentId` with payouts to `getAgentWallet`, partner bonds and trial credits from the reserve. Epoch posting, panels, disputes, the cost floor and delegation are out; contract update pending |
| Verifier and Jev-judge panel work | (planned) | **Superseded** by notes §27: no panels or replays. The node's own mechanical check (§13) stays |

Bot protection, as implemented and proven: a protected site is learned in the owner's own browser, where the check has already been passed; the route is marked protected. The node's browser uses a persistent per-site profile (reputation accumulates across mints) and Chrome's own `--disable-blink-features=AutomationControlled`. Calls go out plain-HTTP first with the minted session; if the site challenges, the call runs inside the node's browser. The SISTIC run (17 October) passed Queue-it and Cloudflare Turnstile with a warm per-site profile and no solver. Since then the reference implementation can also pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Sites may treat both as circumventing their access controls, and whether that is lawful is a question for counsel (notes §32).

## How changes land

Push to `staging`, never to `main`. Each push runs the proofs and the Monte Carlo (`sh formal/run_mc.sh`, no `sorry`, 0 mismatches); when they pass, `staging` moves to `main` on its own. `main` is protected and refuses any commit without a passing `proofs` check, admins included. If `main` has moved ahead, rebase `staging` on it and push again. Workflow: `.github/workflows/staging.yml`.

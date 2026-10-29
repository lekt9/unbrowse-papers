# PRD: Unbrowse features, use cases and user stories (finalized)

Draft 1 · 26 October 2026 · prepared for Lewis Tham · Status: for review

This is the full list of what Unbrowse is expected to do, from handling a user's logins to what a node runs. It covers only what is final. Something is final when it is either:

- **SHIPPED**: in code. Tagged `SHIPPED (live)` when it runs in the hosted service users reach today, or `SHIPPED (built)` when it exists as tested code that is not deployed. Each cites a code path or commit.
- **DECIDED**: recorded as Lewis's decision: in the decision log on staging (`notes/unb-spec.md`, PRD), in a dated memory-index decision, or approved in a paper's decision log. Each cites the section or the observation and its date.

Everything proposed, recommended, open or contested is in **Appendix A (Not final)**. Where two records disagree, the later dated decision wins; where the later record only reopens a question, the item is Not final. Every disagreement found is in **Appendix B**. Plain-word definitions are in **Appendix C**.

The conversion gap this document serves: nobody pays Unbrowse today (0 payers; card payments are off on the hosted beta, MEM f1f422463aeb). A buyer, a partner (such as the 27 October design-partner call) or a pilot node runner needs one list of what works today and what is committed, without design items passing as live. This document is that list.

## 0. How to read the citations

| Short form | Means |
|---|---|
| `SPEC §n` | `notes/unb-spec.md` on `origin/staging` (identical to `origin/main` on 26 Oct 2026). Owner decisions, dated per section |
| `PRD US-n` / `FR-n` | `prd/prd-unbrowse-node-app.md` on `origin/staging` (Draft 1, updated 21 Oct 2026) |
| `README §n` | `README.md` on `origin/staging` |
| `SPEC-PR2 §n` | `notes/unb-spec.md` on branch `docs/econ-network-2026-10-24` (PR #2, open, not merged): the 24 Oct economy decisions (§33–§37) |
| `D51 §n` / `D51 Annex C` | Whitepaper Draft 51 on branch `whitepaper/v50-ssot` (commit `95e0bf7`, 26 Oct 2026, not merged). Annex C is its decision log; Annex D its open list |
| `Draft 51 fix n` | Lewis's five red-team fixes, decided 26 Oct 2026 (MEM 9d959a623f0c), in the memory's order: 1 earned refund right, 2 earned holder seats, 3 treasury time vesting, 4 nested start, 5 copies (stake removed from picks, exploration only on gaps, listing roots, travelling reputation). `CHANGES-v51.md` numbers the same fixes as items 2–6 |
| `MEM <id>` | A memory-index observation (vault `work`) with its date |
| `U34` | `/home/deck/work/contingency/unbrowse34`, branch `contingency/core-merge` @ `db3ad68` (the 27 Oct demo build; local commits, not pushed, not deployed) |
| `AF` | `/home/deck/work/contingency/ergonomics.wt`, branch `contingency/agent-fixes` (11 commits ahead of `db3ad68`, not merged into the demo build) |
| `CORE` | `/home/deck/work/unbrowse-core` (Rust engine and Solidity settlement) |
| `CLI` | `unbrowse-ai/unbrowse` public client (MIT), checked out at `/home/deck/work/unbrowse-cookied`; `origin/main` @ `e8f5f04b` (2026-10-18, CLI 12.5.0) |
| `U6` | `/home/deck/unbrowse6`, the hosted service (unbrowse.ai) |
| `LAND` | `/home/deck/work/unbrowse-landing-whitepaper` |

Three different codebases carry the name today. They are not the same product:

1. **The hosted service** (U6, unbrowse.ai, remote MCP `https://v3.unbrowse.ai/mcp`, REST) and its thin public client (CLI, npm `unbrowse` 12.5.0). This is what users reach. Production is behind master: last shipped build `63a3290` (15 Oct), master at `1998771` (hub digest 26 Oct 10:30).
2. **The local node demo build** (U34 `contingency/core-merge`): a March-2026 v2.0.2 local node with the Rust core engine merged underneath on 25–26 Oct, for the 27 Oct design-partner call. Local only, not published.
3. **The protocol engine and contracts** (CORE): route learning in Rust, a Foundry Settlement contract. Built and tested, not deployed.

The network described in the papers (nodes, UNB, Settlement on Arc, ERC-8004) is **design**. None of it is live.

## Contents and counts

1. What Unbrowse is · 2. Personas · 3. Feature catalogue (3.1 Discovery · 3.2 Route learning · 3.3 Browserless replay · 3.4 Tool surfaces · 3.5 Auth · 3.6 Registry and listing · 3.7 Verification · 3.8 Pricing and payments · 3.9 Contributors · 3.10 Site owners · 3.11 Nodes · 3.12 Drift · 3.13 Privacy and security · 3.14 Observability · 3.15 Admin and ops) · 4. End-to-end use cases · 5. Non-functional requirements · Appendix A Not final · B Contradictions · C Glossary.

| | Count |
|---|---|
| Features | 149 |
| — shipped in code only (`SHIPPED`) | 70 (of all 87 features with shipped code, 32 run live in the hosted service) |
| — decided and partly or wholly shipped | 17 |
| — decided, design only (not built) | 60 |
| — status pointers (x402 removed; node stake Not final) | 2 |
| User stories, each with Given/When/Then criteria | 156 (224 acceptance criteria) |
| End-to-end use cases | 16 |
| Not-final items (Appendix A tables) | 36, plus the open list in A.3 and the removed list in A.4 |
| Contradictions recorded (Appendix B) | 28 |

## 1. What Unbrowse is

1. Unbrowse is a drop-in browser for AI agents: where a site's own backend API can answer, the agent's call goes to that API and the page is skipped (D51 §3; Lewis 24 Oct point 6).
2. It learns those internal APIs ("routes") by watching a real browser once, then replays them over plain HTTP, about 67 ms against about 7.1 s for a browser agent on a cached route (SPEC §15; README §1).
3. Learned routes go into a shared registry so the next agent reuses them; 641 sites are in the public registry on 26 Oct 2026 (D51 abstract).
4. Logins stay with the user: agents get references, never values (PRD US-011; CLI SDK `vault()` returns refs only).
5. The protocol design moves all of this onto nodes that agents run, paid per route-detail fetch, with 60% to the node that learned the route and 30% to the website (decided parts; the rest of the split is open, NF-01).

## 2. Personas

| ID | Persona | Who | What they need from Unbrowse | Pays? |
|---|---|---|---|---|
| P1 | **Agent developer / builder** | Engineer wiring an agent (Claude Code, Codex, Cursor, elizaOS, LangChain, n8n…) to websites | One tool that turns "do X on site Y" into a structured answer, fast and cheap, including on signed-in sites, with per-end-user logins | Yes: today by API key (metering designed, card payments off); on the network by funding a node in dollars |
| P2 | **The AI agent itself** | The model acting through Unbrowse's CLI/MCP/SDK | A small set of tools; clear answers including "input required" and typed failures; never a password in its context | Through its owner's key, within caps |
| P3 | **Site owner** | A company whose website's internal API is being called | Visibility, control (floor price, execute price, opt-out) and a share of fees for its domain | Earns; never required to do anything |
| P4 | **Contributor / route learner** | A node (or the person behind it) whose browsing teaches routes | Credit as first publisher; earnings when its routes are fetched; no maintenance chores | Earns; pays for others' routes |
| P5 | **Node operator / seat holder** | Someone running an always-on node that holds encrypted route details and key shares, relays and indexes | A guided way to join, see what it holds and earns, and be treated fairly on uptime | Earns (form open, NF-03) |
| P6 | **Enterprise buyer** | A team buying web access for many agents or end users | Org keys with per-end-user isolation, dollar budgets, audit logs, no credential custody risk, measured reliability | Yes |
| — | Investor / token holder | Skipped as a persona. Holding UNB earns nothing (SPEC §2.4, §18; D51 standing decisions); the papers forbid return-promise framing | — | — |


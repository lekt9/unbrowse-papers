# How the foundational papers are built, and what to copy

Prepared 2026-10-24 for the Unbrowse technical paper. Every paper below is in `refs/` (file named in each heading) and was read from that copy. Word counts are from `pdftotext` and include references and boilerplate, so treat them as ±10%.

The question this file answers: what structure, length, tone, problem statement, use of math and citation style made these papers land with technical readers, and which of those choices the Unbrowse paper should copy.

---

## 1. Bitcoin: A Peer-to-Peer Electronic Cash System (Nakamoto, 2008)

`refs/nakamoto-2008-bitcoin.pdf` · 9 pages · ~3,600 words · 8 references

**Sections (12):** Abstract · 1 Introduction · 2 Transactions · 3 Timestamp Server · 4 Proof-of-Work · 5 Network · 6 Incentive · 7 Reclaiming Disk Space · 8 Simplified Payment Verification · 9 Combining and Splitting Value · 10 Privacy · 11 Calculations · 12 Conclusion · References.

**How it states the problem.** The first sentence of the abstract states the goal as a counterfactual: "A purely peer-to-peer version of electronic cash would allow online payments to be sent directly from one party to another without going through a financial institution." The second names the one sub-problem that blocks it (double-spending) and the third says what the paper offers. The introduction is two paragraphs: the cost of trusting intermediaries (reversibility, mediation cost, minimum transaction size), then "what is needed is…". No market sizing, no adoption story, no token talk. The coin is called "electronic coin", defined in one line as a chain of signatures.

**Mechanism.** Each section is a single building block (timestamp server → proof-of-work → network → incentive), each one or two paragraphs plus one diagram. The reader can reconstruct the system from the section titles alone. Steps of the network protocol are a numbered list of six steps (§5).

**Math.** Math appears once, at the end (§11), and only to prove the one claim a sceptic would raise: an attacker's chance of catching up falls exponentially with the number of blocks. It is a gambler's-ruin argument with a Poisson approximation, a short C program and a table of results. Everything else is prose.

**Incentives.** One section (§6), half a page. The incentive is stated as a reason honest behaviour pays more than attacking ("he ought to find it more profitable to play by the rules"), not as a token pitch.

**Prior work.** Cited inline, sparingly, and only where a building block came from: b-money, timestamping (Haber & Stornetta ×3, Massias et al.), Hashcash, Merkle trees, Feller for the probability. No related-work section.

**Tone.** Plain, declarative, short sentences, first-person plural, zero adjectives of excitement. Limitations are stated in-line (e.g. SPV is "more vulnerable if the network is overpowered by an attacker").

**Why it landed.** (1) The whole design fits in nine pages. (2) It names one hard problem and solves exactly that. (3) Every block is an existing, citable primitive; the novelty is the composition. (4) The single piece of math answers the most likely objection. (5) It reads as engineering, not promotion.

## 2. Ethereum white paper (Buterin, 2013–14)

`refs/buterin-2014-ethereum-whitepaper.pdf` · 36 pages · ~13,800 words

**Sections:** Introduction to Bitcoin and existing concepts (history; Bitcoin as a state transition system; mining; Merkle trees; alternative blockchain applications; scripting) · Ethereum (accounts; messages and transactions; state transition function; code execution; blockchain and mining) · Applications (token systems; financial derivatives and stable-value currencies; identity and reputation; decentralized file storage; DAOs; further applications) · Miscellanea and concerns (modified GHOST; fees; computation and Turing-completeness; currency and issuance; mining centralization; scalability) · Conclusion · Notes and further reading.

**How it states the problem.** By teaching the reader the predecessor first. A third of the paper explains Bitcoin's design and its scripting limits (no Turing-completeness, value-blindness, lack of state, blockchain-blindness), so the reader arrives at Ethereum's contribution already holding the gap it fills. The problem is "Bitcoin is a narrow special case of a general state-transition system".

**Math.** Very little: the state transition function written as `APPLY(S,TX) -> S'`, gas arithmetic by example, issuance by table. Pseudo-code and worked examples carry the argument.

**Prior work.** Generous and historical: Szabo, b-money, Hashcash, RPOW, Namecoin, colored coins, Mastercoin. It positions Ethereum as the generalisation of a family.

**Tone.** Essayistic, confident, long. Applications section is speculative and openly so.

**Why it landed.** It turned a one-off (Bitcoin) into a platform by showing the general model, and it gave readers a vocabulary (accounts, messages, gas). Copy: teach the predecessor, then generalise. Avoid: the length and the speculative applications list, which an academic reader skims.

## 3. Ethereum Yellow Paper (Wood, 2014–; Shanghai version efc5f9a, 2025-02-04)

`refs/wood-ethereum-yellowpaper.pdf` · 42 pages · ~28,900 words (incl. appendices)

**Sections:** Abstract · 1 Introduction (driving factors; previous work) · 2 The Blockchain Paradigm · 3 Conventions · 4 Blocks, State and Transactions · 5 Gas and Payment · 6 Transaction Execution · 7 Contract Creation · 8 Message Call · 9 Execution Model · 10 Transition to Proof of Stake · 11 Block Finalisation · 12 Implementing Contracts · 13 Future Directions · Appendices (terminology, RLP, hex-prefix, Merkle Patricia tree, precompiles, signing, fee schedule, VM spec, genesis, Ethash).

**How it states the problem.** In a page: a "secure decentralised generalised transaction ledger". It assumes the white paper did the persuasion.

**Math.** Total. Every object is a tuple with typed fields, every rule a function with a numbered equation (hundreds of them). A conventions section fixes notation before anything else. It is a specification a third party can implement from.

**Prior work.** Short, precise "previous work" subsection.

**Why it landed.** It made Ethereum implementable by independent teams; multiple clients exist because of it. Copy: a conventions section, tuple definitions, numbered equations and an appendix that is a spec. The Unbrowse whitepaper's Annex A already has this shape (A1–A20); the technical paper should promote it and point every equation at a machine-checked theorem.

## 4. Bittensor (Steeves, Shaabana, McAteer, arXiv 2003.03917v1, 2020) and Yuma Consensus (docs)

`refs/rao-2020-bittensor-2003.03917v1.pdf` · 16 pages · ~5,200 words · `refs/bittensor-yuma-consensus-summary.md` (+ raw HTML)

Note: the arXiv listing was later withdrawn (v3 says so); bittensor.com hosts the project's own version under "Yuma Rao". The current mechanism, Yuma Consensus, has no formal paper; it is documented in docs and Subtensor code, with Monte Carlo evidence rather than proofs.

**Sections (v1):** Abstract · 1 Introduction · 2 Method (benchmark; ideal ranking; inter-ranking; stake; competitive weights; running the network; conditional computation; extracting knowledge) · 3 Analysis (payoff model; empirical model; experiments) · 4 Discussion · 5 Conclusion · 6 Appendix (derivations; theorem; zero-regret step).

**How it states the problem.** It borrows Nakamoto's opening almost word for word: "A purely inter-model version of a machine intelligence benchmark would allow us to measure intelligence directly…". The problem is framed in ML terms (benchmarks reward narrow task performance; collaboration is unmeasured), not in token terms.

**Math.** Dense and ML-native: losses, Fisher information, a stake-weighted ranking `R = (1/n) Wᵀ∘S·1`, inflation `S ← S + τR/‖R‖`. One theorem (gradient descent on weights is regret-free) with proof in the appendix, plus small simulations. Yuma Consensus adds a κ-stake-majority clip of validator weights, EMA bonds and an emission split; its guarantee is empirical (honest stake retained above ~70–80% honest utility in simulation), not proved.

**Why it landed (with ML/crypto readers).** It spoke the reader's language (ML loss, distillation, mixture-of-experts) and posed the incentive problem as a learning problem. Its weakness, which researchers notice: stake weights the scoring, so capital buys influence over who is paid, and the core guarantee rests on simulation. Unbrowse's design deliberately differs on both points (no scoring layer; stake never enters ranking or payout, proved).

## 5. Morpheus: "A Network For Powering Smart Agents" (2023) and the Yellowstone Compute Model (Voorhees, 2024)

`refs/morpheus-2023-network-for-powering-smart-agents.pdf` (9 pp, ~3,600 words), `refs/morpheus-whitepaper.md`, `refs/morpheus-yellowpaper.md`, `refs/morpheus-yellowstone-compute-model.md` (~2,900 words). A separate run is writing a Morpheus case study; this file covers structure only.

**Sections (white paper):** Introduction ("Why Morpheus?") · Conceptual overview · Key concepts (smart agents; proofs and incentives; tokenomics) · Context and history · Enter Morpheus · Token rewards and economics · Utility of MOR (near/mid/long term) · Tail emissions · Proof of Community, Code, Compute and Capital · rewards by smart contract · free market sets fees · storage, security, tech stack · 90-day bootstrapping · Conclusion. The "Yellow Paper" is a short technical reference (contract specs, distribution tables), not a formal spec.

**Yellowstone:** Summary · Background (quotes the original rule) · "three major issues" (per-inference fees hurt UX; self-dealing spam earns emissions; stake-priority ignores latency and cost) · goals (5) · model (users, providers, router, compute contract) · standard weights and measures · rates · definitions · workflow · outcome.

**Tone and why it lands (with crypto readers) / doesn't (with academics).** The white paper is token-led: emissions, allocation and utility phases dominate, and authors are pseudonyms ("Morpheus, Trinity & Neo"). Academic readers discount that. Yellowstone is the opposite and is the better model: it quotes the old rule, names its exploits plainly (self-dealing spam; ranking by holdings ignores quality), and replaces it with "pay providers only for compute actually provided through a competitive bid". That is close to Unbrowse's own reasoning (pay only for passed uses; stake never ranks), so cite it as convergent prior work.

## 6. The semantic/agentic web papers (audience norms)

| Paper (file) | Venue, length | Shape | What the audience expects from us |
|---|---|---|---|
| Berners-Lee, Hendler, Lassila, "The Semantic Web", Sci. Am. 2001 (`bernerslee-2001-semantic-web.pdf`, print copy) | magazine, ~5k words | Opens with an agent scenario (Lucy's agent books Mom's therapy), then explains the layers (XML, RDF, ontologies, agents) | The agentic web is their 25-year-old vision. The scenario assumed sites would publish semantics. Our claim must engage that assumption directly, not ignore it. |
| Sambra et al., "Solid" 2016 (`sambra-2016-solid.pdf`) | tech report, 16 pp | Problem (data locked in apps) → architecture on W3C standards (LDP, WebID, WAC) → prototypes → scalability experiments | Standards-first. They will ask: why not publish data as Linked Data? Answer: because sites don't, and we measure that. |
| Verborgh et al., "Triple Pattern Fragments", J. Web Semantics 2016 (`verborgh-2016-triple-pattern-fragments-jws.pdf`) | journal, 31 pp | Problem (few live queryable graphs; endpoints expensive) → framework (LDF axis of server vs client cost) → interface → client algorithm → evaluation → limits | The cost-trade-off framing: who pays for query work. Routes are a point on that axis (fixed, server-chosen fragments; client composes). Cite it as the frame. |
| Zhou et al., "WebArena", ICLR 2024 (`zhou-2023-webarena-2307.13854.pdf`) | conference, 22 pp | Environment → 812 tasks → evaluation → GPT-4 agent 14.41% vs human 78.24% | Benchmarks and reproducible numbers. Any performance claim needs an n, a CI and a re-run command. |
| Song, Xu, Zhou, Neubig (CMU), "Beyond Browsing: API-Based Web Agents", arXiv 2410.16464v3, June 2025 (venue not checked) (`song-2024-beyond-browsing-api-agents-2410.16464.pdf`) | 20 pp | API-only vs hybrid agents on WebArena; hybrid 38.9%, +24.0 absolute over browsing | Direct support for our premise, and the limit: they had APIs because WebArena's apps publish them. We supply APIs for sites that don't. |
| Ehtesham et al., agent-protocol survey 2025 (`ehtesham-2025-agent-protocols-survey-2505.02279.pdf`) | survey, 21 pp | MCP, ACP, A2A, ANP compared on discovery, transport, security | Positioning: those protocols assume the site (or a vendor) runs a server. We work without that. |
| Bonatti, Hartig, Hogan, Verborgh et al., "Towards Computer-Using Personal Agents", Dagstuhl 25051 report, arXiv 2503.15515 (`bonatti-2025-computer-using-personal-agents-2503.15515.pdf`) | report, 8 pp | Scenario → CUPA concept (agent + personal knowledge graph) → research directions → roadmap | Its §7 proposes agents that "observe HTTP requests made to a particular website … to invoke requests and actions directly via HTTP". That is our thesis, in their words. Quote it; do not claim novelty for the idea, claim it for sharing and maintenance. |
| Hogan, Lassila, Hendler, "Unrethinking the Semantic Web", 2026 (`hogan-lassila-hendler-2026-unrethinking-semantic-web.pdf`) | position paper, 8 pp | Re-reads the 2001 scenario; argues the destination stands and the path "requires some rerouting" | The vision's authors invite new routes to the same goal. Frame Unbrowse as one, not as a replacement. |
| Longpre et al., "Consent in Crisis", arXiv 2407.14933, 2024 (NeurIPS D&B per our recollection; venue not re-checked) (`longpre-2024-consent-in-crisis-2407.14933.pdf`) | 41 pp | Longitudinal audit of 14,000 domains' robots.txt and ToS | The consent question. 28%+ of the most critical C4 sources restricted in one year; 45% of C4 restricted by ToS. Our site-escrow and opt-out answer must be specific. |

---

## What made them land, distilled

1. **One sentence of counterfactual, one named blocking problem.** Nakamoto and Bittensor both open with "A purely X version of Y would allow Z." The reader knows the goal and the obstacle in two sentences.
2. **The system is a short list of blocks, each with its own section title.** A reader can rebuild the design from the table of contents.
3. **Every block is a citable existing primitive.** The novelty is the composition, which makes the paper easy to trust.
4. **Math exactly where a sceptic would push.** Bitcoin has one calculation; it answers "can an attacker rewrite history?" The Yellow Paper is all math because its job is to be implementable. Choose per claim.
5. **Limitations stated in the body, not hidden.** Bitcoin says SPV is weaker under attack. Yellowstone names its predecessor's exploits.
6. **Token talk minimal and late (Bitcoin), or a separate document (Ethereum's white vs yellow paper).** The papers that academics cite are the ones where the token is a mechanism detail, not the subject.

## What the Unbrowse paper copies

| Choice | From | How it shows up in `unbrowse-technical-paper.md` |
|---|---|---|
| Counterfactual opening sentence + one blocking problem | Bitcoin, Bittensor | "A peer-to-peer map of websites' first-party APIs would let any agent call any site in one request…" Blocking problem: keeping the map true as sites change (freshness), without a trusted operator. |
| Short numbered sections, one block each | Bitcoin | 13 sections, each a block: routes, registry, calling and checking, selection, settlement, pledges, incentive analysis… |
| Conventions + tuple definitions + numbered equations | Yellow Paper | §2 Model and notation; definitions D1–D9 reuse the whitepaper's Annex A. |
| Math only where a sceptic pushes, and machine-checked | Bitcoin §11, Yellow Paper | Each claim (no over-payment, self-dealing loss, stake never ranks) stated as a proposition with the Lean theorem name, file and line. Definitional "theorems" are labelled as such. |
| Teach the predecessor, then generalise | Ethereum WP | §1 explains why browser agents and published agent protocols each fall short, with measured numbers. |
| Related work that engages the field's own assumptions | Solid, TPF, WebArena norms | §11 places routes on Verborgh's server-cost/client-cost axis, answers the Semantic Web's "sites will publish semantics" assumption, and cites Song et al. as the closest empirical support. |
| Limitations in the body | Bitcoin, Yellowstone | §12 lists what is unproved and what the simulations found broken (free fake failures), not only what works. |
| Token separable | Ethereum's white/yellow split | The mechanism is specified in a settlement currency (USDC) with a generic collateral asset for pledges. The token appears only in Appendix C. |
| Reproducibility | WebArena | Every number carries n, date and the command that re-runs it, or is marked TODO. |

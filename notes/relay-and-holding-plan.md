# Plan: "Relay for others", holding, and the §33 economy migration

Checked against `staging` (spec §33–§36, 24 Oct 2026). Written because the node's **"Relay for others"** toggle is greyed out and the ask was to "build it out properly." Building against the spec surfaced that the premise has changed.

## The finding (read first)

The **paid holder role is gone**, and **how holding is paid is an open decision**:

- **§33.1 #1** — the detail-fee split is **60 / 30 / 5 / 5** (contributor / site escrow / buy-and-burn / platform). *"The old 60/30/10 split (10% to holders or nodes) is gone; the holders' 10% of §27 is removed."*
- **§33.4** — *"Removed: the holders' 10% … credit-funded calls pay nobody."*
- **§33.5 #1 (OPEN)** — *"Holding, serving and checking pay. With the holders' 10% gone, nothing pays for holding and serving bodies and key shares, and no line pays a checker. Unpaid duty of the contributor, paid from its 60%, or a per-fetch price of its own? Who pays checkers? Open."*

So a 10%-earning holder role must **not** be built: it contradicts §33, and the question it would answer is explicitly undecided and owned by the economy owner (Steve decides economy; Lewis approves).

## Where the code and docs actually stand (all trail §33)

| Layer | Implements | §33 canon | Gap |
|---|---|---|---|
| `LeanSettlement.sol` (ships, node embeds it) | §27: 60 / 30 / **10 holders**, per-route `pledge`/`holdRoute`, `listEntry` | 60 / 30 / 5 / 5, **no holder**, one **per-agent entry bond** | split + stake model |
| `Settlement.sol` (Phase-1, superseded) | 55 / 30 / 5 / 10 via `Split.sol` | — | retire |
| `Split.sol` | `CONTRIBUTOR 5500 / WEBSITE 3000 / SKILL 500 / NETWORK 1000` | 6000 / 3000 / 500(burn) / 500(platform), no network | rewrite |
| Node `hold_routes` setting | read only in a test; not wired | (depends on §33.5 #1) | — |
| Node peer layer (`crates/net`, `peers.rs`) | serves the node's **own** routes; admission by identity; version-gated | fine for availability; no paid-holder logic | — |
| Window "Relay for others" | hard-coded off + greyed | no paid role exists | reframe/remove |
| GitBook docs (PR #15) | just settled on §27 60/30/10 | 60/30/5/5, no holder | update after decision |
| A prior commit already flags this: *"docs(settlement): flag that the contract split and admin roles trail whitepaper Draft 49"* | | | |

## The blocking decisions (economy owner, not implementable until made)

1. **§33.5 #1 — does holding/serving get paid, and how?** Options the spec itself lists:
   - **(a) Unpaid duty of the contributor**, out of its 60%: the contributor's own node holds and serves its own routes; there is no separate paid "holder." → "Relay for others" becomes *availability*, not earnings.
   - **(b) A per-fetch serving price** the holder sets, like the detail fee: a real paid role, but a new line the split and the Lean proofs don't have.
   - **(c) Checkers** — who pays them — is open in the same item.
2. **Team's 30% (D1, §33.5 #6)** and **flat-3% vs pool fee (§34.5 #1, §35.3 #1)** — unrelated to holding, but both open and both block a clean economy freeze.

## Proposed resolution for "Relay for others"

Until §33.5 #1 is decided:

- **Now:** **remove** the greyed "Relay for others" toggle from the window (a control that toggles nothing is worse than its absence), OR relabel it *"Keep my routes available to the network"* — an **availability** switch (the node answers the `listings`/fetch protocol for its own routes), with **no earnings claim**. This matches what the peer layer already does and claims nothing the spec removed.
- **If §33.5 #1 → (a) unpaid duty:** keep the availability switch; the contributor holds its own routes; no settlement change for holding. Done.
- **If §33.5 #1 → (b) per-fetch serving price:** then build the real holder role — opt-in, a serving price, a receipt line and claim for served fetches, storage/eviction (the `storage_gb` setting), and the Lean proofs extended. This is a settlement-contract + node + proofs project, scoped only after the decision.

## The §33 economy migration (decided parts — separate from holding)

These are **decided** in §33 and should land regardless of §33.5 #1, replacing §27 in the contract, the node and the docs. A settlement branch `feat/split-60-30-5-5` was started (per §33.5 #2) — reconcile with it rather than duplicate.

1. **`Split.sol` + `LeanSettlement` split → 60 / 30 / 5 / 5** (contributor / site escrow / **buy-and-burn** / **platform**); remove `HOLDERS_PCT`/`NETWORK`. Skill/execute calls → **90 / 5 / 5** (author or site / burn / platform).
2. **Per-route pledges → one per-agent refundable entry bond** (§33.2): price rule `B_t = max($2, B_{t-1}×(1+0.125×(J_t−J̄_t)/J̄_t))`, start $10; capacity `$2/day + 0.2×clean fees`; vesting 14 epochs; unbonding 30 epochs; forfeit the whole bond + unvested on provable fraud, burned. **Stake never ranks.**
3. **Credit-funded calls pay nobody** (§33.4).
4. **Starter pledge → bonds lent only to named, disclosed partners** (≤30% of reserve, recalled after 14 idle epochs).
5. **Node:** replace per-route pledge flows with the per-agent bond; drop the holder-share accounting; keep admission, versioning and own-route serving.
6. **Lean proofs** `formal/UnbEconomy.lean` already restated for §33 (50 theorems, §33.5 #5) — align the contract to them, and re-run `sim/market_mc.py` (still on 60/30/10, §33.5 #5).
7. **Docs** (GitBook PR #15, README): 60/30/5/5, no holder payout, per-agent bond; retire the 60/30/10 wording.

## Sequence

1. **Decide §33.5 #1** (owner). ← blocks the holder role only.
2. **Window:** remove or relabel "Relay for others" to an availability switch (no earnings). ← can do now.
3. **Settlement:** land §33 split + per-agent bond on `feat/split-60-30-5-5`, aligned to the restated Lean proofs; retire `Settlement.sol`; make `LeanSettlement` canonical in its README. ← decided, large, its own PR(s).
4. **Node:** migrate pledge→bond, drop holder accounting. ← follows the contract.
5. **Docs:** re-align to §33. ← after the contract lands so numbers match reality.
6. **Holder role (only if §33.5 #1 → per-fetch):** design + build as its own project.

## What this plan deliberately does **not** do

- It does not build a 10%-earning holder role (removed by §33).
- It does not resolve §33.5 #1, D1, or 3%-vs-pool — those are the owner's economy calls, flagged here, not decided.

---

## Update (2026-10-29): the spec moved past §33 — holder pay is decided, and the currency changed

Reading the Lean proofs and the later spec sections on `staging` shows §33 is itself superseded, and the holder question is **answered** — but the target is much bigger than a split change.

- **§47.2 (27 Oct) — the split is 55 / 30 / 5 / 5 / 5:** contributor / website escrow / platform / **holders that served (5%)** / buy-and-burn. The holders' share is **back**, at 5%, split among the holders that served the use (paid on passed lines, and on failed lines for a payer with the refund right). This is the mechanism — a **fixed 5% share**, not a holder-set per-fetch price. `formal/UnbEconomy.lean` already proves it (`split_conserves`, `burn_at_least_twentieth`).
- **§41 (27 Oct) — USDC is the operating currency; UNB is only the bond you lock to work.** Using the map (route fees) is paid in **USDC**; UNB is the entry bond and the thing bounties pay. "Supersedes 'settled in UNB' in §33, §34." This is a currency-rail change, not just a number.
- **§42 — UNB grows the map through buyer-funded bounties** that fill a builder's entry bond first.
- The spec is **still being edited today**: notes run to **§62 (2026-10-29)** — §58 (demand/target price), §59 (fees count when claimed), §60 (backing another wallet's bond), §61 (unverified entries stay usable), §62 (which hosts a route may call).

### What this means for the build

- The **holder role will be built** — the canon pays serving holders 5%. So the "Relay for others" control returns once the role exists; removing it now (PR #32) is correct in the meantime.
- The target is **§41 + §47.2**, not §33: a **USDC** fee rail, a **five-way 55/30/5/5/5** split, a **per-wallet UNB entry bond**, a **5% serving-holder** line with its receipts/claims, and **bounties**. The shipped `LeanSettlement` (60/30/10, UNB fees, per-route pledges) is several versions behind all of it.
- **Risk:** the design is not frozen (daily edits, open items, "the whitepaper wins where the two differ"). A full settlement + currency rewrite against a moving target will churn.

### Recommended sequence (revised)

1. **Freeze a target spec version with the owner** (e.g. "build to §41 + §47.2 + §62 as of 2026-10-29"), so the rewrite has a fixed target. ← do before the big build.
2. **Land the `Split` → 55/30/5/5/5** change first: it's pinned by the Lean proofs (stable), small, and testable. `Split.sol` and the `LeanSettlement` split path, with forge tests that match `split_conserves` / `burn_at_least_twentieth`.
3. **Then** the larger pieces, each its own PR against the frozen target: USDC fee rail; per-wallet entry bond (replacing per-route pledges, with the §33.2 reaction formula); the 5% serving-holder line + receipts/claims (this is the holder role); bounties.
4. **Node + window** follow the contract; the holder role re-adds the "Relay for others" control as a real paid opt-in.
5. **Docs** re-align to §41/§47 once the contract matches.

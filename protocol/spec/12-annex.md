## Annex A. Parameters

Every protocol parameter, with its value, status, the date it was decided and the decision it came from (R0.3).

{{params-table}}

## Annex B. Lean names

Parameters and the Lean definitions and theorems in `formal/` that use them.

{{lean-table}}

To check every proof and run the Monte Carlo against the same definitions, run `sh formal/run_mc.sh`.

## Annex C. Open items

Nothing here is a rule. Each item is OPEN (owner) until it is set and published; a parameter is set before the mainnet contracts deploy (R10.12).

### C.1 Open parameters

Generated from `protocol/params.toml`: every parameter whose status is *open*.

{{open-table}}

### C.2 D-team: the team's share (settled 29 October 2026)

Settled by spec §65: the team's share is Unbrowse's {{allocation.unbrowse}}, owned outright, {{allocation.unbrowse_tge}} unlocked at genesis and the rest vesting by time (R9.12); any investors hold through it. The split between team, company and investors is a cap-table matter. Still OPEN (owner): the owner's reading of the words behind the genesis unlock ({{allocation.tge_liquid_max}} at most), and the sizes of the builders, liquidity and FDRY migration lines (spec §65.5). (spec §33.5, §40.3, §50.1, §65)

### C.3 D-fee3: the company's share of UNB volume

On 24 October 2026 the owner decided the company takes a flat share of all UNB trading volume as revenue. The pool rule (R9.28) pays its fee to liquidity providers in proportion to the liquidity they supply. The two are not reconciled. Since payments moved to USDC (spec §41), UNB volume comes only from bond buys, burn swaps, bounty swaps, onboarding sales, cash-outs and trading, and the company's main income is the platform share of fees. Recorded conflict of interest: a fee on UNB volume must never be a reason to route payments through UNB. OPEN (owner). (spec §35.1, §40.3, §41.4; CONSOLIDATION.md)

### C.4 Onboarding at the alternative budget

Onboarding at {{onboarding.daily_alternative}} per epoch, under the same lifetime cap of {{onboarding.lifetime_cap}}, in place of {{onboarding.daily}}. Modelled: it halves the effect on UNB's price and reaches the cap much later. OPEN (owner). (spec §50.1)

## Annex D. Documents

*Informative.* These explain this specification; none of them is a source of rules (R0.1).

- **The whitepaper**, "On Indexing the Entire Internet's APIs for Agents" (`papers/whitepaper.md`): the case and the mechanism.
- **The economy companion** (`papers/economy.md`): the two currencies, bounties, the bond, allocation and launch.
- **The selection companion** (`papers/selection.md`): ranking, serving, liveness and the checks that keep the map true.
- **Frozen history** (`archive/`): whitepaper Draft 63, economy Draft 50 and the proposal paper of 28 October 2026.
- **The arXiv paper**, "Mining the Machine Web: A Peer-to-Peer Index of Websites' Internal APIs, Paid by Use, Not Issuance" (`arxiv/main.tex`).
- **`formal/`**: the Lean models and theorems named in this specification, and the Monte Carlo that checks them against independent contract-style references (`formal/README.md`).
- **`sim/`**: the simulations behind the values marked as modelled, among them the launch simulation (`sim/launch-2026-10-27/`) and the rating simulation (`sim/rating-2026-10-27/`).
- **The decision log**, `notes/unb-spec.md`, cited here as "spec §NN" until each decision becomes an Unbrowse Improvement Proposal (R0.4).

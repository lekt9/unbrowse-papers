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

Settled by spec §68: the team line is {{allocation.team}}, locked {{vesting.lock_short}}, and the treasury {{allocation.treasury_1}} (locked {{vesting.lock_short}}) and {{allocation.treasury_2}} (locked {{vesting.lock_long}}); nothing unlocks at genesis (R9.12); any investors hold through the team line, a cap-table matter. The team may buy up to {{allocation.team_launch_buy_max}} on the open market at launch, disclosed (R9.4a). The trade tax goes to Unbrowse; the public launch pool trades in UNB's existing public pool (spec §70.1 item 7). Still OPEN (owner): whether the tax is the pool fee or on top of it, the LP lock, when and how large Unbrowse's own pool is, and the new values of the reserve-derived caps, which shrink with the reserve (spec §68.3, §68.4). (spec §33.5, §40.3, §50.1, §65, §66, §68)

### C.3 D-fee3: the company's share of UNB volume

On 24 October 2026 the owner decided the company takes a flat share of all UNB trading volume as revenue. The pool rule (R9.28) pays its fee to liquidity providers in proportion to the liquidity they supply. The two are not reconciled. Since payments moved to USDC (spec §41), UNB volume comes only from bond buys, burn swaps, cash-outs and trading (bounties swap nothing since spec §80), and the company's main income is the platform share of fees. Recorded conflict of interest: a fee on UNB volume must never be a reason to route payments through UNB. Under spec §68.2 item 6 the {{pool.trade_tax}} trade tax goes to Unbrowse, which is such a share. Settled by spec §97 (5 November 2026): the trade tax is the pool's own fee (R9.28), not a charge on top, and it replaces the flat share. (spec §35.1, §40.3, §41.4, §97; CONSOLIDATION.md)

### C.4 Onboarding at the alternative budget (retired 31 October 2026)

Retired by spec §70.1 item 6: the reserve no longer pays onboarding, so it has no onboarding budget to choose between. Spec §76 then removed the sponsor too (R9.17 to R9.20), so there is no onboarding to budget.

### C.5 Open since the token went live (spec §70.4)

- How UNB's genesis supply is held today against the lines of R9.3, and in which wallets; disclosed before the opening (R11.6).
- The pilot's length (`launch.pilot_length`), and whether it runs on testnet before mainnet (R11.3).
- Unbrowse's own liquidity (`pool.own_lp`); the reserve-derived caps (spec §68.3, §68.4). (The trade tax's relation to the pool fee was settled by spec §97: it is the pool fee.)

### C.6 Retired: capability bounties

Retired (owner, 2 November 2026): its questions (the sponsorship rate, how a task is identified, commitments released by fake volume, builders UNB left after the phase) belonged to the capability bounties first written into spec §80, which the bounty design of spec §80 replaced the same day (R8.1). Open bounty questions, if any, are listed with the bounty rules.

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

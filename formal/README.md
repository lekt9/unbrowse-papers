# Formal checks (Lean 4)

These files prove the rules' arithmetic and logic for every input, under Lean 4's standard axioms only (`propext`, `Quot.sound`, `Classical.choice`), with no `sorry` or `admit`. They prove a model of the rules, not the Solidity: the contracts' own tests and invariants live in unbrowse-core.

Run all of them, then the Monte Carlo check of the same definitions against independent references:

```sh
sh formal/run_mc.sh        # Lean 4.35.0, core only, no Mathlib
```

CI runs this only when `formal/` changes (spec §92, P6).

| File | Theorems | What it proves |
|---|---|---|
| `UnbEconomy.lean` | 64 | The fee split (R4.1), self-payment never profits, vouchers and claims, supply only falls, the bounty release split (R8.9) |
| `UnbLaunch.lean` | 83 | The supply ledger and allocation, lock schedules, the pool's buy cost, the switch rule (R5.17), vesting |
| `UnbPool.lean` | 23 | The route pool (R6.25): the 70/30 split of the contributor share, stake from zero (spec §85) |
| `UnbVerify.lean` | 19 | Checks and warm-up (R6.27, R6.29, spec §91), the fraudster's own-bond forfeit (R6.16) |
| `UnbDesign.lean` | 2 | Design settings that are best, not only safe |
| `UnbShare.lean` | 1 | Top-ups are the wallet's own stake (R6.23) |
| `UnbMonteCarlo.lean` | | 635,000 random scenarios: 485,000 on the economy, 150,000 on the launch rules |

192 theorems in all.

## What stays here

A theorem stays when a current rule in `protocol/spec/` or a `lean` field in `protocol/params.toml` names it; `tools/protocol.py check` fails on a citation of a theorem that doesn't exist. Spec §92 removed the files and theorems for retired, never-adopted and deleted mechanisms (`UnbSeats`, `UnbContest`, `UnbWitness`, delegation, jurors and marks, backers' forfeit, the free-failure cap, failure reports, capacity, and the bounty reports, reopen and silence burn). Git and the tag `archive-2026-11-04` keep them. The comment at the top of each file says which spec sections it first proved; the table above is what it proves now.

`arxiv/anc/` holds the copies the arXiv draft was written against. arXiv is frozen until the week it is submitted, so those copies are not kept in step.

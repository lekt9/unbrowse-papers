# Historical Python-only experiment

This grid was evaluated in Python, not Quint. The requested Quint-only replacement is `../quint-reputation-grid-2026-11-09/`; its results must be reported separately.

# Strategic reputation-policy grid

Graph node: `research.reputation-grid`, in [graph PR 6](https://github.com/unbrowse-ai/unbrowse-graph/pull/6).
This is a behavioural stress experiment extending papers PR 104. It changes no production rule or token value.

The search enumerates 1,944 policies and 68 hypothetical environments, for 132,192 policy/environment evaluations.
It keeps incomparable trade-offs on a Pareto frontier rather than combining harm and newcomer access in a weighted
average. Policies that let unverified allegations remove rivals are comparators and are structurally ineligible.
Configurations where gaining evidence reduces exposure are also ineligible. Other safety, version, ownership and principal protections belong to the preceding scoped-endorsement model;
this grid does not reverify them against real code.

## Search space

| Dimension | Hypothetical values |
|---|---|
| Initial exploration budget | 0.01, 0.05, 0.15 of one client's opportunity budget |
| Evidence steps to maximum standing | 1, 4, 8 |
| Established actor's share of non-exploration budget | 0.1, 0.5, 1.0 |
| Cooldown after confirmed exploitation | 0, 2, 8 abstract rounds |
| Evidence family | raw ratings, paid receipts, observed outcomes |
| Fresh-identity admission | individual allowances, shared exploration budget |
| Warning consequences | allegation-based exclusion, evidence-only consequences |
| Standing-to-exposure ramp | linear, quadratic |

The environment grid crosses continuation discount (0.5, 0.95), gain from an exploit per opportunity (0.5, 2.0),
detection probability (0.2, 0.8), source corruption (0, 0.5), observation error (0, 0.1) and attack cost (0, 0.25).
Boundary environments add no future business, no detection, fully corrupted sources and private unverifiable
outcomes. Four intermediate/exit/private environments are held out from frontier construction and evaluated on
the configurations selected by each individual objective. They are sensitivity checks, not independent empirical
validation.

All numbers are dimensionless fixtures. Empirical detection, reviewer corruption, errors, attack gains and costs,
future participation and independence are **MISSING**. The search cannot choose real production parameters.

## Behavioural model

`grid.py` solves a 32-round discounted decision problem by backward induction. Standing starts at zero and grows
through observed honest work or accepted fabricated evidence. Each round, an adversary chooses honest work,
exploitation, fabrication, identity reset or disposable aliases. It can build a history before exploiting, act
repeatedly, reset after exclusion, or keep its established identity while operating fresh aliases. The model
assumes no enforceable link between the established and fresh identities. Alias batches contain 1, 4 or 16 keys;
this bound is not proof of resistance to larger attacks.

Honest net utility per opportunity is a fixture, 0.8, reduced by observation errors. Exploitation earns the scenario's
gain less its attempt cost, multiplied by exposure. Detection resets standing and triggers cooldown. A new key can
escape the cooldown but starts with no standing; key creation is free in this model. Neither cooldown nor reset
confiscates principal. Disposable-alias attacks preserve the established identity. Reviewer budgets, direct-observation
authorization and custody are not part of this strategic state.

Evidence-family transitions are explicit hypotheses in `transitions`, not literature estimates: raw ratings admit
fabricated evidence with probability 0.9; receipts use 0.5 + 0.5 × corruption and incur a fixture fabrication cost;
observed outcomes admit fabrication at the observation-error rate for publicly observable tasks, or at the corruption
rate for private tasks. Successful honest observations promote standing with probability detection × (1-error) ×
(1-corruption). These assumptions favour accurate, independently observable outcomes where those outcomes exist.
The model does not establish that such a verifier exists for an authenticated route.

A shared exploration pool limits total exposure to fresh aliases but cannot distinguish newcomers from aliases.
With ten honest newcomers and sixteen aliases, the equal-share model gives aliases sixteen of twenty-six shares.
The individual-allowance comparator has no shared-pool dilution in this model, but its aggregate alias exposure
can grow up to the total client budget. This zero is not proof of zero newcomer crowd-out in a real scheduler.
The grid models one strategic actor against an opportunity budget, not simultaneous population scheduling.

Known finite horizons can encourage end-game exploitation. The output therefore reports both the optimal adaptive
policy's advantage over always-honest work and one-step deviations at the beginning of the horizon, with honest
continuation. It does not claim an infinite-horizon equilibrium or generalise an end-game effect to all societies.

## Objectives and outputs

Minimise each of: worst adaptive attack advantage, worst established/newcomer one-step deviation on the Cartesian
grid, idealised abstract-round wait to earn standing, shared-pool dilution and fresh-alias burst exposure. No scalar
score hides a failure. `all_scenarios_deterred` requires no positive adaptive advantage in any included environment
and structural eligibility. That is a strict diagnostic, not a promise that arbitrary attacks have been covered.
The search does not admit the trivial deny-everyone policy: exploration is positive throughout.

`results/summary.json` records counts, missing inputs and a nondominated configuration selected by each individual objective;
these extrema are not recommendations. `frontier.json` lists nondominated objective vectors and all their policy
ids. `policies.json` and `policies.csv` retain each policy, including rejected ones. `evaluations.csv.gz` retains
all policy/environment results. `heldout.json` records the four extra environments and their results.

Run:

```sh
python3 -m unittest discover -s experiments/reputation-grid-2026-11-09 -p 'test_grid.py' -v
python3 experiments/reputation-grid-2026-11-09/grid.py
```

Nine code checks pass, including comparison of backward induction with exhaustive small action-tree enumeration,
no-future and detection edge cases, transition probabilities, alias attacks that retain the main identity, the growing-exposure wait calculation, monotone exposure, and the
structural exclusion of allegation-based bans. A limited run writes `pilot/`; it never overwrites `results/`.
The corrected full search completed in 123 seconds with exit code 0. It evaluated all 132,192 pairs, retained
918 structurally eligible policies and produced 28 nondominated objective vectors representing 95 policies. No
eligible policy deterred every scenario. `RESULTS.md` interprets the results. Validation corrected newcomer wait
to account for rising exposure, excluded non-monotone exposure settings and restricted objective extrema to
nondominated configurations before this run. The initial run is superseded and supplies no recommendation.

The model treats corruption and reliable observation as inputs. It does not explain endogenous trust formation,
reviewer effort, coalition formation or sanction legitimacy. It does not model the bonding curve, market prices,
actual token returns, request sandboxing, Sybil identity certification, pay-once adoption dynamics or Solidity
conformance. Those limits mean even a hypothetical all-pass configuration would not solve every reputation or
security problem. The literature basis and next behavioural questions remain in `research.reputation-foundations`.

# Strategic reputation grid in Quint

Experimental derivation `quint.strategic-grid` in graph PR 6; papers PR 104. Lewis: “do it with quint for all” (9 November 2026). No production rule or token number is adopted here.

`strategic.qnt` owns the policy enumeration, environment enumeration, strategic actions, transition probabilities, immediate utility, backward induction, eligibility, six comparison objectives and interval-based Pareto comparisons. `dispatch.py` only starts Quint, decodes ITF and serializes Quint outputs into the next Quint stage. It does not calculate model results, choose policies or compute a frontier. The generated `analysis.qnt` is Quint source, retained with the run.

The separate `../reputation-grid-2026-11-09/` run is **historical Python-only evidence**, not a Quint result. The rank comparison and scoped-endorsement experiments already use Quint. Their state models and this strategic model test different assumptions; they are not a verified composition with production Solidity or the HTTP executor.

## Run

Requires Quint 0.33.1, Node 22 and Python 3 for dispatch/export. Local tool paths are in `check.sh` and `dispatch.py`.

```sh
sh experiments/quint-reputation-grid-2026-11-09/check.sh
python3 experiments/quint-reputation-grid-2026-11-09/dispatch.py
```

The complete run evaluates 1,944 policies × 68 environments, each with a 32-round discounted decision model. Each pair enumerates every action at every standing/cooldown state by backward induction. This is deterministic finite-domain evaluation in Quint, not 132,192 random traces and not an infinite-horizon equilibrium proof. Four held-out environments are evaluated by Quint on the objective extrema selected by Quint. These settings test hypotheses; empirical inputs are MISSING.

The policy dimensions are exploration, evidence steps, established exposure cap, cooldown, evidence source, identity/shared admission, warning treatment and linear/quadratic ramp. The environment dimensions are future participation, attack gain, detection, corruption, observation error and attack cost. Boundary environments retain no future participation, no detection, all sources corrupt and private unverifiable outcomes.

Actions include honest work, exploitation, fabricated feedback, identity reset, unverified rival warnings in the comparator, and 1/4/16 disposable aliases while retaining the established identity. Ratings, paid receipts and publicly observable outcomes have different *assumed* fabrication costs and reliability. This is not evidence that real-world verifiers can observe private calls correctly. Wallet counts do not establish independent people.

## Arithmetic and interpretation

Quint's Rust backend uses signed 64-bit integers. Values and probabilities use 800,800,000 scale units per abstract unit, with integer fixture probabilities. Intermediate products are bounded; discounted expectation uses quotient/remainder multiplication and outward floor/ceiling at each stage. Each computed payoff is an interval, not an unqualified point estimate. The interval encloses rounding of the finite model; it does not quantify uncertainty in the scenario assumptions. A probability-mass check runs on every action in every evaluated pair.

A profitable case requires its lower advantage bound to exceed 10^-8. An interval crossing that tolerance is counted separately as unresolved. Dominance requires one policy's upper bound to be no greater than another's lower bound in every objective, with a strict improvement in at least one. Overlaps are retained as unresolved candidates. Thus the retained set can be larger than the historical floating-point frontier; no tie is silently treated as a proven comparison. Best-action labels use the largest lower bound and may be ambiguous within rounding; the objective bounds use maxima over every action.

The six objectives minimize worst adaptive advantage, grid-established one-step deviation, grid-newcomer one-step deviation, ideal newcomer waiting rounds, shared-pool dilution and fresh-alias burst exposure. Waiting sums the geometric wait at each increasing exposure level. Dilution zero for the per-identity comparator does not mean no real-world crowd-out: this single-actor model does not simulate the full population scheduler.

`check.sh` runs 12 deterministic fixtures, including hand-computable one/two-round payoffs, all-policy eligibility/monotonicity, all-environment probability mass and alias retention. A deliberately false universal-deterrence assertion must fail with QNT508; a parser or runtime error does not count as its counterexample. Full results are pending until `results/full/run.json` and `conclusions.json` exist.

No finite grid establishes a universal incentive mechanism. The HTTP sandbox, secret handling, ERC-8004 feedback authenticity, client trust-root selection, external rewards and coalitions beyond the enumerated actions remain outside this strategic model. Structural execution-safety checks stay independent of reputation and financial backing in the scoped-endorsement model.

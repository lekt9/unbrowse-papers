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

`check.sh` runs 12 deterministic fixtures, including hand-computable one/two-round payoffs, all-policy eligibility/monotonicity, all-environment probability mass and alias retention. A deliberately false universal-deterrence assertion must fail with QNT508; a parser or runtime error does not count as its counterexample.

## Results

`results/full/` holds the completed run: Quint 0.33.1, Rust backend, 1,944 policies × 68 environments = 132,192 cases at horizon 32, in 2,184 s (36 min), exit code 0, every case `valid` (probability mass, destination range and payoff ordering). The model hash in `run.json` matches `strategic.qnt`.

| Measure | Quint result |
|---|---|
| Eligible policies | 918 |
| Policies deterring every included case | **0** |
| Interval-nondominated policies | 447 |
| Objective selections | 238, 1150, 22, 1370, 2 |

Quint's own objective selections, with utilities in abstract units (divide by Q = 800,800,000):

| Objective minimised | Policy | Worst advantage | Grid established / newcomer | Wait rounds | Pool dilution | Alias burst |
|---|---|---|---|---|---|---|
| Worst adaptive advantage | 238 | 0.186 | 0.115 / 0.010 | 1,073 | 0.615 | 0.006 |
| Established deviation | 1150 | 0.928 | 0.109 / 0.057 | 386 | 0.615 | 0.031 |
| Newcomer deviation | 22 | 0.779 | 0.117 / 0.006 | 1,000 | 0.615 | 0.006 |
| Ideal newcomer wait | 1370 | 30.316 | 1.707 / 1.876 | 6.7 | 0 | 1.0 |
| Shared-pool dilution | 2 | 5.031 | 0.253 / 0.362 | 100 | 0 | 0.16 |

The same qualitative conclusion as the earlier study holds under Quint: **no searched policy deters every included case.** The extreme that limits fresh-identity exposure (238) costs newcomers ~1,073 ideal rounds; the extreme that admits newcomers quickly (1370) gives up 30.3 units of worst-case advantage and full alias burst exposure. Held-out cases show the boundary: at policy 238 the initial best action is honest for newcomers and established actors in the intermediate, long-lived and private-intermediate environments, and `aliases16` / `exploit` in the low-cost exit case.

Two differences from the historical Python run must be stated. First, its frontier had 28 points; Quint's interval rule certifies dominance only when one policy's upper bound is at most another's lower bound, so 447 policies remain unresolvable at this rounding and are kept. Second, the objective selections differ (the Python picks included 502, 70, 1458, 434); those were floating-point selections and are not Quint results. The Python run's data remains in `../reputation-grid-2026-11-09/` for provenance only.

`results/full/MANIFEST.txt` records SHA-256 hashes of the 243 batch traces, their decoded rows and the two analysis files. The bulk intermediates were then deleted (about 96 MB); they are deterministic in the model's values and are regenerated by `dispatch.py`. ITF containers carry their own timestamps, so those file hashes are a provenance record, not a byte-reproducibility check; the values, not the container bytes, are what the run fixes.

No finite grid establishes a universal incentive mechanism. The HTTP sandbox, secret handling, ERC-8004 feedback authenticity, client trust-root selection, external rewards and coalitions beyond the enumerated actions remain outside this strategic model. Structural execution-safety checks stay independent of reputation and financial backing in the scoped-endorsement model.

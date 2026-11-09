# What the strategic grid found

Graph evidence: `research.reputation-grid`, proposed in graph PR 6. Data and source are in papers PR 104.

The corrected run evaluated 1,944 policies across 68 hypothetical environments: 132,192 pairs. It excluded 1,026
policies for allegation-based exclusion or for reducing exposure as evidence accumulated. Of the 918 eligible
policies, none deterred all modelled strategic deviations. Twenty-eight nondominated objective vectors represent
95 policies. Nine code checks passed. The raw compressed table retains all evaluated pairs, including rejected
policies; the summary pins the model hash. The run completed in 123 seconds with exit code 0.

## Trade-offs

| Objective extreme | Policy id | Worst adaptive advantage | Ideal newcomer wait | Fresh-alias burst exposure |
|---|---:|---:|---:|---:|
| Lowest worst adaptive advantage | 502 | 0.186 | 1,202 abstract rounds | 0.00615 of budget |
| Lowest established one-step deviation on the Cartesian grid | 1150 | 0.928 | 386 abstract rounds | 0.0308 of budget |
| Fastest ideal newcomer progression | 1458 | 30.316 | 6.67 abstract rounds | 1.0 of budget |

Utility is dimensionless and cannot be converted to dollars, UNB, adoption or market returns. Ideal waiting times
assume perfect observation at each opportunity and no alias dilution. They are model allocation rounds, not days
or individual user calls. Policy ids identify output rows, not proposed production settings. These extrema are
nondominated in this model, not best designs in the real world.

Policy 502 combines observed outcomes, a shared fresh-identity budget, a small initial allowance and limited
established exposure. Its worst case is zero detection. Its adaptive policy gains over always-honest work in 49
of 68 scenarios. On the intermediate and long-lived held-out cases, its initial best action is honest for both
new and established identities; its cumulative finite-horizon advantage remains positive because it can change
behaviour later. In the low-cost exit case, its initial best actions are disposable aliases for a newcomer and
exploitation for an established actor.

The public-outcome assumption matters. In the model, observed-outcome evidence is harder to fabricate by definition.
A result favouring that family does not establish a public verifier for authenticated HTTP requests. In the
private-unverifiable scenario, credibility depends on potentially corrupted observers again.

Shared exploration budgets bound a disposable identity batch's exposure. They do not establish who is independent:
with ten honest newcomers and sixteen aliases, the equal-share pool gives aliases sixteen of twenty-six shares.
The shared-pool dilution metric does not describe all crowd-out in a real network. The individual-allowance
comparator has no shared pool to dilute, but can grant much more aggregate opportunity to aliases; its zero
shared-pool metric is not proof of fair scheduling.

Cool-down penalties can reduce the appeal of some established-identity attacks. They cannot force an attacker to
use its established identity. The adversary can preserve that identity and operate fresh aliases, or abandon its
future business. A longer cooldown therefore cannot itself guarantee deterrence.

## What can be concluded

Within the tested families and assumptions, no parameter combination solves all included cases. Restricting
exposure can reduce modelled losses but trades against newcomer opportunity. Allegation-based exclusions and
non-monotone exposure are excluded as policy failures, rather than traded for a better average.

This is not an impossibility proof for all mechanisms. The search excludes denying everyone, new forfeitable
bonds and changes to token supply or fees. It assumes free key creation, a finite known horizon, a bounded alias
batch and stylized observation/fabrication probabilities. The finite horizon can produce end-game exploitation.
The four held-out cases check sensitivity at selected extrema; they are not empirical validation.

Detection, observation accuracy, reviewer independence, corruption, costs, gains and future participation are
MISSING. Reviewer selection and coalition formation are not endogenous. This grid cannot establish a trustworthy
reviewer institution or decide what real-world sanctions would be legitimate. It models neither the bonding curve
nor production contracts, request authorization or malware containment.

No production policy is selected. The evidence supports keeping action/custody boundaries independent of reputation
and investigating bounded exposure, real observation and newcomer opportunities together. The next useful inputs
are measured detection/false-alarm rates and actual participant costs, plus an endogenous reviewer/coalition model.
Adding more numerical points to this same uncalibrated grid would not resolve those missing mechanisms.

## Validation corrections

The initial run used a fixed initial allowance to approximate newcomer waiting and admitted settings in which a
higher evidence level reduced exposure. Before using the output, the implementation replaced waiting with the
sum of geometric waiting times as exposure rises and excluded non-monotone settings. Objective extrema now come
from the nondominated set. The corrected source hash in summary.json identifies the run reported here.

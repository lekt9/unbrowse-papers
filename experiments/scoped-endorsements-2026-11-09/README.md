# Scoped endorsement candidate

This experiment implements the candidate in graph nodes `reputation.scoped-endorsement` and
`quint.scoped-endorsement`, authorised by `decide.scoped-endorsement-trial`. The nodes are proposed in
[graph PR 6](https://github.com/unbrowse-ai/unbrowse-graph/pull/6). This extends the research in papers PR 104;
it does not replace `rank.score`, change token numbers or introduce slashing.

`endorsements.qnt` models four wallets, two clients, two immutable route versions and four evidence roles. A
client explicitly chooses an initial reviewer identity and ownership era. Reviewer budgets limit influence;
feedback does not recursively enrol other reviewers. Repeated identical feedback counts once. Ownership changes
invalidate inherited trust and endorsements for current decisions while retaining attributable historical records.

Stake units are abstract committed backing. They are not prices or executable curve liquidation quotes. The
liquidity model in the neighbouring rank comparison remains a separate experiment. The model includes withdrawal
and balances so a warning cannot move principal. It does not implement payouts or change `coin.holders-share`.
Fixture constants and one abstract withdrawal tick bound the test domain; none is a proposed protocol parameter.

Fourteen deterministic scenarios pass. They cover positive influence, repeat feedback, role and version scope,
new owners of endorsers and reviewers, review rings outside selected sources, retaining evidence through an
ordinary site break, free cached-call observations, a selected reviewer backing a broken route, allowed and
rejected requests, advisory warnings, independent client decisions, coin recipients and principal preservation.

The eight simulation invariants check conservation, nonnegative balances, safety independent of rank, resistance
to untrusted-warning deranking, current-era endorsement requirements, bounded reviewer budgets, influence bounded
by committed backing and exclusion after a client's own failure observation.

Two deliberately weakened variants must fail targeted assertions:

- `unsafe_rank_override` lets positive influence override action authorization.
- `unsafe_warning_ban` lets an untrusted warning remove a route from a client's choices.

`run.sh` requires assertion error QNT508 from these variants; a parse error or a successful test does not count as
attack detection. These tests show that the model can distinguish the intended policies from weakened ones.
They do not validate the production implementation of those policies.

Run with Node on PATH and Quint 0.33.1:

```sh
QUINT=/path/to/quint ./run.sh > results.log 2>&1
```

The full check completed with exit code 0: 10,000 sequences of up to 40 steps for each requested seed (`0x1`
and `0x2`), with no violation of the eight candidate invariants. The runs took 257 and 267 seconds. All fourteen
deterministic scenarios passed, and both weakened variants failed with QNT508 as expected. `results.log`,
`unsafe-rank.log` and `unsafe-warning.log` retain the output. `results.json` pins the tested model bytes and bounds.

## What this does not establish

A selected reviewer can lie. The deterministic broken-route case intentionally preserves this limitation.
Reviewer selection, detection of common control, reviewer collusion, newcomer discovery, recovery after mistakes,
and quantitative reputation calibration remain open. A finite source budget also means a source can dilute its
existing endorsements by recommending more identities; the model does not claim fairness under this policy.

The model assumes authentic authorship and correct direct client observations. Its boolean safety predicates
stand for real content, hash, destination and authorization checks; no parser, HTTP runner, wallet signature,
ERC-8004 deployment or sandbox has been verified here. Revoking feedback assumes authority of its writer;
withdrawing assumes authority of the wallet owner. A browser or service exploit sits outside the model.

A pass is bounded evidence about this candidate. It does not establish malware immunity, independent humans,
economic incentive compatibility, Solidity conformance or a production-ready ranking design. The Studio MCP
project currently maps verification scripts; these candidate checks use the Quint CLI directly. Desktop changes
remain in the original core worktree.

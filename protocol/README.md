# Protocol specification

The normative rules of the Unbrowse network, and every protocol number, in one place.

- `params.toml`: every parameter, once, with unit, status (constant, launch, proposed, open, client), date, the decision it came from, and the Lean names and calculator keys that use it.
- `spec/*.md`: the rules. They never state a number; they name a parameter as `{{key}}`, `{{key:n}}` (bare number) or `{{key:pct}}` (percentage).
- `graph.lock`: the dependency graph's hashes as last reviewed (below). Written by `tools/protocol.py graph`, never by hand.
- `build/`: generated. `spec.md` with every number filled in, `spec.html`, `spec.pdf`, and `graph.md`, each rule with what it uses and what uses it.

## Commands

```
python3 -I tools/protocol.py check              # rules and parameters agree; prints PROTOCOL_CHECK_PASSED
uv run tools/protocol.py build                   # protocol/build/spec.md and spec.html
cd src && node render.mjs <abs protocol/build/spec.html> <abs protocol/build/spec.pdf> "Protocol Specification"
python3 -I tools/protocol.py fill IN OUT         # fill placeholders in any other document
```

`check` fails on:
- a placeholder naming no parameter, or a parameter the rules never name;
- a bare number in rule text;
- a Lean name that `formal/` does not define;
- a calculator default that disagrees, unless the parameter's `calc_note` says why. Those print as KNOWN DRIFT.

## Changing a rule or a number

1. Change `params.toml` (a number) or `spec/*.md` (a rule), citing the decision.
2. Run `check`, then `build`.
3. Documents that use placeholders pick up the new number when they are rebuilt. The papers in `papers/` fill their numbers from `params.toml` and pick up a change when rebuilt. Whitepaper Draft 63 and economy Draft 50 are frozen history in `archive/`.

## The dependency graph

Every rule (`**R2.3**`), parameter, Lean name the spec, papers or `params.toml` name, and section of `papers/*.md` is a node. A node uses what its text cites: a rule id (a range like R6.24–R6.29 names each rule in it), a `{{param}}`, a Lean name. A Lean name uses the parameters whose `lean` field lists it. A line `Assumes: R5.17, R3.12` under a rule or paper section adds a second kind of edge, for a dependency the text doesn't cite.

Each node's hash covers its own text and the hashes of what it relies on, as in a Merkle tree, so a change re-hashes everything downstream. Rules that cite each other form cycles; each cycle is hashed as one unit, so a change to any member flags them all. `graph.lock` records each node's dependency hashes as last reviewed, and a node whose dependencies' hashes moved is stale. Staleness asks for a review; it never edits text.

```
python3 -I tools/protocol.py graph dependents R6.27    # what a change to R6.27 touches
python3 -I tools/protocol.py graph stale               # after an edit: each node to review, and the edit upstream that moved it
python3 -I tools/protocol.py graph review R6.27 'R7.*' # after reading them: record them as reviewed
python3 -I tools/protocol.py graph md                  # rebuild protocol/build/graph.md
```

A reviewed node's own hash doesn't change, so its dependents stay stale until each is reviewed too. `check` lists stale nodes as warnings; `check --strict-graph` fails on them.

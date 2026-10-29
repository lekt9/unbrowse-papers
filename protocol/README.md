# Protocol specification

The normative rules of the Unbrowse network, and every protocol number, in one place.

- `params.toml`: every parameter, once, with unit, status (constant, launch, proposed, open, client), date, the decision it came from, and the Lean names and calculator keys that use it.
- `spec/*.md`: the rules. They never state a number; they name a parameter as `{{key}}`, `{{key:n}}` (bare number) or `{{key:pct}}` (percentage).
- `build/`: generated. `spec.md` with every number filled in, `spec.html`, `spec.pdf`.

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

# Decisions

Each decision from 93 on gets one file here, `NNNN-slug.md`, such as `0093-one-price-floor.md`. Number them in order and don't renumber.

`notes/unb-spec.md` holds §1 to §92. It is frozen history: read it, never edit it.

The rule or parameter itself goes in `protocol/` in the same PR (AGENTS.md, "Same-pass rules"). The record says why, in about 5 to 15 lines:

```markdown
# NNNN. Short title

- **Date:** 2026-11-05.
- **Owner:** "the owner's words, quoted", Lewis, 5 November 2026.
- **Rules:** R4.33 changed; R3.31 deleted.
- **Params:** `fees.smallest_unit` now floors every counting line; `refund.*` removed.
- **Kind:** contract, or client.
- **Why a peer follows it:** what a peer gains by running it, or why the contract enforces it.
- **Mixed versions:** what happens while some peers still run the old rule, and why the network stays safe.
- **PR:** lekt9/unbrowse-papers#NN.
```

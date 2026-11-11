# The free-failure cap under route coins (11 November 2026)

**Question.** `open.fail-keep-body`: a payer's own client marks a fetch passed or failed, nothing checks it
(`fraud.none`), and the body is cached for good (`assume.pay-once`). Does the free-failure cap (R4.20, R4.25) bound a
payer that marks working fetches failed and keeps them? This replaces calculator questions S5 and E4, which asked it of
the retired refund right and were never re-run on route coins.

**Rules compared.**

| rule | a failed line is free while |
|---|---|
| `lines` (R4.20 as adopted) | `f ≤ ρ·max(n, N)` in lines; `n` counts every passed line that paid its listed price, including a payer's own entry listed at USDC's smallest unit (R3.30, R4.33) |
| `usd-others` (proposed, `refund.usd-others` in unbrowse-graph) | `f ≤ ρ·N` in lines (the fresh-payer floor, unchanged), or the USDC of failed lines is at most `ρ` times the USDC paid on passed lines whose entry another identity listed and served (the identity test of `coin.check`) |

**Inputs.** `ρ`, `N`, the fee split and the smallest unit come from `protocol/params.toml`. Gas per write, lines per
claim and the cost of registering an identity come from `calc/params.toml` (documented, not re-measured). Route prices
are model inputs: no price is set by the protocol (R3.30). Honest payers' prices are lognormal around $0.01 with
sigma 1.5, an assumption (UNMEASURED).

**Results** (`tables.md`; an attacker wants 1,000 working routes others listed):

| strategy | `lines` | `usd-others` |
|---|---|---|
| shade: one identity, no padding | 20% avoided | 20% |
| self-pad: one identity pays its own dust entry | ~100% | 20% (self-paid lines don't count) |
| pad-3p: a second wallet's dust entry on someone else's domain | ~100% | 20% (padding a dollar leaks 35¢; four padded dollars per free dollar loses money) |
| pad-own: a second wallet's entry on a domain the attacker controls | ~100% | **80%**, with $3.78 locked per $1 taken while its own claims and escrow vest |
| sybil: fresh wallets, five free failures each | 52% at $0.01, 95% at $0.10, 99.5% at $1 | the same (the floor is unchanged) |
| mixed prices: pay cheap routes, fail dear ones | 99.6% | 19.9% |

Honest payers pay for more of their own failures under `usd-others` when prices are spread out, because one dear
failure uses more headroom: with 200 routes in the window and 10% of them breaking, 8.1% of their failure USDC is
charged against 0.8% under `lines`; with 50 routes, 3.9% against 1.8%.

**What it shows.**
1. The adopted cap does not bound fail-and-keep. It counts lines, so any passed line at the smallest unit buys a free
   failure of any price.
2. Counting USDC paid to other identities closes one-identity padding, dust padding and the mixed-price play: the
   attacker is back to `ρ/(1+ρ)` = 20%.
3. Two holes stay open under both rules: a second wallet padding on its own domain (only the burn leaves, so it keeps
   `1 − burn/ρ` = 80%), and fresh wallets spending the floor (five free failures of any price per wallet).

**Run.** `python3 -I sim/fail-cap-2026-11-11/run.py` (prints `FAILCAP_SIM_DONE`); tests through
`python3 -I sim/test_sims.py`. The Quint model of the same rules is `experiments/quint-failcap-2026-11-11/`.

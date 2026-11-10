# The route-coin release candidate, and five rank forms compared

Research for Lewis's requests of 10 November 2026 ("compare and see which is better calculate new quint too and propose
design", then "thats fine lets quint it"). No graph node is changed by this folder.

- `coins.qnt` is the route-coin spec of core PR 540 with the fixes and the rank of 10 November: the release candidate.
  It is a copy; the maintained file is `unbrowse-settlement/spec/coins/coins.qnt` in unbrowse-core, whose README lists
  what changed. It keeps the adopted fee split (55/30/5/5/5), not this branch's proposed 65/30/5.
- `candidates.qnt` scores the same worlds under five rank forms.
- `report.candidates_net.txt` and `report.candidates_small.txt` hold every number below, for a network of 1,000 other
  entries and wallets and for one of 10.
- `check.sh` type-checks both files and runs the 21 spec scenarios and the 8 comparison tests. `../run-quint.sh` calls
  it. The spec's sampled invariants run from its own `check.sh` in unbrowse-core.

## The five forms

| Form | What it is |
|---|---|
| `nov9` | `rank.score` as chosen on 9 Nov: `√(Q·M) · p/(p + m_p)`, with `Q` the concentration term, `M` on circulating supply, `m_p` the mean over the route's own entries and `m` a plain mean |
| `rc` | the same with network-wide volume-weighted medians for `m` and `m_p` |
| `conservative` | graph PR 6's collateral-only candidate: each identity's own last-out value, weighted by `w/(w + m)`. No market cap, no payouts |
| `proposed` | `V · Σ_i (n_i/N) · w_i/(w_i + m) · fresh`: linear in stake, faded over 72 hours since the entry's last passed, counted line. No market cap |
| `withCap` | **the rank the release candidate carries**: `√(Q · M)`, `Q = V · Σ_i (n_i/N) · w_i/(w_i + m)`, `M` the fixed supply at the time-weighted price. No payout factor, no clock |

## What each does, in a network of 1,000

Changes are against the same form's own score before the event; scores of different forms aren't comparable.

| Event | `nov9` | `rc` | `conservative` | `proposed` | `withCap` |
|---|---|---|---|---|---|
| A working route, nobody pays for 72 hours | 0 | 0 | unchanged | 0 | unchanged |
| A broken route, nobody sells or calls for 72 hours | 0 | 0 | unchanged | 0 | unchanged |
| A broken route, one holder's call fails | −58% | −58% | −88% | −70% | −45% |
| A broken route, its main holder unstakes and sells | −91% | −92% | −88% | −94% | −70% |
| the same, 72 hours later | 0 | 0 | −88% | 0 | −84% |
| A rival pays 900 wash lines on a near copy | **−99.9%** | 0 | 0 | 0 | 0 |
| The copy's own rank from those 900 lines | +109% | +141% | +50% | +50% | +22% |
| An unstaked buy of 3,000, held 72 hours | +68% | +51% | 0 | 0 | +47% |
| One stake split across two paid identities | +36% | +37% | −37% | −6% | −3% |
| A holder with no weight stakes its coins | +22% | +22% | 0 | +49% | +22% |

In a network of 10 the same wash lowers the rival by more than 99% under all five: the washer's paid record moves
`m`, which every form reads. Lewis accepted this for small networks on 10 Nov ("small network is fine").

## Why `withCap`

- **The payout factor is gone.** It zeroed a working route nobody new paid, let wash payments lift a copy 141%, and
  under `nov9` let a rival's wash take a route to nothing.
- **`Q` is linear**, so a split stake can't score more, and one holder scores as two with the same capital.
- **The market cap stays**, on Lewis's word that it shows whether a route is still preferred and alive: a broken
  route falls 70% as its main holder sells and 84% once the price average follows.
- **There is no clock.** A holder of a dead route is paid nothing to stay, and a holder's own failed call already
  stops its stake counting (`rank.counted-stake`).

What it accepts:

- **Money held in the coin lifts rank, staked or not** (+47% for a buy that nearly doubles the coin's money, while it
  is held and for the averaging window after). `pump.qnt` on this branch has that pump losing money.
- **A broken route keeps its rank while every holder sits still.**
- **Paid volume buys weight** (+22%), up to the collateral and no further.

Not modelled here: the pick, a lister that serves good bytes only to its own wallets, and the 65/30/5 split. The
random runs cover the spec's invariants under `withCap`; the other four forms have only the fixed scenarios.

## Run it

```sh
sh experiments/quint-coins-rc-2026-11-10/check.sh
echo report | quint -r experiments/quint-coins-rc-2026-11-10/candidates.qnt::candidates_net
```

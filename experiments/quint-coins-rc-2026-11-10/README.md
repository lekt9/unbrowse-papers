# The route-coin release candidate, and four rank forms compared

Research for Lewis's request of 10 November 2026: "compare and see which is better calculate new quint too and propose
design". Nothing here is adopted or chosen. No graph node is changed by this folder.

- `coins.qnt` is the route-coin spec of core PR 540 with the fixes of 10 November: the release candidate. It is a copy;
  the maintained file is `unbrowse-settlement/spec/coins/coins.qnt` in unbrowse-core, and its README there lists the
  fixes. It keeps the adopted fee split (55/30/5/5/5), not this branch's proposed 65/30/5.
- `candidates.qnt` scores the same worlds under four rank forms.
- `report.candidates_net.txt` and `report.candidates_small.txt` hold every number below, for a network of 1,000 other
  entries and wallets and for one of 10.
- `check.sh` type-checks both files and runs the 21 spec scenarios and the 7 comparison tests. `../run-quint.sh` calls
  it.

## The four forms

| Form | What it is |
|---|---|
| `nov9` | `rank.score` as chosen on 9 Nov: `√(Q·M) · p/(p + m_p)`, `m_p` the mean over the route's own entries, `m` a plain mean |
| `rc` | the release candidate: the same form with network-wide volume-weighted medians for `m` and `m_p`, and a bounty's spend counted as use |
| `conservative` | graph PR 6's collateral-only candidate: each identity's own last-out value, weighted by `w/(w + m)`. No market cap, no payouts |
| `proposed` | `S = V · Σ_i (n_i/N) · w_i/(w_i + m) · fresh`: one last-out value `V` for all counted stake, shared pro rata, weighted by identity, and faded evenly to nothing over the 72-hour window since the entry's last passed, counted line |

## What each does, in a network of 1,000

Changes are against the same form's own score before the event; scores of different forms aren't comparable.

| Event | `nov9` | `rc` | `conservative` | `proposed` |
|---|---|---|---|---|
| A working route, nobody pays for 72 hours | 0 | 0 | unchanged | 0 |
| then one paid call | back | back | unchanged | back |
| A broken route, nobody sells or calls for 72 hours | 0 | 0 | **unchanged** | 0 |
| A broken route, one holder's call fails | −58% | −58% | −88% | −70% |
| A rival pays 900 wash lines on a near copy | **−99.9%** | 0 | 0 | 0 |
| The copy's own rank from those 900 lines | +109% | +141% | +50% | +50% |
| An unstaked buy of 3,000, held 72 hours | +68% | +51% | 0 | 0 |
| One stake split across two paid identities | +36% | +37% | −37% | −6% |
| A holder with no weight stakes its coins | +22% | +22% | 0 | +50% |

In a network of 10 the same wash lowers the rival by more than 99% under all four: the washer's paid record moves
`m`, which every form reads. Lewis accepted this for small networks on 10 Nov ("small network is fine").

## Which is better

- **`nov9` loses to `rc` everywhere.** `rc` is the same form with the wash against a rival closed.
- **`rc` still pays for three things a route's backers didn't do**: paid volume lifts a copy 141%, an unstaked buy
  lifts rank 51% while it is held, and a stake split across two paid identities scores 37% more.
- **`conservative` closes those three and opens one**: a broken route whose holders neither sell nor call keeps its
  whole rank for good. It also scores a stake 37% lower for being held by two identities, so it favours one large
  holder over broad backing.
- **`proposed` closes all four.** The pump and the payout factor are gone because it reads neither. Splitting can't
  raise it, because a split stake scores the average of the two weights (−6% here, the second identity's weight being
  lower). A broken route is gone within the window whoever holds it.

What `proposed` still does:

- **Paid volume buys weight** (+50%), up to the collateral and no further, as in every form that reads `w`.
- **A quiet working route fades to nothing in 72 hours**, as under `rc`. Any one passed, counted line restores it in
  full, whatever it paid: a new payer, a staker's own call, or the call a keeper makes before confirming a bounty.
- **A weightless holder who stakes lifts the route** (+50% here). Its coins stop counting as coins that would sell
  first (`rank.last-out`), so the weighted stake is valued higher up the curve. The score stays under the collateral.

## The proposal

Rank by `S = V · Σ_i (n_i/N) · w_i/(w_i + m) · fresh`, and keep the rest of the release candidate: the volume-weighted
median for `m`, a bounty's shares by USDC with the 15.5% cap, the locked launch coins, and a bounty's spend dated at
the entry's last passed call.

It needs three decisions from Lewis, because each reverses something he chose:

1. **The market cap leaves the rank.** `rank.score` has it on his word of 9 Nov ("rank weight + market cap and
   collaterized stake"). This branch's `pump.qnt` shows a pump never pays under it on the fixed supply; here it still
   lifts rank 51% for as long as the capital is held, and the proposal has no such term to lift.
2. **`rank.paid-scale` and the concentration term of `rank.identity-term` go.** The fade replaces the first: it reads
   that the route was used, not how much it paid. The second is what scores a split stake 37% higher.
3. **The fade is a clock on the rank.** On 6 Nov he removed the check window and the re-check from earning
   (`coin.check`, `decide.coins-keep-91`). This one touches only the rank, a client rule, and any paid line resets it.
   Without it the choice is `conservative`'s: a broken route keeps its rank until its holders sell or call.

Not modelled here: the pick, a lister that serves good bytes only to its own wallets, the 65/30/5 split, and the fixed
supply this branch proposes for the market cap. The random runs cover the spec's invariants, not the three other
forms; their evidence is the fixed scenarios.

## Run it

```sh
sh experiments/quint-coins-rc-2026-11-10/check.sh
echo report | quint -r experiments/quint-coins-rc-2026-11-10/candidates.qnt::candidates_net
```

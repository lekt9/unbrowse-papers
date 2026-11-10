# The model, one page

> **This page predates Lewis's decisions of 10 November 2026.** It pays the route's part of a fee to stakers in USDC and
> feeds payouts into the rank. The design he then chose has the first fetch buy the coin and stake it for the payer,
> ranks by `√(Q · M)` with no payout factor and no identity weight, makes a bounty a limit order and lets stakers choose
> their exit delay. Its model and numbers are in [`../quint-coins-rc-2026-11-10/README.md`](../quint-coins-rc-2026-11-10/README.md);
> the figures below have not been rerun on it.

Every number here comes from a Quint model in this folder, read from its committed `report.*.itf.json` trace by `check.sh`. Nothing is estimated except where marked.

## 1. How a call becomes money

```mermaid
flowchart LR
  A[agent needs a site] --> B{route?}
  B -- no --> W[walk the page<br/>one browse]
  W --> P[pledge the site's bounty]
  B -- yes --> C[pick by rank]
  C --> D[pay the fee once]
  D --> E[call runs<br/>pass or fail]
  E -- fail --> X[nothing paid<br/>within the free-failure cap]
  E -- pass --> F[split the fee]
  F --> G[the route 65%]
  F --> I[website 30%]
  F --> K[burn 5%]
  G --> L[pro rata to stake]
  L --> M[payout]
  M --> N[rank]
  N --> C
```

### Where a fee goes

A claimed detail line of one cent (10,000 µUSDC), by the rule that pays it:

| Rule | Recipient | Share | On a cent |
|---|---|---|---|
| R4.1 | the route's part | 65% | 6,500 |
| R4.1 | website's escrow | 30% | 3,000 |
| R4.1 | burn | 5% | 500 |
| | **total** | **100%** | **10,000** |
| | the node that served the line | 0% | 0 |
| | platform | 0% | 0 |

`coin.split` gives the route's whole part to its staked holders, and nothing else takes a cut of it:

| `coin.split` on the 6,500 | Share of that part | On a cent |
|---|---|---|
| staked, checked holders, pro rata to stake | **100%** | **6,500** |
| listing, or being the credited contributor | 0% | 0 |
| platform | 0% | 0 |

So by recipient, the whole fee is **65% stakers · 30% website · 5% burn**, and nothing else. A wallet that holds a coin without staking earns nothing, a lister that stakes nothing earns nothing for listing, the node that served the line is paid nothing for serving, and the platform takes nothing from use. The stakers' 6,500 is one shared pool divided by stake, not by supply.

The loop closes: a payout raises rank, rank wins the next pick, the pick pays again. Two things break the loop, and both are the design working — a route that stops passing earns nothing, and an agent that has paid runs its copy free, so it never pays that route twice.

## 2. The coin's life

```mermaid
flowchart TD
  L[listing: a route body, hashed] --> C[coin launched per entry<br/>curve opens at P0]
  C --> B[agents buy a licence<br/>one coin each]
  B --> U[price rises with the curve]
  U --> R[market cap lifts rank]
  R --> P[picks arrive]
  P --> Y[fees pay stakers]
  Y --> U
  C --> S[stake for rank]
  S --> R
  U --> V{site changes?}
  V -- no --> P
  V -- yes --> N[new body = new entry = new coin<br/>old coin keeps trading, earns nothing]
```

Per entry means a version change is a new coin. A version lasts until the site changes, so `P → Y → U` runs indefinitely while the site holds still.

## 3. What the models say

| Question | Model | Result |
|---|---|---|
| Does capturing a route pay? | `loop`, `hold` | $104.08 to buy 51%, $103.04 back; income $0.013 |
| When does holding pay? | `hold` | Only below a **$0.114 a UNB** crossover; margin, not site size, decides |
| Where do payers come from? | `demand` | A route is worth $0.0325 an epoch against $0.0285 of capital at $0.10 |
| Is a rival needed? | `compete` | No boundary to wait for; a rival takes only future payers |
| A licence instead of a fee? | `licence` | $0.0104 a licence at the fixture — about one fee |
| At scale? | `scale` | 100M agents: **$1.5M** of licences, 200M coins of supply, majority +$489,600 |
| If listers undercut? | `bertrand` | Floor in 9,999 rounds; coin **$780 → $0.078** |
| If the pick never reads price? | `rankpick` | Price bounded by browsing at $0.126: **12.6×** the revenue |
| If a client shows the price? | `defect` | Users save $125.99 an epoch; 90% move in **45 epochs**; floor in 1,260 |
| Can a majority split itself? | `supply` | 51% needs **7** paid identities, 20% needs **27**; linear is recommended |
| Should details need the coin? | `expose` | A look is $0.0003; every gate collects $0.0204 and buys 0 epochs of opacity |
| Can a pump buy rank? | `pump` | 11.2% of rank at best, and **−$0.24** net: never pays inside the window |

## 4. What is secure, and what it cost to learn

```mermaid
flowchart LR
  subgraph design [design guarantees]
    H1[body hash-checked<br/>cannot be forged]
    H2[failed call unpaid]
    H3[no bond to serve<br/>serving cannot alter bytes]
    H4[credential refused<br/>before publish]
    H5[body is data, not code]
    H6[stake cannot be confiscated]
  end
  subgraph audit [audit of the executor]
    A1[U1 session value in any slot<br/>FIXED core#541]
    A2[U2 served body could upload<br/>FIXED core#541]
    A3[U3 GET hid a write<br/>FIXED, narrowed]
    A4[U7 reason bound<br/>already fixed]
  end
  subgraph open [still open]
    O1[no deterrent: nothing can be taken]
    O2[cold start: new route ranks 0<br/>until someone pays]
    O3[fee revenue depends on<br/>price staying invisible]
    O4[settlement path unaudited]
  end
  design --> audit --> open
```

## 5. The assumptions the numbers rest on

| Assumption | Where | If it fails |
|---|---|---|
| New payers keep arriving | `assume.demand-continues` | a route decays to zero rank, as intended for a dead site |
| A version lasts until the site changes | `demand`, `compete` | more churn means more new coins and less income per coin |
| Per entry: a new body is a new coin | `coin.per-entry` | keying by site would strand fewer holders and change every licence number |
| Browsing costs about $0.126 a call | `rankpick`, `bertrand` | the fee ceiling moves with it, and 12.6× becomes 1.26× or 126× |
| Capital wants 10% a year | `hold`, `licence` | every coin value is annual income ÷ this rate |
| Opening price 0.1 UNB, UNB at $0.10 | `economics` | all dollar figures scale with the price of UNB |

## 6. Gating exposure on the coin

`expose` weighs three clients: the one as it stands, one that hides the index and the fee behind a coin, and one that hides only the fee.

| | As it stands | Index and fee gated |
|---|---|---|
| One look | — | **$0.0003** |
| Transactions to weigh 100 routes | 1 | **100** |
| Routes readable before paying | 100 | **0** |
| New routes with evidence | 92 | **0** |
| Collected per user | $0.0204 | **$0.0204** |
| Epochs a hidden fee stays hidden | 0 | **0** |

A look behind a gate is a coin bought and sold again, so the gate is priced at 1/33 of a fee: no paywall, a hurdle. It collects nothing more, because every gate binds on the first delivery of a body and nothing after it is chargeable. It protects nothing more, because a hidden fee is shown to the first payer, and the body is already gated by the version's coin. And it falls on the routes with no history, since those are the ones whose only asset is the evidence it removes. **The gate to keep is the version gate.**

## 7. Pumping the coin to be ranked higher

`pump`: buy 20% of a route's supply ($25.25), hold, sell, and let the price fall.

| | value |
|---|---|
| rank lift, on the fixed supply (`rank.score`) | 11.2% after the 72-epoch average |
| fees the lift wins in 30 epochs | $0.0054 |
| round trip, paid at once | −$0.50 |
| net at 30 epochs / at the full window | **−$0.40 / −$0.24** |
| first epoch it pays | **never** |

Rank reads the coin's fixed supply times its averaged price, so a buy does lift the market cap; the 72-epoch average then delivers the lift at a seventy-second an epoch, which is why the fees it wins never cover the round trip. Read on circulating supply the term would be curve-invariant and would fall as the coin is staked, which is why `rank.score` fixes the supply. `window` then prices the averaging window itself, holding the pumper's horizon at 72 epochs for all four:

| window | a real rise waits | the pump's best exit | first epoch it pays |
|---|---|---|---|
| 1 (spot) | 1 epoch | −$0.21 | never |
| 7 | 7 | −$0.21 | never |
| 30 | 30 | −$0.22 | never |
| 72 (today) | 72 | −$0.24 | never |

No window makes a pump pay, and the shorter the average the better the pumper does, because it collects the lift sooner: so on this term the average costs its own length in lag and buys no safety. Even at spot the trade needs **524 epochs** to recover its round trip. What a pump does move is the licence buyers' money: they overpay $0.15 for their coins while the pump wins $0.0054 of fees. It is a small transfer from users and a loss to the pumper.

## 8. The one-line shape

A route coin is a **licence and a bond-like asset**: it is priced by the curve, earns the stakers' part of what payers pay, pro rata to stake, and ranks by collateral, market cap and recent payouts. Capture doesn't pay, holding pays only while UNB is cheap, and the only durable revenue is the licence, because a fee falls to the floor as soon as any client shows the price before the pick.

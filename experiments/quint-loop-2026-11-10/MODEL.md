# The model, one page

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
  F --> G[holders 30.25%]
  F --> H[lister 19.25%]
  F --> I[website 30%]
  F --> J[server 5%]
  F --> K[platform 10.5%<br/>burn 5%]
  G --> L[holders' part × staked share]
  L --> M[payout]
  M --> N[rank]
  N --> C
```

The loop closes: a payout raises rank, rank wins the next pick, the pick pays again. Two things break the loop, and both are the design working — a route that stops passing earns nothing, and an agent that has paid runs its copy free, so it never pays that route twice.

## 2. The coin's life

```mermaid
flowchart TD
  L[listing: a route body, hashed] --> C[coin launched per entry<br/>curve opens at P0]
  C --> B[agents buy a licence<br/>one coin each]
  B --> U[price rises with the curve]
  U --> R[market cap lifts rank]
  R --> P[picks arrive]
  P --> Y[fees pay holders]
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
| Does capturing a route pay? | `loop`, `hold` | $104.08 to buy 51%, $103.04 back; income $0.0031 |
| When does holding pay? | `hold` | Only below a **$0.028 a UNB** crossover; margin, not site size, decides |
| Where do payers come from? | `demand` | A payer is worth $0.0077 an epoch against $0.0285 of capital at $0.10 |
| Is a rival needed? | `compete` | No boundary to wait for; a rival takes only future payers |
| A licence instead of a fee? | `licence` | $0.0104 a licence at the fixture — about one fee |
| At scale? | `scale` | 100M agents: **$1.5M** of licences, 200M coins of supply, majority +$489,600 |
| If listers undercut? | `bertrand` | Floor in 9,999 rounds; coin **$363 → $0.036** |
| If the pick never reads price? | `rankpick` | Price bounded by browsing at $0.126: **12.6×** the revenue |
| If a client shows the price? | `defect` | Users save $125.99 an epoch; 90% move in **45 epochs**; floor in 1,260 |
| Can a majority split itself? | `supply` | 51% needs **7** paid identities, 20% needs **27**; linear is recommended |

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

## 6. The one-line shape

A route coin is a **licence and a bond-like asset**: it is priced by the curve, earns the holders' part of what payers pay, and ranks by collateral, market cap and recent payouts. Capture doesn't pay, holding pays only while UNB is cheap, and the only durable revenue is the licence, because a fee falls to the floor as soon as any client shows the price before the pick.

# How the chain and the nodes work together

Unbrowse has three layers. **Your node** runs on your machine: it learns routes, keeps your logins, and calls sites for your agent. **The peer network** connects nodes: they find each other's routes and fetch the recipes. **The chain** (Arc) is where money moves: deposits, payments, route coins, stakes and bounties.

Anything that happens often or needs private data stays off the chain. Anything that moves money, or that a cheating peer could gain by breaking, is on the chain.

## The pieces

```mermaid
flowchart TB
  subgraph YOU["Your machine"]
    direction TB
    AG["Your agent"]
    N["Your node<br/>learns routes · holds your logins<br/>signs listings and vouchers"]
    AG <--> N
  end

  subgraph P2P["Peer network (off chain)"]
    direction TB
    DHT["Hash table keyed by site<br/>signed listings · who has which recipe"]
    PEERS["Other nodes<br/>serve recipes they hold"]
    RP["Reserve's root poster<br/>one Merkle root an hour"]
  end

  subgraph ARC["Arc (on chain)"]
    direction TB
    ID["ERC-8004 identity registry<br/>(Arc's own)"]
    USDC["USDC<br/>(Arc's own; also the gas)"]
    SET["Settlement<br/>deposits · agent keys · claims · the split<br/>site escrow"]
    LST["Listings<br/>listing roots · first claim shows a listing"]
    RC["Route coins<br/>one coin per entry · its curve · staking"]
    BT["Bounties<br/>UNB limit orders for missing routes"]
    POOL["UNB pool<br/>buy and burn · fetches buy coins"]
  end

  SITE["Websites' own APIs"]

  N -- "calls the route directly" --> SITE
  N <-- "find routes · fetch recipes" --> DHT
  DHT <--> PEERS
  N -- "listing leaves" --> RP
  RP -- "postRoot" --> LST
  N -- "deposit · claims · stake" --> SET
  N -- "register identity, once" --> ID
  SET --- LST
  SET --- RC
  BT --- RC
  SET --- POOL
  SET --- USDC
  ID -. "where each node is" .-> DHT
```

| Piece | Where it runs | What it holds | Who pays to write |
|---|---|---|---|
| Your node | Your machine | Routes, your logins (never shared), recipes you paid for, receipts | Nothing to write |
| Hash table | Every node, keyed by site | Signed listings, which nodes hold which recipe | Nothing: messages between nodes |
| Root poster | A node the platform runs at launch | Listing leaves waiting for the next root | The poster pays one `postRoot` an hour |
| Identity registry | Arc | Your wallet's ERC-8004 identity and where its nodes are | You, once, a few cents |
| Settlement | Arc | Deposits, agent keys, claimed lines, site escrow | Whoever claims or deposits |
| Listings | Arc | Listing roots; a listing appears only when its first claim shows it | The root poster, or the claimer |
| Route coins and bounties | Arc | Each entry's coin, its curve and its stakes; posted bounties | The launcher, trader, staker or poster |

## One call, from learning to payout

```mermaid
sequenceDiagram
  autonumber
  participant A as Alice's node (learner)
  participant R as Root poster
  participant H as Hash table
  participant B as Bob's node (payer)
  participant S as The website
  participant C as Arc contracts

  Note over A: Alice browses. Her node learns a route.<br/>Nothing leaves her machine.
  A->>C: Join on the node's own wallet: identity (ERC-8004), agent key with a cap
  A->>A: Sign the listing (route, recipe hash, price)
  A->>R: Send the listing's leaf
  R->>C: postRoot (one root an hour)
  A->>H: Announce the listing under the site's key
  Note over A,C: Alice sent no transaction to list.
  B->>H: Look up routes for the site
  H-->>B: Alice's signed listing
  B->>A: Ask for the recipe, with a signed voucher
  A-->>B: The recipe
  B->>B: Check its hash against the listing
  B->>S: Call the route: the site's own API, no browser
  S-->>B: JSON
  Note over B: Bob's agent gets the answer.<br/>The receipt line goes into his running voucher.
  A->>C: Claim the line (claimBatch), shown with its listing
  Note over C: The contract checks Bob's voucher and key cap,<br/>takes the fee from his deposit, splits it,<br/>and buys the route's coin for Bob, staked.
  B-->>C: Backstop: if Alice hasn't claimed by half the window,<br/>Bob's node claims for her (showAndClaim)
```

The call itself never waits for the chain. Bob's agent pays by signing a voucher, a promise the contract will honour from his deposit, and the money moves later, when a claim is sent. A voucher for epoch *e* can be claimed in *e* and *e* + 1.

## Where a fee goes

When the contract settles a passed line, it splits the price:

```mermaid
flowchart LR
  F["Bob's fee<br/>from his deposit"] --> R65["65% the route"]
  F --> W30["30% the website<br/>held in escrow"]
  F --> B5["5% bought as UNB<br/>and burned"]
  R65 --> PAID["Coins staked and checked<br/>before this epoch:<br/>their part, in USDC"]
  R65 --> BUY["Every other coin's part:<br/>swapped to UNB, buys the coin<br/>for Bob, staked for him"]
```

Every coin of the route's fixed supply earns the same part. Alice, who listed the route, earns only through the coins she staked; if the route has no coin yet, she is paid its share. The website claims its escrow by proving its domain, whether or not it has heard of Unbrowse.

## Stake and rank

```mermaid
sequenceDiagram
  participant B as Bob's node
  participant N as A serving node
  participant C as Arc contracts

  B->>N: Pay for the route at its listed price
  N-->>B: The recipe
  Note over N,C: A payee claims the passed line<br/>(or Bob's node, as a backstop)
  C->>C: Buy the route's coin for Bob and stake it<br/>(his exit delay: 24 hours by default)
  Note over B: Bob has checked the route,<br/>so his stake counts in its rank at once.
  C-->>B: From the next epoch: his coins' part<br/>of later fees, in USDC
  Note over B: If Bob's own call on the route fails,<br/>his stake stops counting until one passes.
```

There is no bond, no fraud court and no slashing: nothing can forfeit stake. A route that breaks loses rank as its users' calls fail and its holders sell, and a better route replaces it as a new entry with its own coin.

## On the chain, and off it

| Off chain (nodes) | On chain (Arc) |
|---|---|
| Learning routes, your logins, your agent's calls to sites | Your identity and where your nodes are |
| Finding routes, ranking them, picking one | Your deposit and your agent keys' caps |
| Signed listings and recipes, passed node to node | One listing root an hour |
| Vouchers and receipt lines, signed per call | Claimed lines, the fee split, the burn |
| Checking a recipe's hash, scanning it for credentials | Route coins, their curves and stakes |
| Ranking from each coin's price and stake | Bounties and their release |

A peer that runs an old or modified client can choose routes however it likes, but it can't move money except as the contract allows. That is why the money rules live in the contract and everything else lives in the node ([Decentralised by design](decentralised.md#designed-for-peers-that-dont-all-update-at-once)).

Related: [What you need to know](../start/what-you-need-to-know.md) · [Payments and UNB](payments-and-unb.md) · [The settlement contracts](../architecture/the-settlement-contracts.md) · [Decentralised by design](decentralised.md).

# How the chain and the nodes work together

Unbrowse has three layers. **Your node** runs on your machine: it learns routes, keeps your logins, and calls sites for your agent. **The peer network** connects nodes: they find each other's routes and fetch the recipes. **The chain** (Arc) is where money moves: deposits, payments, bonds, stakes and fraud proofs.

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
    SET["Settlement<br/>deposits · agent keys · claims · the split<br/>bonds · vesting · site escrow"]
    LST["Listings<br/>listing roots · first claim shows a listing"]
    RS["RouteStakes<br/>stake on routes · route pools · delegation"]
    FC["FraudCourt<br/>fraud proofs · the accident vote"]
    POOL["UNB pool<br/>buy and burn · bond top-ups"]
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
  SET --- RS
  RS --- FC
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
| Settlement | Arc | Deposits, agent keys, claimed lines, bonds, vesting, site escrow | Whoever claims or deposits |
| Listings | Arc | Listing roots; a listing appears only when its first claim shows it | The root poster, or the claimer |
| RouteStakes and FraudCourt | Arc | Stake on each route, route pools, delegations, fraud cases | The staker, delegator or reporter |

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
  Note over C: The contract checks Bob's voucher and key cap,<br/>takes the fee from his deposit, and splits it.
  B-->>C: Backstop: if Alice hasn't claimed by half the window,<br/>Bob's node claims for her (showAndClaim)
```

The call itself never waits for the chain. Bob's agent pays by signing a voucher, a promise the contract will honour from his deposit, and the money moves later, when a claim is sent. A voucher for epoch *e* can be claimed in *e* and *e* + 1.

## Where a fee goes

When the contract settles a passed line, it splits the price:

```mermaid
flowchart LR
  F["Bob's fee<br/>from his deposit"] --> R55["55% the route"]
  F --> W30["30% the website<br/>held in escrow"]
  F --> S5["5% the node that served"]
  F --> P5["5% the platform"]
  F --> B5["5% bought as UNB<br/>and burned"]
  R55 --> E70["70% the entry that served<br/>(Alice)"]
  R55 --> V30["30% the route's pool<br/>(its verifiers, by stake)"]
  E70 --> HALF["Half swapped for UNB<br/>and staked on this route<br/>(her bond)"]
  E70 --> VEST["The other half vests 14 days,<br/>then withdrawable"]
```

If nobody verifies the route, the entry keeps all 55%. The website claims its escrow by proving its domain through DNSSEC, whether or not it has heard of Unbrowse.

## Verifying and fraud

```mermaid
sequenceDiagram
  participant V as A verifier's node
  participant N as A serving node
  participant C as Arc contracts
  participant X as Anyone

  V->>C: stakeOn(route, amount): adds to its bond
  loop as frequent/recent users call & stake
    V->>N: Pay for the route at its listed price
    N-->>V: The recipe
    V->>C: The paid line counts as a check
  end
  C-->>V: A share of the route's 30% pool, by stake
  Note over V: Stake stops counting if its checks stop.
  X->>C: Commit to a fraud proof (salted hash)
  X->>C: Reveal it the next epoch
  C->>C: Forfeit the fraudster's whole bond:<br/>25% to the reporter, the rest burned
  C->>C: For two signed recipes: freeze backers who checked<br/>that exact recipe, up to 10× the fraudster's own bond
  Note over C: A 7-day juror vote can release backers' stake,<br/>never convict. Otherwise it burns.
```

Three things are fraud, and each is provable from data anyone can check: signing two different recipes for one version, publishing a recipe that contains a credential (proven with a zero-knowledge proof that doesn't reveal it), and listing as a skill a recipe that calls a website. A leak or a mislabelled skill costs only its author's bond.

## On the chain, and off it

| Off chain (nodes) | On chain (Arc) |
|---|---|
| Learning routes, your logins, your agent's calls to sites | Your identity and where your nodes are |
| Finding routes, ranking them, picking one | Your deposit and your agent keys' caps |
| Signed listings and recipes, passed node to node | One listing root an hour |
| Vouchers and receipt lines, signed per call | Claimed lines, the fee split, the burn |
| Checking a recipe's hash, scanning it for credentials | Bonds, stake, route pools, vesting |
| Pass rates and how routes perform | Fraud proofs and their penalties |

A peer that runs an old or modified client can choose routes however it likes, but it can't move money except as the contract allows. That is why the money rules live in the contract and everything else lives in the node ([Decentralised by design](decentralised.md#peers-that-dont-all-update)).

Related: [What you need to know](../start/what-you-need-to-know.md) · [Payments and UNB](payments-and-unb.md) · [The settlement contracts](../architecture/the-settlement-contracts.md) · [Decentralised by design](decentralised.md).

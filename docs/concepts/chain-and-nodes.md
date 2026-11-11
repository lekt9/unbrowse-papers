# How the chain and the nodes work together

Unbrowse runs across three distinct layers, each doing only what it is best at:

* **Your local node** runs on your machine (`127.0.0.1:7788`): it learns HTTP routes from pages you visit, guards your logins in your OS Keychain, and calls websites directly for your agent.
* **The peer network** connects nodes directly: peers look up domain listings over a Kademlia hash table and seed content-addressed recipe bytes like BitTorrent.
* **The blockchain (Arc)** settles money and ownership: USDC deposits, batch payment claims, route-coin bonding curves, stakes, limit-order bounties and website escrow.

High-frequency actions and private data stay completely off chain; rules that move money or protect honest participants from cheating peers live in immutable contracts on Arc.

## System architecture

```mermaid
flowchart TB
  subgraph YOU["Your machine"]
    direction TB
    AG["Your agent"]
    N["Your node<br/>learns routes · guards logins in Keychain<br/>signs listings and USDC vouchers"]
    AG <--> N
  end

  subgraph P2P["Peer network (off chain, 0 gas)"]
    direction TB
    DHT["Domain-keyed Kademlia DHT<br/>signed listings · content-hash seeders"]
    PEERS["Peer nodes<br/>seed recipes they cached"]
    RP["Reserve root poster<br/>anchors one Merkle root per hour"]
  end

  subgraph ARC["Arc (on chain)"]
    direction TB
    ID["ERC-8004 Identity Registry<br/>(Arc native)"]
    USDC["USDC<br/>(Arc native + gas)"]
    SET["Settlement<br/>deposits · spending caps · batch claims<br/>65 / 30 / 5 split · domain escrow"]
    LST["Listing roots<br/>hourly Merkle roots · lazy first-claim credit"]
    RC["Route coins<br/>one coin per body · curve · staking"]
    BT["Bounties<br/>price-capped UNB limit orders"]
    POOL["Public UNB pool<br/>5% burn · automatic fetch coin buys"]
  end

  SITE["Websites' internal APIs"]

  N -- "direct HTTP request" --> SITE
  N <-- "discover routes · fetch recipes" --> DHT
  DHT <--> PEERS
  N -- "submit listing leaf (0 gas)" --> RP
  RP -- "postRoot" --> LST
  N -- "deposit · batch claims · stake" --> SET
  N -- "register identity once" --> ID
  SET --- LST
  SET --- RC
  BT --- RC
  SET --- POOL
  SET --- USDC
  ID -. "peer multiaddresses" .-> DHT
```

| Component | Where it runs | What it holds | Who pays gas |
|---|---|---|---|
| Your node | Your machine | Learned routes, Keychain logins (never shared), cached recipes, signed receipts | $0 (local) |
| Kademlia DHT | Every full peer | Signed domain listings and provider records by content hash | $0 (P2P messages) |
| Reserve root poster | Operated at launch by platform | Pending listing leaves batched into hourly Merkle roots | Reserve poster (`1 postRoot / hr`) |
| Identity registry | Arc | Wallet's `ERC-8004` identity and node peer endpoints | You, once (~a few cents of USDC) |
| Settlement | Arc | USDC deposits, spending-key caps, settled lines, domain escrow | Submitter of deposit or claim batch |
| Listing roots | Arc | Hourly Merkle roots; individual listings revealed lazily on first claim | Root poster or first claimer |
| Route coins & bounties | Arc | Per-entry ERC-20 coins, bonding curves, stakes and limit-order bounties | Launcher, trader, staker or sponsor |

## Lifecycle of one route, from capture to settlement

```mermaid
sequenceDiagram
  autonumber
  participant A as Alice's node (lister)
  participant R as Root poster
  participant H as Kademlia DHT
  participant B as Bob's node (caller)
  participant S as Target website
  participant C as Arc contracts

  Note over A: Alice browses normally; her node captures a route.<br/>Logins stay in her local Keychain.
  A->>C: Register ERC-8004 identity & capped spending key once
  A->>A: Sign off-chain listing (route ID, body hash, USDC price)
  A->>R: Send listing leaf hash (0 gas)
  R->>C: Anchor hourly Merkle root (postRoot)
  A->>H: Advertise signed listing under domain key
  B->>H: Query routes for target domain
  H-->>B: Alice's signed listing
  B->>A: Request recipe body with signed EIP-712 USDC voucher
  A-->>B: Recipe bytes
  B->>B: Verify SHA-256 hash matches signed listing
  B->>S: Call website's internal API directly (no browser)
  S-->>B: Structured JSON
  Note over B: Mechanical check passes; Bob caches recipe ($0 future calls)<br/>and signs passed line into running voucher.
  A->>C: Submit batch claim (claimBatch) with Merkle proof
  Note over C: Settlement debits Bob's deposit, splits 65 / 30 / 5,<br/>pays verified prior stakers in USDC, and swaps remainder<br/>to buy & stake the route's coin for Bob.
  B-->>C: Backstop: if Alice hasn't claimed by half the window,<br/>Bob's node settles it (showAndClaim) so gasless listers get paid
```

Notice that Bob's API call never waits for block confirmation: his node exchanges an off-chain cryptographic voucher in milliseconds, and settlement happens asynchronously in batches.

## How the 65 / 30 / 5 split works on chain

```mermaid
flowchart LR
  F["Bob's passed fetch fee<br/>(USDC from deposit)"] --> R65["65% to the route"]
  F --> W30["30% website escrow<br/>(claimed via DNSSEC or HTTP witnesses)"]
  F --> B5["5% epoch buy-and-burn<br/>(permanently removes UNB)"]
  R65 --> PAID["Coins staked & verified<br/>before this epoch:<br/>paid pro rata in USDC"]
  R65 --> BUY["Remaining supply's share:<br/>swapped to UNB to buy & stake<br/>the route's coin for Bob"]
```

Alice earns through the coins she staked when launching her route's curve (or directly in USDC if no coin has launched yet), while every new caller automatically becomes a verified staker backing the route they rely on.

## Why mixed client versions stay safe

| Off chain (each peer's client) | On chain (immutable Arc contracts) |
|---|---|
| Capturing routes, storing Keychain logins, calling websites | `ERC-8004` identities and peer endpoint metadata |
| Querying the DHT, computing `√(Q · M)` rank, picking entries | Payer USDC deposits and spending-key budgets |
| Gossiping signed listings and seeding recipe bytes | Hourly listing Merkle roots |
| Signing off-chain running vouchers per fetch | Settled claims, 65 / 30 / 5 split, free-failure cap, burns |
| Verifying content hashes and scanning for leaked credentials | Route coins, bonding curves, stakes and exit delays |
| Falling back to competing entries or local browser walks | Price-capped limit-order bounties |

A custom or outdated client can rank candidates however its owner prefers, yet can never alter fee splits, forge checks or move another user's funds ([Decentralised by design](decentralised.md)).

Related: [What you need to know](../start/what-you-need-to-know.md) · [Payments and UNB](payments-and-unb.md) · [The settlement contracts](../architecture/the-settlement-contracts.md).

# Routes and the map

> **In 30 seconds:** A route is a declarative, content-addressed JSON recipe (HTTP method, URL template, header shapes, setup chain and typed input holes) named by the cryptographic hash of its exact bytes. Nobody runs a central directory server: peers advertise and seed recipes over a Kademlia distributed hash table like BitTorrent, while hourly Merkle roots on Arc establish who published each recipe first.

---

## What sits inside a route recipe

A route packages everything required to replay a website's internal API request without opening a browser:

| Field | Example / Purpose |
| --- | --- |
| **Method & URL template** | `GET https://api.example.com/v1/search?q={query}&limit={limit}` |
| **Headers & payload schema** | Required `Accept` / `Content-Type` headers, request body template and strict JSON output schema |
| **Setup chain** | Prerequisite requests or sandboxed script derivations that mint CSRF tokens or nonces |
| **Vault placeholders** | `{{session:example.com}}`: filled locally from your OS Keychain at call time, **never** embedded in the shared recipe |
| **Content hash (`cid`)** | Canonical byte digest (`R2.5`) signed by the contributor's wallet |

Once your node joins the peer network, it lists proven routes automatically after they pass across **3 distinct days** or **5 runs** (configurable via `share_routes` in [Node settings](../reference/node-settings.md); any route or domain can be kept private in one click).

---

## BitTorrent-style seeding with on-chain credit

Hosting a central API directory would let its operator censor domains, log every agent's queries, or raise fees once builders depend on it. Unbrowse avoids central hosting by separating **off-chain byte transport** from **on-chain credit and settlement**:

```mermaid
flowchart LR
  subgraph OFF["Off-chain P2P (0 gas)"]
    L["Lister signs listing<br/>(route ID + byte hash + USDC price)"] --> DHT["Kademlia DHT<br/>keyed by domain & content hash"]
    L --> RP["Reserve root poster batches leaves"]
    DHT --> SEED["Any peer that paid for the recipe<br/>seeds the cached bytes"]
  end
  subgraph ON["On Arc (Settlement)"]
    RP -- "1 Merkle root / hr" --> ROOT["Listings contract<br/>earliest root locks first-publisher credit"]
    SEED -- "Submit voucher line" --> PAY["Payment follows the signed listing:<br/>65% route coin · 30% site · 5% burn"]
  end
```

1. **Tamper-proof by hash:** Every recipe body is named by the hash of its exact canonical bytes. Before paying for or running a downloaded body, your node hashes the bytes locally and drops any peer serving a mismatch.
2. **Seeded naturally by users:** Any full node that paid to fetch a recipe caches and seeds it by default, keeping popular routes reachable even while their original author is asleep or offline. Because hash verification prevents tampering, seeders need zero bond and take zero serving fee cut, earning instead through any coins they hold staked on routes they use.
3. **Credit follows the earliest Merkle root:** Whichever on-chain root commits to a body's hash first establishes its credited lister (entitled to launch the entry's coin, receive half of a confirming bounty, or collect the 65% route share before a coin launches).
4. **One coin per byte-exact body:** Re-uploading identical bytes maps to the existing entry and coin; publishing an updated recipe after a site change creates a new hash with its own coin that competes on rank.

---

## What happens when your agent needs an unfamiliar site

1. **Free DHT lookup:** Your node queries the hash table under the target domain, gathers signed listings from at least two distinct `ERC-8004` identities, verifies their root proofs, and ranks them locally by `√(Q · M)`.
2. **Fetch & hash check:** It exchanges a signed off-chain USDC voucher for the top candidate's bytes and verifies the content hash.
3. **Direct execution & code check:** It fires the HTTP request straight from your machine to the website and validates status, bound host, JSON schema and non-empty fields in code.
4. **Settle on pass, or fall back for free:** If the call passes, your node signs the passed line into its running voucher (buying and staking the route's coin for you on settlement) and caches the recipe for **$0** local reuse from then on. If it fails, you pay **$0** within your 25% free-failure allowance and your node steps to the next candidate or walks the page in its own browser.

Next: [Search and ranking](search-and-ranking.md).

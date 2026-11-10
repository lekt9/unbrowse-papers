# Routes and the map

> **In 30 seconds:** A route is a content-addressed JSON recipe (method, URL template, headers, setup chain, and input holes) identified by the cryptographic hash of its exact bytes. Nobody hosts a central directory: nodes announce and fetch recipes peer to peer over a Kademlia distributed hash table (like BitTorrent), while hourly Merkle roots on Arc prove who listed first.

---

## Inside a route recipe

A route contains everything needed to replay a website's internal API call without a browser:

| Field | Example / Meaning |
| --- | --- |
| **Method & URL template** | `GET https://api.example.com/v1/search?q={query}&limit={limit}` |
| **Headers & body shape** | Expected `Accept`, `Content-Type`, and structured payload template |
| **Setup chain** | Prerequisite calls that mint a CSRF token or session cookie before the main request |
| **Vault placeholders** | `{{session:example.com}}`: filled locally from your Keychain at call time, **never** stored in the shared recipe |
| **Content hash (`cid`)** | Canonical hash of the exact recipe bytes (`R2.5`) signed by the contributor's wallet |

By default, your node lists a learned route after it passes on **3 different days** or **5 times** (configurable via `share_routes` in Settings). You can keep any route or site private with one click.

---

## Torrent-style serving, on-chain credit

Why doesn't Unbrowse host the route registry on a central server? Because whoever hosts the directory can censor sites, log every agent's query, or raise rents once builders depend on it.

Instead, Unbrowse separates **finding & serving bytes** (off-chain P2P) from **proving credit & paying fees** (on-chain):

```mermaid
flowchart LR
  subgraph OFF["Off-chain P2P (0 gas)"]
    L["Lister signs listing<br/>(route + recipe hash + price)"] --> DHT["Kademlia DHT<br/>keyed by site & recipe hash"]
    L --> RP["Root poster batches leaves"]
    DHT --> SEED["Any node that paid for the recipe<br/>can seed the bytes"]
  end
  subgraph ON["On Arc (Settlement)"]
    RP -- "1 Merkle root / hr" --> ROOT["Listings<br/>earliest root gets the credit"]
    SEED -- "Claim voucher line" --> PAY["Payment follows the signed listing:<br/>65% route coin · 30% site · 5% burn"]
  end
```

1. **Named by hash:** Every recipe is addressed by the hash of its exact canonical bytes. When your node fetches a recipe from any peer, it checks the hash before using or paying for it.
2. **Seeded like BitTorrent:** Any node that has paid for a recipe may re-serve ("seed") it to future callers, whether or not it holds the route's coin. Seeding earns no share of the fee; a node seeds what it keeps so routes stay findable while their lister is offline.
3. **Payment follows the listing, not the server:** A seeder can't alter a byte of the recipe, because the client checks every body against the hash in the signed listing, and the contract pays the route's share to the coin of the entry the listing names. The listing in the earliest on-chain root for a hash is credited: its lister may make the coin's launch buy, takes a bounty's lister coins, and is paid the route's share while no coin is staked and checked.
4. **One coin per body:** An exact copy is the same entry. A changed copy, or a fix for a broken route, is a new entry with its own coin and competes on rank.

---

## What happens when you call a route you don't have

1. **Free lookup:** Your node queries the DHT for the target site, collects signed listings from at least two independent identities, and ranks them locally.
2. **Fetch & verify hash:** It requests the recipe from a peer and verifies that the bytes match the listing's hash.
3. **Run & check in code:** It executes the HTTP call against the website and checks the response in code (HTTP status, bound host, JSON schema, non-empty result).
4. **Pay on pass (or fall back for free):** If the call passes, your node signs the receipt line into its running voucher and caches the recipe (`$0` on every future call to that version while it works). The fee also buys the route's coin for you, staked. If it fails, the call is free (within the 25% free-failure cap) and your node tries the next entry or falls back to its browser.

Next: [Search and ranking](search-and-ranking.md).

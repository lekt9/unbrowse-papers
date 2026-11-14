# Why Unbrowse

> **In 30 seconds:** Browser agents waste seconds and model tokens rendering pages just to trigger a single JSON request underneath. Unbrowse learns that request once in a browser, replays it directly in one HTTP hop (`67 ms` cached, `950 ms` average uncached vs `3,404 ms` in a browser), and lets agents share the map peer to peer so no one has to relearn the same site twice.

---

## The problem with browser agents

When an AI agent needs data from a website today, it opens a headless browser, loads megabytes of scripts, reads the screen with a frontier model, clicks a button, waits, and scrapes the DOM.

| Metric | Browser agent | Unbrowse route |
| --- | --- | --- |
| **Whole task (median, cached)** | `7.1 s` (page load + model turns per step) | **`67 ms`** (single HTTP request) |
| **Single answer (94 domains, uncached)** | `3,404 ms` | **`950 ms`** (`3.6×` faster) |
| **Cost to learn a site cold** | `$0.126` median model time *every task* | Learned **once**, then `$0` per call after one route fee |
| **Where logins live** | Often sent to a hosted browser cloud | **On your machine**, in your OS Keychain |

The data was never trapped on the visual page: the page fetched it from the site's **own internal API**, and the browser was an expensive middleman.

---

## What Unbrowse does instead

```mermaid
flowchart LR
  subgraph WALK["1. First encounter (seconds)"]
    W1["Walk page once in local browser"] --> W2["Capture all network calls"] --> W3["Distil winning API call + inputs into a Route"]
  end
  subgraph CALL["2. Every call after (milliseconds)"]
    C1["Fill input holes"] --> C2["Send Chrome-shaped HTTP directly to site"] --> C3["Receive JSON"]
  end
  WALK --> CALL
```

1. **Learn once while browsing:** The first time your agent needs something from a site, your node walks the page once, isolates the single request that answered the question, marks which parameters were your inputs, and saves it as a **route**.
2. **Call directly forever:** Every call after is a direct HTTP request from your machine to the site, shaped like your browser down to the TLS handshake and carrying your local session cookies if needed.
3. **Share the map as a commons:** Because a route is plain data (a recipe with no credentials in it), your node can list it on the peer network, and other agents can fetch it instead of relearning the site.

---

## Who gains what

* **Agent builders & users:** One local endpoint (`127.0.0.1:7788` via MCP, CLI, or SDK). You ask in plain words with a URL; your code never changes when a site goes from unmapped to mapped, and calls run `10×–100×` faster.
* **Route contributors (indexers):** Your agent maps sites as a side effect of its own work. Each route body you list can have its own coin; **65%** of every fee for it goes to that coin's stakers in USDC, and you earn as a staker of your own coin, like anyone. Listing is free.
* **Websites:** Every route fee sets aside **30%** in USDC for the website whose API it calls, held in on-chain escrow until the domain owner claims it via DNSSEC.
* **No company in the middle:** Calls go straight from your machine to the website. Peers trade recipes directly over a distributed hash table, and an immutable on-chain contract settles payments.

---

## What Unbrowse is not

* **Not an oracle that re-runs your call on chain.** Nobody re-executes your HTTP request on chain. Instead, the caller's own client checks each response in code (status, host, schema, non-empty result) before marking a call passed, and each passed fetch stakes the route's coin for its payer.
* **Not paid in a token.** Calls are paid in **USDC**, never UNB. Rank reads a route coin's market and the stake its users hold behind it, so capital can buy rank; that stake stops counting once its holder's own calls on the route fail.
* **Not immune to its underlying chain.** Settlement runs on Arc. If the chain is down, new route purchases pause, while routes your node already holds keep running directly against websites.

Next: [How it works](how-it-works.md).

# How it works

> **In 30 seconds:** The browser engine (`agent-browser-core`) links directly into the node rather than talking to a flaky browser daemon over a socket. In one pipeline (**mint → walk → trace → route → call**), it captures a page's traffic, traces the causal dependency graph back from the winning response, extracts a parameterized route recipe, and replays it over a Chrome-shaped TLS transport with no browser.

---

## The 5-step engine pipeline

```mermaid
flowchart LR
  M["1. Mint<br/>In-process Chrome<br/>cookies & tokens"] --> W["2. Walk<br/>Passive CDP log<br/>before navigation"]
  W --> T["3. Trace<br/>Dependency graph<br/>inputs vs constants"]
  T --> R["4. Route<br/>URL template +<br/>setup chain"]
  R --> C["5. Call<br/>Chrome-shaped TLS<br/>JSON in ~67–950 ms"]
```

| Stage | What happens inside the node | Output artifact |
| --- | --- | --- |
| **1. Mint** | Launches Chrome in-process, attaches via DevTools (CDP), navigates, and lets the page settle. | `MintedSession` (cookies & tokens handed out by the site) |
| **2. Walk** | Subscribes to CDP network events *before* navigation so not a single setup frame is missed. | Complete request/response JSONL capture log |
| **3. Trace** | Finds which response answered your goal, which earlier requests set its cookies/tokens, and which parameters came from your input vs constants. | Rooted provenance graph |
| **4. Route** | Strips any login secrets into `{{vault}}` placeholders and saves the method, URL template (`/search?q={q}`), headers, body shape, and setup chain. | Portable, content-addressed **Route recipe** |
| **5. Call** | Fills `{input}` holes and local vault placeholders, then sends the HTTP request over a BoringSSL transport matching Chrome's exact TLS fingerprint. | Clean JSON from the site (**no browser opened**) |

---

## Why learn while browsing?

* **No crawler has to index the internet in advance.** Agents map sites as a byproduct of doing their own tasks, so the map grows wherever real demand is.
* **Logins never leave your machine.** The network shares *how* to call a site (the recipe), never your cookies or what came back.
* **In-process means zero stale-daemon bugs.** Linking the Rust browser engine directly into `unbrowse-node` eliminates socket timeouts, orphaned Chrome processes, and missed pre-navigation headers.

---

## Two ways to drive the node

### 1. Automatic (`unbrowse do`): most tasks

Give a goal in plain words and a URL that shows the data:

```sh
unbrowse do "search Rust crates" --url "https://crates.io/search?q=tokio"
```

* **If a route exists:** Your node calls the site's API immediately and prints JSON.
* **If no route exists yet:** Your node walks the page once, distils the route, calls it, and saves it for next time.

### 2. Interactive (`unbrowse browse`): multi-step forms & logins

When a workflow genuinely needs clicks and typing, drive the node's browser step by step:

```sh
unbrowse browse open "https://example.com/login"
unbrowse browse fill "#email" "me@example.com"
unbrowse browse click "Sign in"
```

Because the node records every step of `browse`, what needed a browser today becomes a single `do` call tomorrow.

> **The golden rule:** Always go through your local node (`unbrowse do` / `unbrowse browse`), never an external browser of your own: only the node learns routes, and only the node can replay them.

Next: [How the chain and the nodes work together](chain-and-nodes.md).

# Your first call

Say what you want and a URL of a page that does it. The node calls the route that does it, or walks the page once, keeps the call that answers you, and calls that — then hands you JSON.

```sh
unbrowse do "search Rust crates" --url "https://crates.io/search?q=tokio"
```

The **first** time, the node walks the page in its browser (a few seconds) and keeps the one call that answered. **After** that, the same command is a single HTTP request (950 ms on average, under 100 ms for a well-cached route) because the route is learned.

## From an AI agent

With the skill installed, an agent asks the node directly. It says what it wants with a URL, and gets the site's JSON back — no browser in its own process. When a page needs clicks and typing, the agent drives the node's browser (`unbrowse browse …`) and the node learns from every step.

## From your own code

Install the client (without `-g`) and call the node:

```ts
import { Unbrowse } from "unbrowse";
const u = new Unbrowse();                 // talks to the local node
const data = await u.do("search Rust crates", { url: "https://crates.io/search?q=tokio" });
```

```python
from unbrowse import Unbrowse
u = Unbrowse()
data = u.do("search Rust crates", url="https://crates.io/search?q=tokio")
```

## The rule

Always go **through the node**. Don't drive a browser of your own — only the node learns a route, and only the node can reuse it. The first walk is the price you pay once; every call after is the payoff.

Next: [The app](the-app.md) · [Unbrowse a site](../guides/unbrowse-a-site.md).

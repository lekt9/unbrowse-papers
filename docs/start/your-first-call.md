# Your first call

Give your node a plain-English goal and the URL of a page that performs it. Your node either calls a known route immediately or walks the page once in its browser, extracts the winning API call, runs it, and returns clean JSON:

```sh
unbrowse do "search Rust crates" --url "https://crates.io/search?q=tokio"
```

On the **first** run, walking the page takes a few seconds while the node captures and distils the underlying API request. On **every subsequent run**, the same command fires a single direct HTTP request (`950 ms` uncached average across 94 domains, under `100 ms` when cached locally) with zero browser overhead.

## From an AI agent

With the Unbrowse agent skill installed, Claude, Cursor, Codex or custom agents talk straight to your local node without spinning up a browser in their own process. When a multi-step workflow needs clicks or form fills, the agent drives `unbrowse browse …` and the node learns reusable routes from every step.

## From TypeScript or Python

Install the lightweight client locally (`npm install unbrowse` or `pip install unbrowse`) to call your node from code:

```ts
import { Unbrowse } from "unbrowse";
const u = new Unbrowse();                 // connects to 127.0.0.1:7788
const data = await u.do("search Rust crates", { url: "https://crates.io/search?q=tokio" });
```

```python
from unbrowse import Unbrowse
u = Unbrowse()
data = u.do("search Rust crates", url="https://crates.io/search?q=tokio")
```

## One rule to remember

Always route web tasks **through your local node** rather than launching a standalone Playwright or Puppeteer browser: only your node learns routes, and only your node turns today's browser walk into tomorrow's millisecond HTTP call.

Next: [The app](the-app.md) · [Unbrowse a site](../guides/unbrowse-a-site.md).

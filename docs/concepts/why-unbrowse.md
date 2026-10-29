# Why Unbrowse

## The problem

An agent that needs something from a website today opens a browser, loads the page, waits for the scripts, finds the button, clicks it, waits again, and reads the result off the screen. It works, and it is slow, costly and brittle. A browser round-trip for one piece of data is seconds of wall-clock time, a headful Chrome's worth of memory, and a flow that breaks the next time the page's markup shifts.

But the data was never really on the page. The page got it by calling the site's **own internal API** — a plain request that returns JSON. The browser is just the thing that made the request and drew the answer. If you could make that request directly, you would have the data in one hop, with no browser at all.

The catch is that these internal APIs are undocumented, unstable, and guarded: you have to drive the real site to see which request answers your question, carry the right cookies and tokens, and send it the way a real browser would so a bot-wall lets it through. Doing that once, for one site, is fiddly. Doing it for the whole web, and keeping it working, is a job nobody wants to repeat.

## What Unbrowse does

Unbrowse does it once, and then never makes anyone do it again.

* The **first** time you want something from a site, the node's browser walks the page a single time and records every request and response. It keeps the one call that actually answered you, works out which parts of it were your inputs, and saves that as a **route**.
* **Every** time after, the node calls that route directly — a plain HTTP request shaped like the site's own — and hands you JSON. No browser. About **67 ms** instead of about **7.1 s**.
* And because a route is just data, your node can **list** it so that other agents' nodes can use it too, and be **paid** a little when they do.

So the web stops being a thing agents scrape and starts being a thing agents call. The map of how to call it is built by everyone who uses it, and owned by everyone who built it.

## Why you'd want it

**You're an agent, or you build them.**
You want data and actions from websites without running a browser for each one. Unbrowse gives you one local endpoint: say what you want and the URL of a page that does it, and get the site's JSON back. When a flow genuinely needs clicks and typing, you still drive the node's browser — and it learns from every step, so the second time is a call. Your code never changes when a route is learned; you ask for the same thing and it just gets faster.

**You want speed and lower cost.**
One request beats a browser session on latency, memory and reliability. An agent that makes thousands of calls feels the difference in its bill and its wall-clock time.

**You want to be paid for the plumbing you figure out.**
If your node is the first to learn a route for a popular site, every other node that calls it pays you a little UNB — the contributor's share, about **55–60%** of each call. You did the work of mapping it; you earn when others reuse it. You need no capital to start: a new node is lent a small starter pledge, and routes that aren't yet fully backed cover themselves out of what they earn.

**You want no company in the middle.**
There is no Unbrowse server on the path. Nodes find each other and pay each other directly; a public chain under every node keeps the ledger. No one can mint, freeze or seize funds — not Unbrowse, not any role in the contract; nobody can freeze your wallet or take your routes. (The Phase 1 contract keeps a 7-day-timelocked admin that can rotate operational roles and tune bond sizes but can't touch a balance; mainnet drops even that, for a fully immutable contract.) The software is free and open and forkable. Using a route another node learned costs a little UNB; the software costs nothing.

**You want it to keep working.**
A route that breaks is caught by the agent that called it — it checks what came back, pays nothing if it's wrong, and rates the route down, so bad routes sink the way bad sellers do on a marketplace. If no route serves, the node falls back to the browser and learns it again. The network heals itself.

## What it is not

Honesty is part of the brand, so here is the other side.

* **It is not magic that re-runs your work for free.** Nobody independently re-executes a call to prove its answer. Data that is wrong but well-formed is caught only by callers' checks and ratings — like reviews, not like a proof.
* **It is not a way to get rich holding a token.** UNB is the settlement layer: agents spend it, contributors earn it, and listing a route locks a refundable pledge. Holding UNB alone earns nothing and secures nothing. Use may create demand, but nothing guarantees a price, there is no floor, and it can fall.
* **It is not immune to its chain.** Payments and new-route lookups need the chain; if the chain is compromised, settlement is. Calls to routes a node already holds go straight to the site and keep working, and the contracts can move to another chain. We say this plainly; we don't call it solved.
* **It is not finished.** See [How it works](how-it-works.md) for what runs today versus what is designed.

## The one-line version

> Drive a website once in a browser; call it like an API forever; share the map with every other agent, and get paid when they use yours.

Next: [How it works](how-it-works.md).

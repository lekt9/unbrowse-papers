# How it works

Unbrowse turns a site someone browses into calls an agent can make without a browser. One engine does it, in five steps.

```
mint   ->  walk    ->  trace     ->  route        ->  call
browse     requests    the graph     a plain,         Chrome-shaped
once, in   + responses  rooted at    reusable         HTTP, no
process    + bodies     the site     description      browser
```

1. **mint** — the engine launches Chrome in-process, attaches over DevTools, navigates to the page, lets it settle, and returns a *minted session*: the cookies and widget tokens the site handed out. One call, no separate daemon, no CLI. A persistent profile per site makes later mints cheap.
2. **walk** — the same call records every request and response the page made — method, URL, status, headers, body — into a passive log. Subscribing before navigation is what makes it complete: nothing is missed.
3. **trace** — the walk is distilled into a graph rooted at the site: which call actually answered the goal, which earlier calls set the cookies it needed, and which parts of the winning request were *your inputs* (the search word, the id in the path) versus constants.
4. **route** — that graph is saved as a route: a method, a URL template with your inputs as holes, the headers and body shape, and the small chain of setup calls it depends on. A route is just data. It can be kept locally, and it can be listed so other nodes can fetch it.
5. **call** — to use a route, the node fills the holes with your inputs and sends the request directly, over a transport shaped to look like the browser the route was learned in (so bot-walls that judge the handshake still let it through). The site answers with JSON. No browser runs.

The payoff is the gap between step 1 and step 5: learning a route costs one browser walk (seconds); calling it costs one HTTP request (**950 ms** on average against **3,404 ms** for browser automation, under 100 ms when well cached).

## Why learn while browsing, and call the site directly

* **No crawler has to map the web first.** The agent that meets a site learns it during its own task, so the map grows where agents actually go. Learning a site took a frontier model a median of $0.126 in our measurements; after that, a call costs one request.
* **Logins stay with you.** The call goes from your own machine to the site under your own session. The network shares how to call a site, never what came back, so no server ever holds your cookies.
* **A route is data, so it can be shared and checked.** Because a route is a plain description, other nodes can fetch it, check it against its hash, and pay for it only when it works. See the [Design rationale](design-rationale.md) for the evidence behind each choice.

## Why link the engine instead of driving a daemon

The node links the browser engine as a library; it never drives a long-lived browser daemon over a socket. That boundary was a whole family of bugs: stale daemons, environment captured once at launch, sessions that outlived their own relaunch, capture that missed a page's setup. Linking the engine removes the class rather than patching each instance. (See [The browser engine](../architecture/the-browser-engine.md).)

## Local first

All of the above runs on your own machine with no account: your node learns routes from your browsing and you call them yourself. The network is a later step you take by signing in, and earning a step after that ([three steps](identity-and-vault.md#three-steps-each-when-you-want-it)). *Why:* you get the speed-up in minutes, before any wallet or token, and join the network only when you want what it gives.

## Two ways in

* **`unbrowse do "<goal>" --url <page>`** — say what you want and a URL that does it. The node calls the route that does it, or walks the page once, keeps the call that answers your goal, and calls that. You get JSON back. This is the common path.
* **`unbrowse browse <command…>`** — when a task genuinely needs clicks and typing (a multi-step form, a login), you drive the node's browser directly. It learns from every step, so what needed a browser today is a route tomorrow.

Always go **through the node**, never a browser of your own: only the node learns, and only the node can reuse what it learned.

## What runs today

A fair amount of the above is built and running; some is designed and not yet shipped. The node learns routes from a walk, replays them browserless, falls back to the browser when a route fails, and serves agents on `127.0.0.1`. The peer network, the on-chain registry and settlement, and the economics are specified in the whitepaper and partly implemented. For the current line between built and designed, the authoritative source is the repository's whitepaper and `notes/unb-spec.md`; where a doc here and a paper disagree, the paper wins.

Next: [Three parties, one node](the-node.md).

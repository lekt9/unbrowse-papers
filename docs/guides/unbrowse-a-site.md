# Unbrowse a site

The goal is simple: turn a website you would normally browse into a direct HTTP route your agent can call. Most of the time you don't construct routes manually: you ask for what you want, and your node learns along the way.

## Automatic capture (`unbrowse do`)

```sh
unbrowse do "<what you want>" --url "<a page that shows it>"
```

Your node walks that page once in its browser, isolates the single backend request that answered your goal, identifies which parameters came from your input, and saves the route. Every subsequent `do` call skips the browser and hits that endpoint directly.

Pick a URL that **already displays the target data**, such as a search results URL (`?q=tokio`) or an item URL (`/item/123`), so your node can map your input parameters cleanly on the first walk.

## Multi-step flows (`unbrowse browse`)

Some workflows genuinely require clicks and typing first, such as multi-step forms, interactive filters or login screens. Drive the node's browser step by step:

```sh
unbrowse browse open "https://example.com/login"
unbrowse browse fill "#user" "me@example.com"
unbrowse browse fill "#pass" "<login:example>"
unbrowse browse click "Sign in"
```

Because the node records every network frame during `browse`, a workflow that needed a browser today distils into a reusable `do` call tomorrow.

## Signed-in routes

When a route requires an authenticated session, establish it once: either sign in inside the node's browser, or [import that single site's session](sessions-and-passwords.md) from your desktop browser. Future route calls attach your local cookies automatically without exposing them to your agent.

## Excluding sensitive sites

To keep specific domains strictly off limits, add them to your excluded list in Settings; the node refuses walks on excluded domains before a browser window ever opens.

Related: [Learn a route while browsing](learn-a-route.md) · [How it works](../concepts/how-it-works.md).

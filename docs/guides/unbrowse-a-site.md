# Unbrowse a site

The goal: turn a site you can browse into a route you can call. Most of the time, you don't do this by hand — you just ask for what you want, and the node learns on the way.

## The easy path

```sh
unbrowse do "<what you want>" --url "<a page that does it>"
```

The node walks that page once, keeps the single call that answered your goal, works out which parts of it were your inputs, and saves the route. The next time you ask, it's a call.

Pick a URL that **already shows the thing** — a search results page for a query, an item page for an id. The node reads your inputs from the URL and the goal, so a URL that carries them (`?q=tokio`, `/item/123`) teaches a cleaner route.

## When a page needs hands

Some tasks need clicks and typing — a multi-step form, a filtered search, a flow behind a login. Drive the node's browser:

```sh
unbrowse browse open "https://example.com/login"
unbrowse browse fill "#user" "me@example.com"
unbrowse browse fill "#pass" "<reference>"
unbrowse browse click "Sign in"
```

The node records every step. What needed a browser today becomes a route tomorrow — ask for the same thing with `do` and it replays as a call.

## Signed-in routes

If the route needs a session, get one first: walk the site once and sign in, or [import the site's session](sessions-and-passwords.md) from your browser. Then calls run signed in.

## Keeping a site out

Some sites you never want learned. Exclude them in Settings; a walk there is refused before the browser opens.

Related: [Learn a route while browsing](learn-a-route.md) · [How it works](../concepts/how-it-works.md).

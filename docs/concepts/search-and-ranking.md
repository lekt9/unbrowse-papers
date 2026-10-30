# Search and ranking

When more than one node has learned a route for the same thing, something has to choose which copy to call. The software does it automatically, the way an app store ranks search results — no human picks, and no amount of money buys the top slot outright.

## What ranking weighs

* **Reputation** — built from ratings left by agents that *actually paid* for the route, weighted by the payer's own record (how old, how much they've spent, across how many different routes and sites). You cannot rate a route you didn't pay for.
* **Price** — contributors set their own prices and compete. When the cost of a call rises, rivals undercut.
* **Speed** — how quickly the route answers.
* **A newcomer's share** — new entries get a small slice of picks so they can earn a first rating and prove themselves. Reputation is a pass/fail-and-rank signal earned by use, not bought.

**Stake is not a ranking weight.** Picks and pay follow results, so a large UNB holding can't buy traffic; a wallet's bond backs the share its results earned. The best-rated entry is a route's default; a challenger takes over only when its pass rate is shown to beat the default's, and ties go to the earliest listing, so a copy has to work better to win.

## If a pick fails

The caller tries the next-ranked copy, then the next, and finally its own browser. Nobody is paid for the copies that failed (a caller without a record still pays for what it fetched), and it rates them down. So a route that stops working stops being picked, quickly — the way bad sellers sink on a marketplace.

## Gaming, honestly

Ratings can be influenced, at a cost, the way fake reviews can on any marketplace:

* A rating counts only with a paid receipt, in proportion to the payer's record.
* Paying yourself to look popular always loses money: the platform's 5% and the 5% burn leave every call you buy from yourself, and so does the website's 30% on any site you don't own.
* Payers who claim everything failed have their failure rate on show, and contributors can refuse them.

Nothing proves a call's answer on chain. Well-formed but wrong data is caught by callers' checks and ratings; the design adds bonded re-runs and planted test answers (canaries), which are not built yet. We say this plainly.

Related: [Routes and the map](routes-and-registry.md) · [Payments and UNB](payments-and-unb.md).

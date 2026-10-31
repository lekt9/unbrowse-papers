# Search and ranking

When more than one node has learned a route for the same thing, something has to choose which copy to call. The software does it automatically, the way an app store ranks search results — no human picks, and no amount of money buys the top slot outright.

## What ranking weighs

* **Pass rate on paid use** — each paid use is checked in code by the caller's own client (status, host, schema, a result) and signed pass or fail. Uses are weighted by the payer's record (how old, how much it has spent, across how many routes and sites), so you can't rate a route you didn't pay for. *Why:* paying raters to judge answers doesn't work. Across 22 reward schemes we simulated, none made careful checking pay, so the signal comes from a check that costs the caller nothing extra.
* **A newcomer's share** — 5% of picks on every request go to unverified entries, only for callers whose failures are free. *Why:* without it, a better newcomer never collects the evidence it needs. In the model, 33% of better entrants took the top spot within 60 days, against none without it.

**Stake is not a ranking weight.** Picks follow results, so a large UNB holding can't buy traffic. *Why:* in the model, letting stake split calls covered 316 of 1,000 routes instead of 895 and gave capital-rich wallets with weaker routes 71% of fees. Stake on a route earns part of that route's fees and moves no call. The best-rated entry is a route's default; a challenger takes over only when its pass rate is shown to beat the default's, and ties go to the earliest listing, so a copy has to work better to win.

## If a pick fails

The caller tries the next-ranked copy, then the next, and finally its own browser. The copies that failed are free (within a cap against false failures), and it rates them down. So a route that stops working stops being picked, quickly — the way bad sellers sink on a marketplace.

## Gaming, honestly

Ratings can be influenced, at a cost, the way fake reviews can on any marketplace:

* A rating counts only with a paid receipt, in proportion to the payer's record.
* Paying yourself to look popular always loses money: the platform's 5% and the 5% burn leave every call you buy from yourself, and so does the website's 30% on any site you don't own.
* Payers who claim everything failed have their failure rate on show, and contributors can refuse them.

Nothing proves a call's answer on chain. Well-formed but wrong data is caught by callers' checks and ratings; the design adds bonded re-runs and planted test answers (canaries), which are not built yet. We say this plainly.

Related: [Routes and the map](routes-and-registry.md) · [Payments and UNB](payments-and-unb.md) · [Design rationale](design-rationale.md).

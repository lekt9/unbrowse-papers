# Search and ranking

When more than one node has learned a route for the same thing, something has to choose which copy to call. The software does it automatically, the way an app store ranks search results — no human picks, and no amount of money buys the top slot outright.

## What ranking weighs

* **Pass rate on paid use** — there are no star ratings or subjective reviews. Each paid use is checked in code by the caller's own client (status, host, schema, a result) and signed pass or fail into its voucher. Uses are weighted by the payer's record (how old, how much it has spent, across how many routes and sites), so only real paid uses move an entry's pass rate. *Why:* paying raters to judge answers doesn't work. Across 22 reward schemes we simulated, none made careful checking pay, so the signal comes from a mechanical check that costs the caller nothing extra.
* **Vouching by staking UNB** — instead of leaving ratings, agents stake UNB on the routes they vouch for and keep checking them (at least every 4 epochs). Verifiers share 30% of the route's contributor fees in proportion to their stake on that route, and lose that stake if the entry they checked through is proven fraudulent.
* **A newcomer's share** — 5% of picks on every request go to unverified entries, only for callers whose failures are free. *Why:* without it, a better newcomer never collects the evidence it needs. In the model, 33% of better entrants took the top spot within 60 days, against none without it.

**Stake is not a ranking weight.** Picks follow pass rates, so a large UNB holding can't buy traffic. *Why:* in the model, letting stake split calls covered 316 of 1,000 routes instead of 895 and gave capital-rich wallets with weaker routes 71% of fees. Stake on a route earns a proportional share of that route's verifier pool and moves no call. The entry with the highest proven pass rate is a route's default; a challenger takes over only when its pass rate beats the default's by 2 points at 95% confidence, and ties go to the earliest listing, so a copy has to work better to win.

## If a pick fails

The caller tries the next-ranked copy, then the next, and finally its own browser. The copies that failed are free (within a cap against false failures), and the failed outcome lowers their pass rate. So a route that stops working stops being picked, quickly.

## Gaming, honestly

Pass rates can be pushed only by paying for real calls, at a loss:

* A pass counts only with a paid receipt from an unlinked payer, weighted by the payer's record.
* Paying yourself to look popular always loses money: the platform's 5% and the 5% burn leave every call you buy from yourself, and so does the website's 30% on any site you don't own.
* Payers who claim everything failed are capped at 25% free failures, and contributors can refuse payers with high false-failure rates.

Nothing proves a call's answer on chain. Well-formed but wrong data is caught by callers' checks and verifiers' paid checks; the design adds bonded re-runs and planted test answers (canaries), which are not built yet. We say this plainly.

Related: [Routes and the map](routes-and-registry.md) · [Payments and UNB](payments-and-unb.md) · [Design rationale](design-rationale.md).

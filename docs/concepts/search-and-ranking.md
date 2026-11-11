# Search and ranking

> **In 30 seconds:** Unbrowse uses **no star ratings** and **no paid human or AI reviewers**. Every paid fetch is checked mechanically in code by the caller's own client (pass or fail) and signed into the payment voucher. Competing entries rank by `S = √(Q · M)`, pairing the verified collateral of callers whose own latest paid call passed (`Q`) with time-weighted market cap (`M`). Clients pick proportionally to `S`, reserving 5% of safe read-only picks so better newcomers can prove themselves.

---

## Why there are no paid raters

Across 22 simulated rating and review-reward mechanisms we tested, paying third-party reviewers to grade API responses failed every time: rubber-stamping "pass" without inspecting the payload always beat doing the work.

Instead, Unbrowse relies on the one party whose incentives naturally align with truth, the paying caller whose agent needs the data:

| Signal | Who produces it | What it controls |
| --- | --- | --- |
| **1. Mechanical check in code** | The caller's own node on every paid fetch | Verifies HTTP status, bound host, strict JSON schema and non-null result fields; decides whether the line pays and whether the caller's stake stays active in `Q`. |
| **2. Verified stake & market cap** | Every caller whose passed fetch bought and staked the coin, plus committed stakers | Sets the entry's **rank** (`S`), governing how often clients select it. |

---

## Why rank combines `Q` and `M`

Each entry's rank is `S = √(Q · M)`, with no per-identity spending weights, no payout multipliers and no artificial decay clocks:

* **`Q` (counted collateral):** UNB value of coins staked by wallets that verified the route via a real counterparty call and **whose own latest paid call on the route passed**. Valuation is deliberately conservative: each stake is priced at the *lower* of its 24-hour time-weighted average price and its immediate **last-out** liquidation value (computed as if all unstaked coins sold back to the curve first, giving unstaked speculators zero collateral credit), scaled by the holder's chosen unstaking delay. Because `Q` sums linearly across coins, splitting stake across Sybil wallets buys zero extra rank.
* **`M` (market cap):** The coin's fixed `1,000,000,000` total supply multiplied by its 24-hour time-weighted price in UNB.

Each half covers the other's blind spot: `Q` ensures an unverified coin pumped without passing callers stays at `S = 0`, while `M` reflects live market exits when informed holders sell a dying route. When a website changes, failing fetches immediately strip callers' stake from `Q` and $0 fee flow pushes holders out of `M`, letting a newly learned replacement overtake the broken entry as callers fetch it.

---

## How your client picks an entry

```mermaid
flowchart TB
  Q["Candidate entries for your intent<br/>(within your price cap)"] --> EXP{"5% newcomer exploration?<br/>(only when you have free failures left,<br/>public & read-only)"}
  EXP -- "Yes (5%)" --> NEW["Test an unverified entry (< 30 uses)<br/>at $0 failure risk"]
  EXP -- "No (95%)" --> RANK["Pick in proportion to rank<br/>S = √(Q · M)"]
  RANK --> CAP["Skip wallets that hit<br/>their daily fee capacity"]
```

1. **Budget filter first:** Candidates priced above your task budget or per-fetch ceiling (`$0.05` default) are skipped, and verified website fee floors are honoured.
2. **Proportional selection:** Outside exploration, an entry with twice the rank is picked roughly twice as often. Historical pass rates are still shown for diagnostics without driving selection.
3. **Risk-free 5% newcomer exploration:** Entries below 30 counted uses carry an *unverified* tag. On public, read-only requests where you have free-failure headroom remaining, 5% of picks test unverified entries so superior newcomers can earn initial stake at $0 risk to you if they fail.
4. **Daily wallet capacity:** Each listing wallet can absorb paid fees up to a daily ceiling (`$2` base plus `20%` of cumulative clean fees earned, independent of stake), preventing brand-new wallets from capturing an entire site's paid volume overnight.

If the chosen entry fails, your client steps automatically to the next candidate and opens its local browser only if every network entry fails.

---

## Why wash-paying your own route loses to honest backing

Suppose a lister repeatedly pays its own entry from a second wallet to inflate rank:

* Calls within the same identity never count as a counterparty check.
* Every self-paid pass forfeits **30%** to the target website's escrow and **5%** to the permanent UNB burn, while paying pool swap fees and pushing up its own curve price.

Wash volume is therefore strictly more expensive than simply buying and staking the coin openly on the curve (`8%` less rank at roughly `40%` net loss in bounded simulations). Locking real capital openly *can* buy rank, an explicit trade-off of Sybil-free linear collateral, bounded by the fact that broken routes pay $0 within callers' free-failure allowance.

Next: [Payments and UNB](payments-and-unb.md).

# Search and ranking

> **In 30 seconds:** There are **no star ratings** and **no paid human or AI raters**. Every paid fetch is checked mechanically in code by the caller's own client (pass or fail) and signed into the receipt voucher. Each route body's rank is `S = √(Q·M)`: the stake its own users hold behind it (`Q`) and its coin's market (`M`). Your client picks among entries in proportion to that rank, with a small share of picks kept for newcomers.

---

## Why there are no ratings

Across 22 rating and review reward mechanisms we simulated, paying raters to score answers failed every time: lazy "always-pass" raters farmed the reward without running the check.

Instead, Unbrowse relies on two signals:

| Signal | Who produces it | What it does |
| --- | --- | --- |
| **1. Mechanical pass/fail check in code** | The caller's own node on every paid fetch | Checks HTTP status, host binding, JSON schema, and result fields. Signs **pass** or **fail** into the payment voucher. Decides what the call pays, and whether the caller's stake keeps counting. |
| **2. The route's coin and the stake behind it** | Everyone whose passed fetch bought and staked the coin, plus anyone who stakes it | Sets the route's **rank**, which decides how often clients pick it. |

---

## How rank is measured

`S = √(Q·M)`, and nothing else enters: no identity weight, no payout factor, no clock.

* **`Q`, counted stake:** coins staked by wallets that have checked the route and whose own latest paid call on it passed. Each stake counts in proportion to the exit delay its holder chose. It is valued at the lower of the coin's time-weighted price over 72 hours and what selling it now would return, as if every unstaked coin had been sold first, so capital that isn't staked adds nothing.
* **`M`, market cap:** the coin's fixed supply (1,000,000,000) times its time-weighted price over 72 hours.

A route that breaks loses rank on its own: each user's stake stops counting the moment that user's call fails, and holders sell.

---

## How your client picks an entry

```mermaid
flowchart TB
  Q["Entries for an intent<br/>(within your price limit)"] --> EXP{"5% exploration pick?<br/>(only if you have free failures left,<br/>read-only and no sign-in)"}
  EXP -- "Yes (5%)" --> NEW["Try an unverified entry<br/>so a newcomer can build a record"]
  EXP -- "No (95%)" --> RANK["Pick in proportion to rank<br/>S = √(Q·M)"]
  RANK --> CAP["Skip an entry whose wallet<br/>has reached its daily capacity"]
```

1. **Your budget first:** only entries priced within your agent's limit are considered (`$0.05` per fetch by default), and a site's own price floor is honoured.
2. **Pick in proportion to rank:** a route with twice the rank is picked about twice as often. The pass rate on paid use is still computed and shown, but it doesn't pick.
3. **5% newcomer exploration:** an entry with fewer than 30 counted uses is tagged unverified. On read-only calls where you are within your free-failure allowance, 5% of picks go to unverified entries, so a better newcomer can prove itself. A failed exploration pick costs you nothing.
4. **Capacity:** a wallet's entries take paid fees up to a daily cap that grows with clean fees earned, never with stake. Over it, clients pick the next entry until the next epoch.

If a pick fails, your client falls back to the next entry, and to its own browser when no entry works.

---

## Paying your own route

What if an attacker pays its own route over and over to lift it?

* A call an identity pays to its own entry is never a check, so it makes no stake count that wasn't counting already.
* Each self-paid call gives up the **30%** website share on a site the attacker doesn't own, and the **5%** burn on any site. The route's 65% pays the coin's earlier stakers and buys the payer more of the coin, at a price its own buying pushes up.

So a wash is a dearer way of doing what anyone may do openly: buy the coin and stake it. That is the accepted cost of this design. Rank can be bought by locking capital, and the capital is lost from rank once its holder's own calls fail or it sells.

Next: [Payments and UNB](payments-and-unb.md).

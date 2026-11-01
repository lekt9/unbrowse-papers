# The settlement contract

`unbrowse-settlement/`: the on-chain ledger that pays contributors and servers. The contract in the code today is **`LeanSettlement`**, the one the node embeds and deploys.

> **Built versus design.** `LeanSettlement` (in `unbrowse-core`; Settlement v2 on its main branch since 1 November 2026) takes fees in **USDC** and splits them 55% contributor, 30% website, 5% serving node, 5% platform and 5% bought as UNB and burned, with **one UNB bond per wallet** (floor 50,000 UNB, opening price 250,000 UNB). That split and the bond numbers match the protocol. Several protocol rules are not in the contract yet; they are listed at the end of this page. Where the code and the protocol spec disagree, the spec is the design and the code is what runs. Its money-sensitive arithmetic is machine-checked in Lean (`formal/` in the papers repo).

> The repo also carries an older `Settlement.sol` (a Phase-1 design with epochs, a poster and a council). It is **superseded** by `LeanSettlement` and kept only for reference. Everything below describes `LeanSettlement`, which is what ships.

## What it does

Nodes don't settle every call on chain — that would be slow and costly. Instead:

* A payer **deposits** USDC it can spend, and **authorises** its agent key up to a per-epoch cap and an expiry (`authorizeAgent`); it can **revoke** it.
* Calls are paid off-chain with **running vouchers** the agent signs (EIP-712). Each voucher's `receiptsRoot` covers every receipt line so far, so the latest voucher proves every line before it.
* A payee **claims directly**: it presents a passed receipt line with its Merkle proof and the agent's voucher signature, and is **paid from the payer's deposit at once**. There are **no epochs to post**, no poster and no council — the epoch is only a clock, for withdrawal delays and unbonding.
* Withdrawals are two-step and delayed (`requestWithdraw` then `withdraw`), so a payer can't leave ahead of vouchers it has signed; `spendable()` gives route servers the credits net of pending withdrawals.

Each paid call splits **55% to the contributor** who learned the entry, **30% to the website** (held in escrow, released to the domain's bound owner), **5% to the node that served it**, **5% to the platform**, and **5%** that is swapped for UNB and burned. Of the contributor's 55%, 70% goes to the entry that served the call and 30% to the route's pool (below).

## The bond

A wallet that lists routes has one bond in UNB, which may include UNB delegated to it. While it is below the wallet's base price, the contract withholds 50% of each claim, swaps it for UNB through the pool and adds it to the bond. The wallet stakes the bond on any route (`stakeOn(route, amount)`); stake taken off a route cools for 30 epochs before it can move, and the contract keeps the stake per route and its total. For each claimed passed line, the contract pays 70% of the contributor share to the serving entry and adds 30% to that route's pool, which it pays pro rata to the route's verifiers through one running sum per route. Stake counts from the epoch close after it was added, and only while, in the last 4 epochs, the wallet's entry there served a claimed passed line another identity paid for, or the wallet paid another identity's entry its listed price for a claimed passed line (a check, which may come from a fresh payer wallet and which the payer may claim itself). Pool earnings become claims when collected and vest from then. A fraud proof, committed and then revealed, forfeits the fraudster's bond and pays 25% of its own bond to the first committed reporter, burning the rest. An equivocation also takes the stake of backers whose checks went through the fraudulent entry, up to 10 times the fraudster's own bond; that stake is frozen for a 7-epoch juror vote that can only release it, then burned, and those backers are marked for 90 epochs. Unbonding takes 30 epochs. Claims vest for 14 epochs. See [Payments and UNB](../concepts/payments-and-unb.md) for the whole rule.

## What it enforces, and what it doesn't

The contract enforces what it can **see**: a credit moves only against a voucher the payer's agent signed, within the agent's cap and the payer's balance, and a claim needs a valid Merkle proof. It does **not** judge whether a route's *answer* was correct — no one re-runs calls on chain. Bad-but-well-formed data is caught off-chain by callers' checks and ratings.

## No owner, immutable

`LeanSettlement` is **immutable** — no owner, no council, no admin over funds, and no upgrade. Its parameters (the USDC and UNB tokens, epoch length, bond floor and opening price, unbonding delay) are set once in the constructor and never change. **No one can mint, freeze or seize anyone's funds**, including Unbrowse. There is no admin and no privileged action: the pool the burn and bond swaps go through is named at deployment and never changes, and a site claims its domain's escrow with a **DNSSEC** proof (`claimEscrow`), with no one binding domains by hand.

## In the contract since 1 November 2026

unbrowse-core's main branch now carries a new deployment of the contracts (Settlement v2). It isn't deployed on Arc yet. `LeanSettlement` is immutable, so peers move to it by choice. It adds:

* **Listing without gas.** Listings are signed and spread peer to peer, and only Merkle roots go on chain (`postRoot`, posted by the reserve's poster once an hour or by a node itself). A listing reaches the chain only when the first claim shows it (`Listings.showAndClaim`). There is no `listEntry`.
* **The free-failure cap** (`FailureCap`): failed lines are free within a quarter of max(n, 20) lines a payer made over 30 epochs, and pay in full past it (R4.20 to R4.25).
* **Stake on routes and the route pool:** `stakeOn`, the 70/30 split of the contributor share, checks and lapses, cooling, delegation (`RouteStakes`).
* **Fraud proofs** (`FraudCourt`): commit and reveal for two signed recipes, credential leaks proven with a zero-knowledge proof, and skills whose recipe calls a website; capped backing forfeits, the accident vote, the reporter's share and marks; takedown of a leaked recipe.
* **`leave()`**, which returns the bond 30 epochs after the wallet stops listing.
* **Skill-call splits:** 90% to the author, 5% to the platform and 5% burned, with nothing to a site.
* **Who claims:** each payee claims its own lines first; if it hasn't by half the window, the payer's node claims them as a backstop, which pays a lister with no gas.
* **The site escrow wait** set at deployment (`escrow.wait` is still open in the protocol).
* **A mainnet guard:** a mainnet deployment must name the existing UNB, pool and USDC, and makes none of its own.

## Not yet in the contract

* **Pay on fetch** for a payer with no deposit (R4.30).
* **Site policy, execute lines, capacity, a moved identity, the reserve's repayment of the root poster, and bounties.**
* **Keys the wallet granted signing listings,** and a line paid from the wallet's deposit counting as the wallet's check (spec §76.2): in progress.

## Which chain

The chain sits **under** every node, run by its own validators, not by Unbrowse. Unbrowse runs no server on the settlement path. If the chain were compromised, settlement would be too, and new-route lookups that need a voucher check; calls to routes a node already holds go straight to the site and keep working. The contract can be redeployed to another chain. (This is stated plainly, not claimed solved.)

Related: [Payments and UNB](../concepts/payments-and-unb.md) · [Decentralised by design](../concepts/decentralised.md).

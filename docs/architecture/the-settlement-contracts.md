# The settlement contracts

`unbrowse-settlement/` — the on-chain ledger that pays contributors and holders. One contract, `Settlement.sol`, with the money-sensitive arithmetic machine-checked in Lean (`formal/` in the papers repo, dozens of theorems).

## What it does

Nodes don't settle every call on chain — that would be slow and costly. Instead:

* An agent **deposits** UNB it can spend, and **authorises** its agent key up to a cap and an expiry (`authorizeAgent`).
* Calls are paid off-chain with **signed vouchers**. A node collects the vouchers it was paid and the poster batches them per **epoch** (`postEpoch`), committing the batch as Merkle roots (`postRoots`).
* A council **approves** an epoch (`approveEpoch`) after a challenge window; a provably bad epoch can be **voided** (`voidEpoch`).
* A contributor **claims** what an approved epoch owes it with a Merkle proof (`claim`). The Lean proofs include that a voucher can never be paid twice.
* Withdrawals are two-step (`requestWithdraw` then `withdraw`) so balances can't be pulled mid-settlement.

## What it enforces, and what it doesn't

The contract enforces what it can **see**: only signed, well-formed vouchers within a spender's authorised cap and window are paid, and a claim needs a valid proof against an approved root. It does **not** judge whether a route's *answer* was correct — no one re-runs calls on chain. Bad-but-well-formed data is caught off-chain by callers' checks and ratings, not here. Only **provable fraud** (two conflicting signed statements, or a listed route that contains a credential) forfeits the contributor's pledge, which is burned.

## No owner

The contract has **no owner and no admin keys**. Nobody can freeze a wallet or seize funds, including Unbrowse. The roles it does name (a poster that batches vouchers, a council that approves epochs) can act only within the rules above; they cannot mint, take or freeze balances.

## Which chain

The chain sits **under** every node, run by its own validators, not by Unbrowse — today, Arc. Unbrowse runs no server on the settlement path. If the chain were compromised, settlement would be too, and new-route lookups that need a voucher check; calls to routes a node already holds go straight to the site and keep working. The contracts can be redeployed to another chain. (This is stated plainly, not claimed solved.)

Related: [Payments and UNB](../concepts/payments-and-unb.md) · [Decentralised from launch](../concepts/decentralised.md).

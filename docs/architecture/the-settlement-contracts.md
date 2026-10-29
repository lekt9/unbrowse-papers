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

**No one can mint, freeze or seize anyone's funds** — not the admin, the poster, the council or Unbrowse; the contract has no such power. The roles it names are bounded: the **poster** batches vouchers, the **council** co-signs an epoch and can void a bad one before claims open, an **arbiter** rules on disputes, and an **admin** can only rotate those operational roles and tune bond and challenge sizes — and only through a **7-day timelock**. The split, the 10% network cap, the 30% website cap and the vesting rules are **constants** no role can change.

This is the **Phase 1** contract (it matches the Phase 1 spec and economy §1). The papers' lean design (notes §27) is the mainnet direction: a fully **immutable** contract with no admin and no council, where payees claim directly and nothing is posted per epoch. Today's contract is the pilot step toward it, not that end state — the docs say which is which rather than claim the goal as the present.

## Which chain

The chain sits **under** every node, run by its own validators, not by Unbrowse — today, Arc. Unbrowse runs no server on the settlement path. If the chain were compromised, settlement would be too, and new-route lookups that need a voucher check; calls to routes a node already holds go straight to the site and keep working. The contracts can be redeployed to another chain. (This is stated plainly, not claimed solved.)

Related: [Payments and UNB](../concepts/payments-and-unb.md) · [Decentralised from launch](../concepts/decentralised.md).

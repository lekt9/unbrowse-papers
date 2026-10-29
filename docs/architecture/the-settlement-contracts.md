# The settlement contract

`unbrowse-settlement/`: the on-chain ledger that pays contributors and servers. The contract in the code today is **`LeanSettlement`**, the one the node embeds and deploys.

> **Built versus design.** `LeanSettlement` implements an earlier design: deposits and fees in UNB, split 60% contributor, 30% website, 10% holders, with a pledge per entry. The current design (`papers/`, `protocol/`) pays fees in **USDC**, split 55% contributor, 30% website, 5% serving node, 5% platform and 5% bought and burned as UNB, with **one UNB bond per wallet**. This page describes the code as it is; [Payments and UNB](../concepts/payments-and-unb.md) describes the design. The contract has not yet been updated to it. Its money-sensitive arithmetic is machine-checked in Lean (`formal/` in the papers repo).

> The repo also carries an older `Settlement.sol` (a Phase-1 design with epochs, a poster and a council). It is **superseded** by `LeanSettlement` and kept only for reference. Everything below describes `LeanSettlement`, which is what ships.

## What it does

Nodes don't settle every call on chain — that would be slow and costly. Instead:

* A payer **deposits** UNB it can spend, and **authorises** its agent key up to a per-epoch cap and an expiry (`authorizeAgent`); it can **revoke** it.
* Calls are paid off-chain with **running vouchers** the agent signs (EIP-712). Each voucher's `receiptsRoot` covers every receipt line so far, so the latest voucher proves every line before it.
* A payee **claims directly**: it presents a passed receipt line with its Merkle proof and the agent's voucher signature, and is **paid from the payer's deposit at once**. There are **no epochs to post**, no poster and no council — the epoch is only a clock, for withdrawal delays and unbonding.
* Withdrawals are two-step and delayed (`requestWithdraw` then `withdraw`), so a payer can't leave ahead of vouchers it has signed; `spendable()` gives route servers the credits net of pending withdrawals.

Each paid call splits **60% to the contributor** who learned the entry, **30% to the website** (held in escrow, released to the domain's bound owner), and **10% to the holders** that served it.

## Stake gates capacity, never earnings

Listing an entry (`listEntry`, `setFee`) and holding a route (`holdRoute`) each lock a **pledge** (`pledge`): a pledge limits **how many** entries an identity may list and how many routes it may hold — it plays **no part in what a claim pays**. Unpledging unbonds over a delay (`requestUnpledge`, `unpledge`, `release`). Everything you earn is yours.

## What it enforces, and what it doesn't

The contract enforces what it can **see**: a credit moves only against a voucher the payer's agent signed, within the agent's cap and the payer's balance, and a claim needs a valid Merkle proof. It does **not** judge whether a route's *answer* was correct — no one re-runs calls on chain. Bad-but-well-formed data is caught off-chain by callers' checks and ratings.

## No owner, immutable

`LeanSettlement` is **immutable** — no owner, no council, no admin over funds, and no upgrade. Its parameters (the UNB token, epoch length, pledge floors, unbonding delay) are set once in the constructor and never change. **No one can mint, freeze or seize anyone's funds**, including Unbrowse. The one privileged action is an **immutable, devnet-only** `bindDomain`: on a devnet the admin binds a domain to its owner by hand, which **DNSSEC** replaces on mainnet. It cannot touch a balance.

Not yet built in this contract (and noted in its source): the starter pledge and trial credits, the ERC-8004 identity and reputation registries, forfeiture for provable fraud, and the DNSSEC domain proofs.

## Which chain

The chain sits **under** every node, run by its own validators, not by Unbrowse. Unbrowse runs no server on the settlement path. If the chain were compromised, settlement would be too, and new-route lookups that need a voucher check; calls to routes a node already holds go straight to the site and keep working. The contract can be redeployed to another chain. (This is stated plainly, not claimed solved.)

Related: [Payments and UNB](../concepts/payments-and-unb.md) · [Decentralised from launch](../concepts/decentralised.md).

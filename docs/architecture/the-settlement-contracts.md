# The settlement contracts

> **In 30 seconds:** `LeanSettlement` (`unbrowse-settlement/`, Settlement v2 on `unbrowse-core` `main`) is an immutable suite of smart contracts on Arc — no owner, no admin key, no upgrade proxy. Callers deposit **USDC**, sign off-chain EIP-712 running vouchers per call, and payees batch-claim directly from deposits while `RouteStakes` and `FraudCourt` manage proportional route stakes and objective fraud proofs.

---

## The contract suite (Settlement v2)

```mermaid
flowchart LR
  USDC["USDC (Arc native + gas)"] --> SET["LeanSettlement<br/>Deposits · Agent keys · Batch claims<br/>55 / 30 / 5 / 5 / 5 split · Site DNSSEC escrow"]
  SET --> LST["Listings<br/>Hourly Merkle roots (postRoot)<br/>First claim reveals listing (0 gas to list)"]
  SET --> RS["RouteStakes<br/>Proportional route stake (stakeOn)<br/>30% verifier pool · counts once checked, no lapse (§91) · own stake only, no delegation (§89)"]
  RS --> FC["FraudCourt<br/>Commit-reveal fraud proofs · ZK leak verifier<br/>25% reporter reward · 7-epoch accident jury"]
  SET --> POOL["UNB Pool<br/>5% buy-and-burn<br/>50% payout bond top-up"]
```

| Contract | Responsibility |
| --- | --- |
| **`LeanSettlement`** | Holds payer USDC deposits, enforces delegated `authorizeAgent` caps/expiries, verifies EIP-712 voucher signatures, splits fees `55 / 30 / 5 / 5 / 5`, manages 14-epoch claim vesting, and releases website escrow via DNSSEC. |
| **`Listings`** | Stores hourly Merkle roots (`postRoot`) over signed off-chain listings. A listing is revealed on chain only when its first paid claim is submitted (`showAndClaim`), so listing a route costs the builder **0 gas**. |
| **`RouteStakes`** | Tracks each wallet's refundable UNB bond, proportional stake per route (`stakeOn(route, amount)`), 30-epoch cooling windows, 4-epoch check liveness, delegator shares, and each route's 30% verifier pool via an $O(1)$ accumulator. |
| **`FraudCourt`** | Verifies commit-reveal proofs for equivocation, zero-knowledge credential leaks, and mislabelled website skills; pays `25%` of the fraudster's own bond to the first prover and burns `75%`. |
| **`FailureCap`** | Tracks each payer's free failures (`≤ 25%` of $\max(n, 20)$ paid lines over 30 epochs); beyond the cap, failed lines settle as passed lines. |

---

## Off-chain vouchers, on-chain batch settlement

Settling every sub-cent API call in its own transaction would be slow and wasteful. Instead:

1. **Deposit & authorise once:** A payer deposits USDC and authorises its node's spending key (`authorizeAgent`) with a per-epoch cap and expiry.
2. **Sign running vouchers off chain:** Each passed fetch appends a receipt line to the payer's Merkle tree and produces a signed EIP-712 voucher (`receiptsRoot` + cumulative total).
3. **Claim in batches (`claimBatch`):** Contributors and seeders submit passed receipt lines with their Merkle proofs and are paid immediately from the payer's deposit. If a contributor hasn't claimed by half the window, the payer's node submits the claim as a backstop so builders with zero gas still get paid.

---

## Immutable by construction

* **Zero admin keys:** Parameters (token addresses, fee shares, epoch length, vesting/unbonding delays) are fixed in the constructor. Nobody — including Unbrowse — can pause the contract, mint UNB, or touch balances.
* **Machine-checked arithmetic:** Conservation of funds, double-claim prevention, wash-trade bounds (`Unb.wash_never_free`), free-failure bounds (`free_failures_bounded`), and proportional pool distribution (`UnbVerify`) are proved in Lean 4 (`formal/`, 421 theorems).

Related: [How the chain and the nodes work together](../concepts/chain-and-nodes.md) · [Payments and UNB](../concepts/payments-and-unb.md).

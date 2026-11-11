# The settlement contracts

> **In 30 seconds:** The settlement suite (`unbrowse-settlement/`) is a set of immutable smart contracts on Arc with zero owner keys, zero pause switches and zero upgrade proxies. Callers deposit **USDC** and sign off-chain `EIP-712` vouchers per fetch; payees batch-claim directly against deposits; and each passed fetch splits **65 / 30 / 5**, paying verified prior stakers in USDC and buying staked route coins for the caller. Route coins ship as a new deployment that nodes adopt voluntarily alongside the live v2 Settlement contract.

---

## Contract architecture

```mermaid
flowchart LR
  USDC["USDC (Arc native + gas)"] --> SET["Settlement<br/>Deposits · spending caps · batch claims<br/>65 / 30 / 5 split · failure cap · domain escrow"]
  SET --> LST["Listing roots<br/>Hourly Merkle roots (postRoot)<br/>Lazy first-claim credit (0 gas to list)"]
  SET --> RC["Route coins<br/>One ERC-20 clone per body · Clank curve<br/>staking"]
  BT["Bounties<br/>Price-capped UNB limit orders"] --> RC
  SET --> POOL["Public UNB pool (adapter)<br/>5% epoch burn · automatic fetch coin buys"]
  SET --> DOM["Domains<br/>DNSSEC domain proofs · site policies"]
```

| Contract | Responsibility |
| --- | --- |
| **Settlement** | Holds USDC deposits indexed by `agentId`, enforces `authorizeAgent` epoch budgets and block expiries, verifies `EIP-712` voucher proofs, splits passed lines **65 / 30 / 5** (route, website escrow, burn), enforces the rolling free-failure cap (`≤ 25%` of `max(n, 20)` paid lines over 30 epochs), and releases domain escrow via DNSSEC or `Domains`. |
| **Listing roots** | Anchors batched Merkle roots (`postRoot`) over off-chain signed listings. Individual listings hit chain state lazily on their first paid claim (`0 gas` to publish), with `correctCredit` allowing earlier-root proofs within the finality window. |
| **Route coins** | Deterministic `CREATE2` clones of OpenZeppelin `ERC20` (`1,000,000,000` fixed supply, zero admin hooks), paired with an ownerless Clank constant-product curve against UNB, a 5-minute decaying snipe tax, a curve that is the coin's permanent market (no graduation and no pool), and an `O(1)` accumulator staking contract with holder-chosen exit delays. |
| **Bounties** | Escrows UNB limit orders for missing sites, filling up to the sponsor's max coin price upon sponsor confirmation (50/50 split) or organic paid calls (capped at 5% of line USDC), and refunding unused UNB after expiry. |
| **Domains** | Binds a domain to a payout wallet by DNSSEC proof alone (a domain without DNSSEC cannot be bound until it enables it) and stores verified domain policies (fee floors, delistings, declared API hosts). |

Arc's canonical infrastructure handles everything else: `ERC-8004` IdentityRegistry, native six-decimal USDC (`ERC-20` + `ERC-3009`), `Permit2`, `Multicall3From`, and UNB's public v4 pool accessed via `V4UnbPool`.

---

## Off-chain vouchers, asynchronous batch settlement

Writing an on-chain transaction for every sub-cent API fetch would add latency and gas overhead. Unbrowse keeps the hot path completely off chain:

1. **Deposit & scope once:** Deposit USDC and authorise your node's spending key (`authorizeAgent`) with an epoch cap and block expiry.
2. **Sign cumulative vouchers off chain:** Each fetch adds a leaf to your local receipt Merkle tree and signs a running `EIP-712` voucher; the next voucher records whether the mechanical check passed.
3. **Settle in batches (`claimBatch`):** Payees submit receipt proofs to collect USDC while atomically swapping the remaining supply share to buy and stake route coins for the caller. If a line goes unclaimed past half the window, the caller's node settles it (`showAndClaim`) so gasless listers never miss pay.
4. **Pull-based staker claims:** Verified stakers withdraw accrued USDC whenever convenient against epoch roots, avoiding loops over holders.

---

## Immutability and verification status

* **Zero admin keys:** Fee shares, withdrawal delays, escrow waits and failure caps compile as immutable constants; nobody, Unbrowse included, can pause contracts, mint UNB or alter splits.
* **Bytecode verification on startup:** Nodes verify every contract in their configured deployment against expected runtime bytecode on Arc before trusting it, migrating to new deployments strictly by operator choice.
* **Verification status:** Core conservation and failure-cap bounds (`UnbLaunch.free_failures_bounded`, `UnbLaunch.reserve_outflow_le_allocation`) are machine-checked in Lean 4 (`formal/`), while the route-coin curve and staking contracts are specified in Quint (`arxiv/anc/coins.qnt`) and await final cleanup of legacy branch imports, formal proof and external audit before opening.

Related: [How the chain and the nodes work together](../concepts/chain-and-nodes.md) · [Payments and UNB](../concepts/payments-and-unb.md).

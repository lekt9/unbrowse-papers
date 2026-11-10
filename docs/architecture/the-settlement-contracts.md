# The settlement contracts

> **In 30 seconds:** The settlement contracts (`unbrowse-settlement/`) are an immutable suite on Arc: no owner, no admin key, no upgrade proxy. Callers deposit **USDC** and sign off-chain EIP-712 running vouchers per call; payees claim directly from deposits; each passed fetch splits **65 / 30 / 5** and buys the route's coin for its payer, staked. Route coins ship as a new deployment that nodes move to by choice; the Settlement v2 already deployed keeps paying under its earlier rules.

---

## The contract suite

```mermaid
flowchart LR
  USDC["USDC (Arc native + gas)"] --> SET["Settlement<br/>Deposits · agent keys · claims<br/>65 / 30 / 5 split · free-failure cap · site escrow"]
  SET --> LST["Listing roots<br/>Hourly Merkle roots (postRoot)<br/>First claim shows a listing (0 gas to list)"]
  SET --> RC["Route coins<br/>One coin per entry · curve against UNB<br/>staking · graduation"]
  BT["Bounties<br/>UNB limit orders"] --> RC
  SET --> POOL["UNB pool (via adapter)<br/>5% buy-and-burn · fetches buy coins"]
  SET --> DOM["Domains<br/>HTTP domain proofs · site policy"]
```

| Contract | Responsibility |
| --- | --- |
| **Settlement** | Holds payer USDC deposits keyed by `agentId`, enforces `authorizeAgent` caps and expiries, verifies EIP-712 voucher signatures, splits each passed line **65 / 30 / 5** (route, website escrow, burn), applies the free-failure cap (`≤ 25%` of max(n, 20) paid lines over 30 epochs), holds site escrow and releases it to a domain proven by DNSSEC or by HTTP witnesses. |
| **Listing roots** | Stores Merkle roots (`postRoot`) over signed off-chain listings. A listing is shown on chain only when its first paid claim is submitted, so listing a route costs **0 gas**; `correctCredit` may show an earlier root within the credit window. |
| **Route coins** | One coin per entry, a clone of OpenZeppelin's ERC-20 at an address derived from the entry's hash, with a fixed supply of 1,000,000,000 and no owner, mint, burn or pause. A constant-product curve against UNB built from Clank's launch contracts, a snipe tax in the first 5 minutes, and graduation into a full-range pool in Arc's Uniswap v4 PoolManager whose position is locked forever. Each coin's staking contract holds stakes with their exit delays and pays holders through one running sum. |
| **Bounties** | Holds posted UNB bounties, releases them by the poster's confirmation or by use (at most 5% of each counting line's USDC), buys within the poster's limit price, and returns what no entry used. |
| **Domains** | Binds a domain without DNSSEC to a wallet by drawn HTTP witnesses, and holds each site's policy: a fee floor, a delisting, its hosts. |

Arc's own contracts carry the rest: the ERC-8004 IdentityRegistry for identities, USDC (ERC-20 and ERC-3009) for money and gas, Permit2 for approvals, and Multicall3From for batched writes. UNB trades in its existing v4 pool, which the contracts reach through the `V4UnbPool` adapter.

---

## Off-chain vouchers, on-chain batch settlement

Settling every sub-cent API call in its own transaction would be slow and wasteful. Instead:

1. **Deposit & authorise once:** A payer deposits USDC and authorises its node's spending key (`authorizeAgent`) with a per-epoch cap and an expiry in blocks.
2. **Sign running vouchers off chain:** Each fetch appends a receipt line to the payer's Merkle tree and produces a signed EIP-712 voucher (`receiptRoot` + cumulative total); the next voucher marks whether the call passed.
3. **Claim in batches (`claimBatch`):** Payees submit receipt lines with their Merkle proofs and are paid from the payer's deposit in the same transaction that swaps the route's remainder to UNB and buys the coin for the payer. If a line isn't claimed by half the window, the payer's node claims it as a backstop, so a lister with zero gas is still paid.
4. **Holders claim when they choose:** Staked holders' USDC earnings are claims against each epoch's Merkle root; the contract never loops over holders.

---

## Immutable by construction

* **Zero admin keys:** Fee shares, the withdrawal delay, the escrow wait and the free-failure cap are fixed when the contracts deploy. Nobody, Unbrowse included, can pause the contracts, mint UNB, change a split or touch balances.
* **A new deployment to change the rules:** route coins themselves arrive this way. The node checks that every contract of the deployment it uses holds the code of its own build before it trusts it.
* **Machine-checked arithmetic:** Free-failure bounds (`UnbLaunch.free_failures_bounded`) and the reserve's outflow cap (`UnbLaunch.reserve_outflow_le_allocation`) are proved in Lean 4 (`formal/`). The node's route-coin contracts still carry parts of the earlier design (a coin expiry, a hand-rolled ERC-20, imports of the bond and route stakes) that are still to be removed.

Related: [How the chain and the nodes work together](../concepts/chain-and-nodes.md) · [Payments and UNB](../concepts/payments-and-unb.md).

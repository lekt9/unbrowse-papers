# Building on Arc's standards: what to adopt, in what order

28 October 2026 · Lewis Tham · Planning note, not a spec change

The spec already decides what the protocol uses on Arc: EIP-712 running vouchers (§6.2, §27.1), ERC-8004 identity, metadata, agent wallets and Reputation (§25.4), writes paid in UNB through relayers (§24.3), and sponsored first writes through EIP-7702 (§25.1). `arc-integration.md` §2–§3 records the chain facts. The code has built almost none of it. Everything runs on stock Anvil at chain ID 31337, and Arc appears only as `arc_testnet` in `foundry.toml` and as "on Arc this moves to…" comments.

This note is the build order. Each step names the standard, what changes in the code, and the tests that prove it. Three points need an owner decision; they are collected at the end.

Sources: `arc-facts.md` (primary sources, 16 Oct), re-checked on 28 Oct against docs.arc.io (EVM differences, contract addresses, agentic economy) and the ERC-8004 text at eips.ethereum.org/EIPS/eip-8004 (still Draft).

## What the code does today, against Arc

| Area | Today | Arc's rule or standard | Breaks on Arc? |
|---|---|---|---|
| On-chain voucher | EIP-712, domain `Unbrowse Settlement` v1 (`LeanSettlement.sol:184`) | EIP-712 | No. Keep |
| Node-to-node voucher | keccak of a newline-joined string, signed as a raw prehash; float amount as text; no chain ID or contract (`unbrowse-node/app/src/network.rs:132`) | EIP-712 | Replayable across chains and deployments. It also pays nobody: see step 1 |
| Log reads | `get_logs` from the deployment block to head, unpaged (`chain.rs:308, 701, 712, 757`) | `eth_getLogs` capped at 10,000 blocks | Yes, about 85 minutes after deploy at 0.51 s blocks |
| Fees | alloy's estimate: twice the base fee plus the tip | `maxFeePerGas` ≥ 20 Gwei, or the transaction is dropped with no receipt | No: Arc's base fee never falls below 20 Gwei, so the estimate clears the floor |
| Dev chain | stock `anvil`, chain 31337 (`chain.rs:104, 137`) | `arc-anvil --network arc` (Arc Foundry); stock Anvil can't reproduce the blocklist, precompiles or value rules | Tests pass on rules Arc doesn't follow |
| Test keys | Anvil's mnemonic | Index 1 (`0x7099…79C8`) is blocklisted on Arc testnet | Yes, for any test that uses account #1 |
| EVM target | `cancun`, solc 0.8.28 | Osaka baseline | No, but we can't use what Osaka adds |
| Identity | Settlement keyed by `address`; discovery from a shared folder (`network.rs:8`) | ERC-8004 IdentityRegistry, live on mainnet | Not built |
| Ratings | None | ERC-8004 ReputationRegistry | Not built |
| Writes | The writer's own key pays the gas | Gas is USDC; ERC-4337 (EntryPoint v0.6, v0.7) and EIP-7702 both supported | Every writer needs USDC, against §24.3 |
| UNB decimals | `chain.rs` fixes 18 | The launchpad's token decides | Unknown until launch |

## Order

### 0. One network table, and Arc's toolchain

Everything later depends on the node knowing which chain it is on.

- **A network table**, in one module: `devnet`, `arc-testnet` (5042002) and `arc-mainnet` (5042). Each entry holds the chain ID, RPC URLs and the addresses we use but don't deploy: USDC `0x3600…0000`, the three ERC-8004 registries, EntryPoint and Permit2. `Deployment` records which network it belongs to. Nothing outside the table names an address.
- **Paged log reads.** One helper reads any filter in windows of at most 10,000 blocks and retries `-32014` near the head after a backoff. All four unpaged `get_logs` calls use it. This is the one item that breaks today, and it is independent of everything else.
- **Fee floor: nothing to build.** alloy's default estimate is twice the base fee plus the tip, and Arc's base fee is at least 20 Gwei, so every estimate clears the floor. Only a hand-set fee could fall under it.
- **Arc Foundry.** `chain.rs` runs `arc-anvil --network arc`. Contract tests run under `arc-forge`. CI installs `circlefin/arc-foundry`.
- **Fork Arc testnet for the devnet and the tests.** The ERC-8004 registries, EntryPoint and Permit2 then sit at their real addresses, and we test against Circle's deployed code instead of our copy of it. Vendor the ERC-8004 reference contracts only for an offline fallback.
- **Test keys.** Derive test accounts from our own mnemonic, never Anvil's.
- **EVM target.** Move to `osaka` once Arc Foundry's pinned solc supports it. Bump solc from 0.8.28 if needed, and rerun the gas snapshot.
- **Decimals.** Read UNB's `decimals()` at deploy and stop hard-coding 18.

Tests: `a_log_read_longer_than_the_cap_pages`, `the_devnet_refuses_a_value_send_to_zero` (proves Arc's rules are really in force).

### 1. One EIP-712 voucher everywhere

`network.rs` signs a second, homemade voucher for remote calls. The spec has one voucher, the running voucher (§6.2, §27.1), already EIP-712 on-chain.

- The serving node verifies the same `Voucher` struct under Settlement's EIP-712 domain: name, version, chain ID, verifying contract. It recomputes `voucherDigest` locally with alloy's `sol!` typed-data support, so verifying costs no RPC call.
- Before serving, it checks on-chain that the agent key is authorised with cap and expiry (`agentOf`) and that the payer's deposit covers the price (`spendable`), as §6.3 says.
- Delete `voucher_hash`, the float amount and the separate nonce. The running voucher's `cumulative` and `receiptsRoot` replace them.

Tests: `a_voucher_signed_for_another_chain_is_refused`, `a_voucher_signed_for_another_settlement_is_refused`, `the_node_and_the_contract_agree_on_a_digest` (a property test over random vouchers, node digest equal to `voucherDigest`).

Small, self-contained, and the only current weakness that touches money. Ship it first after the log fix.

**Found while building it: a remote call pays nobody.** The per-call voucher is checked, then dropped. The serving node writes the call as a receipt under its own agent key (`api.rs`, `serve_remote_call`), so claiming it would draw on the server's own deposit. The calling node writes its receipt against `remote:<entry id>`, which is no listed entry. So step 1 has two parts:

- **1a (done on branch `arc-standards`, `bfcbc26`):** the per-call voucher is EIP-712 under Settlement's domain, as its own `RemoteCall` type, with an integer amount. The serving node checks it pays for the entry being called, and refuses a nonce it has already served.
- **1b (done on `arc-standards`, `a503f2b`):** remote calls are paid by the caller's running voucher, from the caller's deposit (§27.1 step 5).
  - The caller's line names the served entry and the serving node as holder. A passed line goes to that node with its proof, and the node checks it and claims it in its next batch.
  - The caller's own claims also carry these lines. Only the caller always holds the latest voucher, and a payee holding an older one is refused once later lines exceed that voucher's `cumulative`.
  - A line's holders are fixed the first time a voucher covers it, so it can't hash two ways and be claimed twice.
  - Open: a payer that is served and never sends the line pays nothing. §27.3's answer is reputation, and serving nodes don't yet track payers who owe a line.

### 2. ERC-8004 identity, as §25.4 defines it

Use Circle's deployed IdentityRegistry. Never deploy our own on Arc.

- **One identity per wallet.** On first run the node calls `register(agentURI, metadata)` with `unbrowse.addrs` (today the HTTP endpoint; libp2p addresses when they exist), `unbrowse.peerId` once libp2p lands, and `unbrowse.version`. The `agentId` comes from the `Registered` event.
- **Registration file** (`agentURI`), per the EIP's `registration-v1` type: `name`, `description`, `image`, `services` (the node endpoint and, optionally, its MCP endpoint), `registrations` (`eip155:5042:<IdentityRegistry>`), `supportedTrust: ["reputation", "crypto-economic"]`. It is served by the node itself or pinned to IPFS. Decide which in the build.
- **Settlement keyed by `agentId`.** Deposits, agent keys and pledges move from `address` to `agentId`. Payouts go to `getAgentWallet(agentId)`, which ERC-8004 clears when the identity is transferred, so a sold identity's earnings don't follow it by accident. This is a contract change, so it means a new deployment; nothing is live yet, so the cost is only code.
- **Discovery from the chain.** `network.rs` reads `MetadataSet` events through the paged reader from step 0, keyed by `unbrowse.addrs`, and drops the shared-folder mechanism outside devnet.

Tests: `a_new_node_registers_once`, `a_payout_goes_to_the_agent_wallet_not_the_caller`, `a_transferred_identity_pays_nobody_until_its_wallet_is_reverified`, `a_node_is_found_from_chain_metadata_alone`.

### 3. Every write paid in UNB: ERC-4337 with EIP-7702, not a custom relayer

§24.3 says every protocol write goes through a relayer and is paid in UNB, so writers never hold USDC. A relayer built for our own contracts can't do this. The ERC-8004 writes in steps 2 and 4 (`register`, `setMetadata`, `giveFeedback`) go to Circle's registries, which read `msg.sender` and won't trust our forwarder. `giveFeedback` must come from the payer's own account, or the registry's rule against owners rating their own agents means nothing. Check the deployed registry code to confirm it has no ERC-2771 support before building.

So use what Arc documents for sponsored transactions:

- **EIP-7702.** Each node's identity wallet and agent keys delegate to a standard ERC-4337 account implementation. They stay plain EOAs to everything else, and §2's EOA-only constraints still hold.
- **A UNB paymaster.** It pays the USDC gas and charges the writer UNB at cost plus the margin (§24.3, proposed 10%). Its EntryPoint deposit is in 18-decimal native USDC. Each relayer node deploys the same immutable paymaster code and funds its own deposit, and clients take the cheapest quote. That keeps relaying permissionless and lets relayers compete only on margin, as §24.3 asks.
- **Pricing.** Until the pool exists, the paymaster prices UNB at a fixed rate set per network. Once the pool exists, at its TWAP (§4 of `arc-integration.md`).
- **Batching.** The 4337 account batches calls, so approve-and-deposit, or a whole `claimBatch` plus ratings, is one user operation. Permit2 is then unnecessary for deposits.
- **Sponsored first writes (§25.1, §26.2).** The same paymaster sponsors an identity's first 3 writes (register, set metadata, first deposit) from the onboarding budget, with no UNB charged. Gas Station is the fallback if Circle supports it on Arc mainnet for EOAs delegated through 7702. Not confirmed.

Tests: `a_writer_with_no_usdc_can_register_list_and_claim`, `the_paymaster_charges_unb_at_its_quoted_rate`, `the_first_three_writes_are_free_and_the_fourth_is_not`, `a_rating_arrives_from_the_payers_own_account`.

The largest step. It replaces "the writer's key pays the gas" in every send in `chain.rs`.

### 4. Reputation bound to receipts (§25.4, §27.1 step 4)

- `giveFeedback(agentId, value, 0, "verdict", routeId, endpoint, feedbackURI, feedbackHash)`, sent from the payer's account through step 3. `feedbackHash` commits to the receipt line that was paid. `tag1` is `verdict` or `replay`; `tag2` is the route ID.
- **Value encoding.** `value` is `int128` with `valueDecimals`. Use 0 or 1 (failed, passed) with 0 decimals, so `getSummary` gives a pass count directly. A 0–100 score is the alternative.
- **Indexers** ignore feedback whose `feedbackHash` matches no claimed receipt line. They read `NewFeedback` through the paged reader.

Tests: `feedback_with_no_paid_receipt_is_ignored`, `an_owner_cannot_rate_its_own_route` (the registry's rule, checked against the forked deployment).

**Cost problem (owner decision 2).** §27.1 says every paid use leaves a rating. A `giveFeedback` costs at least an ordinary write, about $0.001–0.006 on Arc, against a detail fee of about $0.0001 (§27.8). That makes rating each use 10–60 times the price of the use.

## Not in this plan

- **Gateway and CCTP** remain optional funding from other chains (§6.2). They wait on the pool and the USDC-to-UNB path.
- **ERC-8183** is testnet-only and fits no part of the design (`arc-integration.md` §2).
- **The ERC-8004 ValidationRegistry** was removed by §27.5.
- **DNSSEC domain proofs and the immutable `admin` in LeanSettlement** are §6.1 and §27.8 work, not Arc standards.
- **Private payments** (§31) come after the pilot.

## For the owner

1. **x402 at the node's edge?** §8.1 rules out an Unbrowse x402 service, and that stands. A different question: should a node answer an unpaid detail fetch with an HTTP 402 in x402's format and accept the EIP-712 running voucher (step 1) as the payment payload? Any x402-speaking agent could then find the price and pay, while the money stays UNB vouchers on Settlement. x402's `exact` scheme uses EIP-3009 on the token, which UNB won't have, so this needs a scheme of our own. Check how x402 registers new schemes first. Proposed: yes, after step 1. Low cost, and it puts us on the wire format Arc's agent tooling speaks.
2. **Ratings per use, or per payer, route and epoch?** Proposed: one `giveFeedback` per payer, route and epoch, with `value` the epoch's pass count and `feedbackURI` listing the receipt lines behind it. Its `feedbackHash` commits to those lines' root. A rating still can't exist without paid receipts, and it costs one write a day per route a payer uses, not one per call. This amends §27.1 step 4.
3. **Epoch clock.** `arc-integration.md` §3 says to count epochs in block numbers because Arc's timestamps are only non-decreasing. LeanSettlement uses `block.timestamp / epochLength`. Proposed: keep timestamps. Non-decreasing is enough for 24-hour epochs and withdrawal delays, while block time drifts (0.48 s testnet, 0.511 s mainnet observed), so a block-counted "day" isn't one. Use block numbers only to order events. This corrects that line of the note.

## Effort, roughly

| Step | Size | Depends on |
|---|---|---|
| 0. Network table, paged logs, fee floor, Arc Foundry, test keys | Small to medium; the paged reader alone is small | Nothing |
| 1. One EIP-712 voucher | Small | 0's network table |
| 2. ERC-8004 identity, Settlement keyed by `agentId` | Medium; new deployment | 0 |
| 3. 4337 + 7702 with a UNB paymaster | Large | 0; needed before 2 and 4 run without USDC |
| 4. Reputation | Small once 3 exists | 2, 3, owner decision 2 |

Steps 2 and 4 can be built and tested on the forked devnet with funded test keys before step 3 lands. Step 3 is what makes them run on Arc without USDC.

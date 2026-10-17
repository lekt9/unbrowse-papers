# Arc (Circle L1) — cited technical fact sheet

Compiled 2026-10-16. Primary sources only: docs.arc.io, arc.io, circle.com, developers.circle.com, github.com/circlefin, plus live reads from Circle's public mainnet RPC (`https://rpc.mainnet.arc.io`, marked **[observed]**).

docs.arc.io and developers.circle.com pages were fetched as their raw `.md` variants (append `.md` to any cited docs URL). Litepaper = `https://6778953.fs1.hubspotusercontent-na1.net/hubfs/6778953/Arc%20Litepaper%20-%202025.pdf` (linked from arc.io/litepaper), abbreviated **[LP]**.

Labels:
- **CONFLICT**: two primary sources disagree; both are recorded.
- **UNCONFIRMED**: no primary source found.
- **DERIVED**: my inference from primary material; the reasoning is stated.

---

## 1. Consensus and finality

- Consensus engine: **Malachite**, an open-source Rust implementation of Tendermint BFT (repo circlefin/malachite, Apache-2.0). It runs a permissioned Proof-of-Authority (PoA) validator set. [https://docs.arc.io/arc/concepts/consensus-layer] [https://github.com/circlefin/malachite]
- Two-layer design: Malachite orders and finalizes blocks; **Reth** executes them (EVM, state root). [https://docs.arc.io/arc/concepts/system-overview] [https://docs.arc.io/arc/concepts/execution-layer]
- Block pipeline: Propose → Pre-vote → Pre-commit (>2/3) → Commit. The proposer rotates. Safety holds with <1/3 faulty validators; liveness needs >2/3 online and honest. [https://docs.arc.io/arc/concepts/consensus-layer]
- Validator properties stated in the docs: SOC 2 certified, geographically distributed, rotating proposer, uptime SLAs, "selected, known institutions with compliance obligations". [https://docs.arc.io/arc/concepts/consensus-layer]
- Validator selection criteria "include but are not limited to: proven history of operational resilience, uptime guarantees, regulatory compliance, and security practices". [LP]
- Founding validator cohort, announced 2026-08-05: BlackRock, DTCC, Galaxy, Global Payments (Worldpay), ICE, Mastercard, MoneyGram, SBI, Standard Chartered, Sumitomo Corporation and Visa (11), "alongside" Circle. The mainnet blog calls this a "phased rollout". [https://www.arc.io/pressroom/circle-announces-founding-validator-cohort-and-major-integrations-for-arc-ahead-of-september-16-mainnet-launch] [https://www.arc.io/blog/arc-economic-os-internet]
- The arc.io/ecosystem page tags only DTCC with "Validators". [https://www.arc.io/ecosystem]
- **[observed]** I sampled 60 mainnet blocks (every 37th block back from #26,186,758). They had **17 distinct block beneficiary (`miner`) addresses**, each appearing 3–4 times, which is consistent with a rotating proposer set of at least 17 entries. [https://rpc.mainnet.arc.io]
- Genesis tooling includes a `ValidatorManager` contract allocation, so the validator set is managed onchain. Its admin is UNCONFIRMED. [https://github.com/circlefin/arc-node] (scripts/genesis/genesis.ts)
- Mainnet went live **2026-09-16**. [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet]
- **Block time:**
  - Docs: "~0.48 s (testnet)". [https://docs.arc.io/arc-chain]
  - Gas page: "0.5 s block time". [https://docs.arc.io/arc/references/gas-and-fees]
  - RPC page: "~2 blocks/s". [https://docs.arc.io/arc/references/rpc-endpoints]
  - **[observed]** Mainnet average was **0.511 s per block** over the last 100,000 blocks. [https://rpc.mainnet.arc.io]
- **Finality:** deterministic, "final on commit", under 1 s. A transaction is either unconfirmed or final, so one confirmation is enough. [https://docs.arc.io/arc/concepts/deterministic-finality] [https://docs.arc.io/integrate/wallets/transaction-lifecycle]
- Benchmarks:
  - 3,000+ TPS with finality under 350 ms using 20 globally distributed validators (10 regions per [LP] footnote).
  - 10,000+ TPS with 4 validators.
  - Sources: [https://docs.arc.io/arc/concepts/consensus-layer] [LP]
- **Roadmap:**
  - Docs: multi-proposer, consensus cut "from three rounds to two", and a "potential transition from Proof-of-Authority to **permissioned** Proof-of-Stake". No date. [https://docs.arc.io/arc/concepts/consensus-layer]
  - Press release and mainnet blog: a possible move to PoS "in **2027**", described as exploratory. Permissionless validators are not mentioned. [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet] [https://www.arc.io/blog/arc-economic-os-internet]
  - **CONFLICT (timing only):** the docs give no date; the press release says 2027. Neither commits to permissionless validation.
- The ARC token is "intended to support the future transition" to PoS: holders may stake, and validators and stakers would earn issuance plus fees. [https://www.arc.io/blog/introducing-the-arc-token-whitepaper]
- Post-quantum validator signatures are a "long-term" milestone. [https://docs.arc.io/arc/concepts/post-quantum-security]
- **Stale-doc flags:**
  - The arc-node README (last pushed 2026-10-07) still says "Arc is currently in testnet, and this is alpha software currently undergoing audits". [https://github.com/circlefin/arc-node]
  - The Arc Network page lists "Chain ID 5042002" (the testnet ID) under network details. [https://docs.arc.io/arc-chain]

## 2. Gas and fees

- **USDC is the native gas token.** There is no volatile native token. [https://docs.arc.io/arc/concepts/stablecoin-native-model]
- **Two interfaces share one balance:**
  - Native interface: **18 decimals** (gas, `msg.value`, `eth_getBalance`).
  - ERC-20 interface at **`0x3600000000000000000000000000000000000000`**: **6 decimals** (`balanceOf`, `transfer`, `approve`).
  - Conversion factor is 10^12. `balanceOf` truncates the last 12 decimals, so amounts below 1e-6 USDC stay in the native balance but are invisible to `balanceOf`.
  - There is no WETH-style wrapper. Do not alias the EIP-7528 `0xEeee…EEeE` sentinel to 0x3600….
  - Sources: [https://docs.arc.io/arc/concepts/stablecoin-native-model] [https://docs.arc.io/arc/references/evm-differences]
- Docs advice: "rely solely on the standard ERC-20 interface for reading balances and sending transfers". Do not mix `msg.value` with `balanceOf` in pool or LTV math. [https://docs.arc.io/arc/references/contract-addresses] [https://docs.arc.io/arc/references/evm-differences]
- **Fee market:**
  - EIP-1559 with **EWMA smoothing** of block utilization: `utilization_ewma(n) = alpha*util(n) + (1-alpha)*ewma(n-1)`.
  - Base fee scales with ewma/target and is clamped to [min, max].
  - alpha and target are not published (UNCONFIRMED values).
  - Source: [https://docs.arc.io/arc/concepts/stable-fee-design]
- **Fee parameters:**
  - Minimum base fee **20 Gwei**. The docs label it "(testnet)" and say it "may change before mainnet launch".
  - Maximum base fee **20,000 Gwei**.
  - **30M gas/block**.
  - Target is about **$0.001 per ERC-20 transfer**.
  - Sources: [https://docs.arc.io/arc/references/gas-and-fees] [https://docs.arc.io/arc/concepts/stable-fee-design]
  - **[observed]** On mainnet: `baseFeePerGas` = 20,000,000,000 (20 Gwei), parent `extraData` = `0x00000004a817c800` (20 Gwei next base fee), `gasLimit` = 30,000,000, `eth_gasPrice` = 0x4a8270a40 (20.001 Gwei), `eth_maxPriorityFeePerGas` = 0xf4240 (0.001 Gwei). The 20 Gwei floor is therefore live on mainnet. [https://rpc.mainnet.arc.io]
- The next block's base fee is published in the parent header's `extra_data` as an 8-byte big-endian value. [https://docs.arc.io/arc/references/gas-and-fees]
- **Who receives fees:**
  - Docs: "Arc doesn't burn the base fee. Both the base fee and the priority fee are credited to the block's beneficiary." [https://docs.arc.io/arc/concepts/stable-fee-design] [https://docs.arc.io/arc/references/evm-differences]
  - **CONFLICT:** the 2025 litepaper says "The fees at launch are directed to an onchain Arc Treasury". [LP]
  - **[observed]** The beneficiary rotates across at least 17 addresses on mainnet, not a single treasury address. Whether those addresses forward to a treasury is UNCONFIRMED. [https://rpc.mainnet.arc.io]
  - Future (exploratory) design: stablecoin fees "designed to be converted into ARC", paid to validators and stakers, with part burned. [https://www.arc.io/blog/introducing-the-arc-token-whitepaper]
- **Priority fee:**
  - Fee-design page: "Set `maxPriorityFeePerGas` to `0` for most transactions". [https://docs.arc.io/arc/concepts/stable-fee-design]
  - Gas page: 0 is accepted, but about 1 Gwei "can improve inclusion time". [https://docs.arc.io/arc/references/gas-and-fees]
- **Transactions under 20 Gwei — CONFLICT:**
  - "silently dropped by the mempool… no error receipt and never appear in a block". [https://docs.arc.io/arc/references/evm-differences]
  - Versus "may remain pending indefinitely or fail outright", with a listed `transaction underpriced` error. [https://docs.arc.io/arc/references/gas-and-fees]
- Doc bug: the gas page example sends `value: ethers.parseUnits("1", 6)` labelled "1 USDC via native send". With an 18-decimal native unit this sends 1e-12 USDC. [https://docs.arc.io/arc/references/gas-and-fees]
- Cost data points:
  - "gas is approximately 0.006 USDC-TESTNET per transaction" (ERC-8004 tutorial, via Gas Station). [https://docs.arc.io/arc/tutorials/register-your-first-ai-agent]
  - Gateway's Arc burn gas fee is $0.0035. [https://developers.circle.com/gateway/references/fees]
- Gas deductions emit no log; derive gas cost from the receipt. [https://docs.arc.io/arc/references/evm-differences]
- **Multi-stablecoin gas — CONFLICT:**
  - "not supported at launch". [https://docs.arc.io/arc/concepts/stablecoin-native-model]
  - "Stablecoin Services" (multi-stablecoin gas, paymaster-sponsored transactions) is **Planned**. [https://docs.arc.io/arc/concepts/execution-layer]
  - Versus a marketing card on the fee-design page: "accept fees in multiple stablecoins without custom workarounds". [https://docs.arc.io/arc/concepts/stable-fee-design]
- Mainnet gas sourcing: "For mainnet, request gas USDC through your Circle point of contact" (RPC troubleshooting table). [https://docs.arc.io/arc/references/rpc-endpoints]

## 3. EVM differences that affect contracts

- Baseline is the **Osaka** hard fork, including **EIP-7702**. **EIP-7708** (native Transfer logs) ships ahead of Amsterdam. [https://docs.arc.io/arc/references/evm-differences]
- Opcode and header differences: [https://docs.arc.io/arc/references/evm-differences]
  - `PREVRANDAO` always returns 0, so there is no onchain randomness.
  - The EIP-4788 beacon-roots contract is omitted; reads return `0x`.
  - Blob (type-3) transactions are rejected. `BLOBHASH` returns 0 and `BLOBBASEFEE` returns 1.
  - `block.withdrawals` is always empty.
  - EIP-2935 block-hash history, CREATE2 and EIP-7610 behave as on Ethereum.
- **Value transfer rules** (a native transfer can revert even with sufficient balance): [https://docs.arc.io/arc/references/evm-differences]
  - A value transfer to `address(0)` reverts with `"Zero address not allowed"`. A zero-value send succeeds. Mint and burn go through the native-coin precompile.
  - Burning is forbidden. SELFDESTRUCT reverts if it has a balance and the beneficiary is itself, `0x0`, a blocklisted address or an already-destructed account.
  - A non-zero-value CALL to an account destructed earlier in the same transaction **reverts**.
  - SELFDESTRUCT of a contract holding USDC **moves that USDC** to the beneficiary and emits a Transfer log.
  - Sending native value to a contract "isn't guaranteed to succeed".
- ERC-20 allowances do **not** gate native transfers, so allowance-based sweep protection is ineffective. Mark functions `nonpayable` or add an explicit `receive()`. [https://docs.arc.io/integrate/defi/amm-and-pools] [https://docs.arc.io/integrate/defi]
- **Blocklist enforcement:**
  - "A value transfer to or from a blocklisted address reverts. An included transaction that reverts on a blocklist check still consumes gas." [https://docs.arc.io/arc/references/evm-differences]
  - Three stages. Pre-mempool: a blocklisted sender is rejected with no gas and no receipt. Pre-execution: same. Runtime `transfer`/`transferFrom`: reverts if `from` or `to` is blocklisted. [https://docs.arc.io/integrate/infrastructure/compliance]
  - **CONFLICT in wording:** the llms.txt agent preamble says "blocklist reverts consume gas without a receipt". [https://docs.arc.io/llms.txt]
- **Precompiles** at `0x1800…0000`–`0x1800…0004`: [https://docs.arc.io/arc/concepts/execution-layer]
  - `0x1800…0000` Native Coin Authority (mint/burn/transfer)
  - `0x1800…0001` Native Coin Control (blocklist)
  - `0x1800…0002` System Accounting (fee ring buffer)
  - `0x1800…0003` CallFrom
  - `0x1800…0004` PQ Signature Verify (`SLH-DSA-SHA2-128s`, live on mainnet)
- Source code shows that the Native Coin Control `blocklist()` / `unBlocklist()` can only be called by `NATIVE_FIAT_TOKEN_ADDRESS` (the USDC contract); other callers get "Not enabled for blocklisting". [https://github.com/circlefin/arc-node] (crates/precompiles/src/native_coin_control.rs)
- The USDC contract (`NativeFiatTokenV2_2`) ABI exposes `blacklist`/`unBlacklist`/`blacklister`, `pause`/`unpause`/`pauser`, `configureMinter`/`masterMinter`, `rescueERC20`/`rescuer` and `owner`/`transferOwnership`. [https://github.com/circlefin/arc-node] (assets/artifacts/stablecoin-contracts/NativeFiatTokenV2_2.json)
  - Who holds these roles on mainnet is UNCONFIRMED.
  - What `pause()` does to native gas transfers is UNCONFIRMED.
- **USDC events:**
  - System emitter `0xffffFFFfFFffffffffffffffFfFFFfffFFFfFFfE` logs every native movement, mint and burn (Transfer, 18 decimals).
  - The ERC-20 contract `0x3600…` also logs its own Transfer (6 decimals), so an ERC-20 transfer emits both. Match on emitter to avoid double-counting.
  - Mint = `Transfer(0x0, to)`; burn = `Transfer(from, 0x0)`.
  - Source: [https://docs.arc.io/arc/references/usdc-system-events]
- **Transaction extensions** (via the CallFrom precompile, preserving the original `msg.sender`):
  - Memo `0x5294E9927c3306DcBaDb03fe70b92e01cCede505`
  - Multicall3From `0x522fAf9A91c41c443c66765030741e4AaCe147D0`
  - Same address on mainnet and testnet. Offchain blocklist operators must attribute calls through these contracts.
  - Sources: [https://docs.arc.io/arc/references/contract-addresses] [https://docs.arc.io/arc/concepts/transaction-memos]
- Block timestamps are **non-decreasing**, not strictly increasing (1-second granularity), so order by block number. [https://docs.arc.io/arc/references/evm-differences]
- **Arc Foundry:** a fork (circlefin/arc-foundry) providing `arc-forge`, `arc-cast` and `arc-anvil`. Run `arc-anvil --network arc`; stock `anvil` cannot reproduce the blocklist, precompiles or value rules. [https://docs.arc.io/arc/tutorials/install-arc-foundry] [https://github.com/circlefin/arc-foundry]
- RPC limits:
  - `eth_getLogs` has a 10,000-block limit (error `-32012`).
  - The load-balanced primary RPC can return `-32014` near the head; retry after a short backoff.
  - Source: [https://docs.arc.io/arc/references/rpc-endpoints]
- Common contracts (mainnet and testnet): CREATE2 factory `0x4e59b44847b379578588920cA78FbF26c0B4956C`, Multicall3 `0xcA11bde05977b3631167028862bE2a173976CA11`, Permit2 `0x000000000022D473030F116dDEE9F6B43aC78BA3`. [https://docs.arc.io/arc/references/contract-addresses]
- Testnet blocklisted test address: `0x70997970C51812dc3A010C7d01b50e0d17dc79C8` (test mnemonic index 1). [https://docs.arc.io/arc/references/contract-addresses]

## 4. Privacy

- **Status: NOT LIVE.** "Privacy features are on the roadmap and not yet available on Arc." APS is listed as "Planned". [https://docs.arc.io/arc/concepts/opt-in-privacy] [https://docs.arc.io/arc/concepts/execution-layer]
  - The mainnet press release says opt-in privacy is "in development for network-wide release". [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet]
- **Docs design: Arc Privacy Sector (APS)** is a confidential *execution environment* for Solidity: [https://docs.arc.io/arc/concepts/opt-in-privacy]
  - Encrypt a normal EVM transaction to the APS public key and send the ciphertext as calldata to a precompile.
  - Validators decrypt and execute in hardware enclaves.
  - The precompile returns only an acknowledgement and a predefined gas cost: no return values or logs on the public ledger.
  - Results are fetched from an RPC node "by providing the transaction hash and proving authorization".
  - Isolation is default-deny: function policies `Open`/`Restricted`/`Locked`, trust domains via `addTrustee`, events off by default, sanitized reverts, constant-time gas reporting.
  - Keys: a single master secret key, Shamir-shared across validators, reconstructable only inside attested enclaves.
  - Crypto: X-Wing KEM (X25519 + ML-KEM-768), AES-256-GCM(-SIV).
  - The docs do **not** use the term "view key".
- **Litepaper design (2025)** is phased: [LP]
  - Phase 1 is "confidential transfers", which "shields transaction amounts" while **"the addresses of the parties involved… remain visible"**.
  - "view keys" give auditors and regulators read-only access to specific transaction data. Institutions keep visibility into their own customers' transactions.
  - Backend is TEEs, with MPC, FHE and ZK as later options.
  - Later phases cover private state and confidential computation.
- **Mainnet press release:** "opt-in privacy with confidential transactions and balances, using view keys". [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet]
- **Privacy blog:** describes hiding "compensation amounts, recipients", "balances", "counterparties", and positions and collateral. It names no technology, does not use "view key", and calls the design "proposed". [https://www.arc.io/blog/privacy-with-control-how-arc-can-unlock-onchain-finance]
- **CONFLICT on what is hidden:** the litepaper says amounts only, addresses visible. The blog says recipients and counterparties are hidden. The docs (APS) describe hiding all contract state, return data and logs.
- The post-quantum page lists "Arc Privacy mainnet" as a "Near-term" milestone. [https://docs.arc.io/arc/concepts/post-quantum-security]

## 5. Agentic economy stack

### Circle Gateway (unified balance)
- One-time deposit to `GatewayWallet`. After the balance is established, a transfer mints on the destination "instantly (<500 ms)". [https://developers.circle.com/gateway]
- Gateway is non-custodial "with 7-day trustless withdrawal option". [https://developers.circle.com/gateway]
- Arc is Gateway **domain 26** (`arc` / `arcTestnet`). An Arc deposit needs about 1 block (~0.5 s) before it is credited. [https://developers.circle.com/gateway/references/supported-blockchains]
- Contract addresses: [https://docs.arc.io/arc/references/contract-addresses]
  - Mainnet: GatewayWallet `0x77777777Dcc4d5A8B6E418Fd04D8997ef11000eE`, GatewayMinter `0x2222222d7164433c4C09B0b0D809a9b52C04C205`
  - Testnet: GatewayWallet `0x0077777d7EBA4688BDeF3E311b846F25870A19B9`, GatewayMinter `0x0022222ABE238Cc2C7Bb1f21003F0a260052475B`
- Fees: [https://developers.circle.com/gateway/references/fees]
  - Crosschain transfer fee: 0.005% (0.5 bp).
  - Arc source gas fee: $0.0035.
  - Forwarding Service: $0.05 plus gas.
  - Same-chain withdrawals have no transfer fee.

### Gateway Nanopayments (x402)
- Payments go as low as **$0.000001**. They are "gas-free": buyers sign offchain and Gateway settles net positions in batches. [https://developers.circle.com/gateway-nanopayments]
- **EOA signatures only, no ERC-1271**, for nanopayments and x402 batch settlement. [https://developers.circle.com/gateway-nanopayments]
- **Signed object:** an EIP-3009 `TransferWithAuthorization` in EIP-712 domain `{name:"GatewayWalletBatched", version:"1", chainId:<EVM chain id, e.g. 5042002>, verifyingContract:<GatewayWallet>}`. The fields are exactly `from, to, value, validAfter, validBefore, nonce`. `value` is in 6-decimal USDC units. [https://developers.circle.com/gateway-nanopayments/howtos/eip-3009-signing]
- **Resource URL / metadata binding — DERIVED: NOT BOUND.** The signed struct has no resource, URL or metadata field. [https://developers.circle.com/gateway-nanopayments/howtos/eip-3009-signing]
  - `resource` (copied "from 402 response") and `accepted` sit **outside** the signature in the base64 JSON `Payment-Signature` header payload (`x402Version: 2`). [https://developers.circle.com/gateway-nanopayments/howtos/eip-3009-signing]
  - Circle tells sellers to read `ctx.paymentPayload.resource?.url` in `onAfterSettle`. For attribution it suggests encoding a task or request ID in the path, or threading a request header through. [https://developers.circle.com/gateway-nanopayments/howtos/x402-seller-reconciliation]
- **What Gateway records:** a `TransferResponse` has `id, status, token, sendingNetwork, recipientNetwork, fromAddress, toAddress, amount, nonce, txHash, createdAt, updatedAt`. There is **no resource or metadata field**, so attribution to a request must be kept by the seller, keyed on `nonce`. [https://developers.circle.com/sdks/gateway-nanopayments-sdk] [https://developers.circle.com/gateway-nanopayments/howtos/x402-seller-reconciliation]
- **Gateway checks on settle/verify** (error codes): [https://developers.circle.com/sdks/gateway-nanopayments-sdk]
  - `to` must equal `payTo` (`address_mismatch`).
  - `value` must equal the required `amount` (`amount_mismatch`).
  - `validBefore` must be at least 3 days ahead (`authorization_validity_too_short`).
  - Nonce must be unique (`nonce_already_used`).
  - No `self_transfer`; `insufficient_balance` if the buyer's Gateway balance is too low.
  - Scheme must be `exact` only.
- **Settlement flow:** [https://developers.circle.com/gateway-nanopayments/concepts/batched-settlement]
  - The seller or a facilitator submits the authorization. Gateway verifies it, **locks buyer funds** and credits the seller's pending balance, and the seller can serve immediately.
  - Gateway "**periodically**" batches net positions into one onchain transaction. **Cadence is not published (UNCONFIRMED).**
  - Implied upper bound: SDK `maxTimeoutSeconds = 604900` (7 days plus buffer) and the 3-day minimum validity. [https://developers.circle.com/sdks/gateway-nanopayments-sdk]
- **Status lifecycle:** `received → batched → confirmed → completed` or `failed`. Credit only after `confirmed`; start dependent onchain actions only after `completed`; `failed` payments were never charged. [https://developers.circle.com/sdks/gateway-nanopayments-sdk] [https://developers.circle.com/gateway-nanopayments/howtos/x402-seller-reconciliation]
- **Trust model:** an AWS Nitro Enclave (TEE) verifies signatures, computes net balance changes and signs the batch. GatewayWallet verifies the TEE signature onchain. The key is held in KMS with attestation. [https://developers.circle.com/gateway-nanopayments/concepts/batched-settlement]
- **What the seller or facilitator sees:**
  - Buyer address (`from`), payee, amount, validity window, nonce, signature, the unsigned `resource` and `accepted` objects, and the settle result (`payer`, `transaction`). [https://developers.circle.com/gateway-nanopayments/howtos/eip-3009-signing] [https://developers.circle.com/sdks/gateway-nanopayments-sdk]
  - DERIVED: the seller learns the buyer's EOA for every payment.
- **Fees:** "gas-free… neither party pays per-transaction fees". [https://developers.circle.com/gateway-nanopayments]
  - The Agent Wallet fee table lists a "Gateway protocol fee | 0.5 bps | Crosschain x402 payments (free for same-chain)". [https://developers.circle.com/agent-stack/agent-wallets/fees]
- **Networks:** every Gateway EVM chain, including Arc; Solana is excluded. A client is scoped to the chain it is configured for. [https://developers.circle.com/gateway-nanopayments/supported-networks]
- **x402 headers:** `PAYMENT-REQUIRED`, `PAYMENT-SIGNATURE`, `PAYMENT-RESPONSE`. [https://developers.circle.com/x402-facilitators/x402]
- The SDK is `@circle-fin/x402-batching`. `GATEWAY_DOMAINS["arcTestnet"]` is 26. [https://developers.circle.com/sdks/gateway-nanopayments-sdk]
- Sample apps: circlefin/arc-nanopayments and circlefin/arc-x402-circle-wallets. [https://docs.arc.io/build/agentic-economy] [https://github.com/circlefin/arc-nanopayments]

### Circle Facilitator Service (non-batched x402 alternative)
- Settles onchain on **every** payment, on Arc, Base and Polygon PoS. Circle pays the gas. [https://developers.circle.com/x402-facilitators]
- Payment schemes: [https://developers.circle.com/facilitator-service/how-it-works]
  - `exact` uses EIP-3009.
  - `upto` uses Permit2 `PermitWitnessTransferFrom` and needs an API key.
- Accepts ERC-1271 signatures from deployed smart accounts, but not ERC-6492 (undeployed) accounts. Screens both parties. [https://developers.circle.com/facilitator-service/how-it-works]
- Disclaimer: it "does not … verify transaction purpose, or confirm agent authority scope". "Arc settlements are final" (unlike Base and Polygon). [https://developers.circle.com/facilitator-service]

### ERC-8004 (Identity / Reputation / Validation) — deployed on Arc mainnet and testnet
- Addresses: [https://docs.arc.io/arc/references/contract-addresses]
  - Mainnet: IdentityRegistry `0x8004A169FB4a3325136EB29fA0ceB6D2e539a432`, ReputationRegistry `0x8004BAa17C55a88189AE136b182e5fdA19dE9b63`, ValidationRegistry `0x8004Cc8439f36fd5F9F049D9fF86523Df6dAAB58`
  - Testnet: `0x8004A818BFB912233c491871b3d84c89A494BD9e` / `0x8004B663056A597Dffe9eCcC1965A193B7388713` / `0x8004Cb1BF31DAf7788923b405b754f57acEB4272`
  - **[observed]** All three mainnet addresses have 130-byte (proxy) bytecode. [https://rpc.mainnet.arc.io]
- **Identity:** `register(string metadataURI)` mints an identity NFT, and `tokenURI(agentId)` returns the URI. The JSON at that URI is application-defined. [https://docs.arc.io/arc/tutorials/register-your-first-ai-agent]
- **Reputation:** `giveFeedback(uint256 agentId, int128 score, uint8, string tag, string, string, string, bytes32 feedbackHash)`. Per ERC-8004, owners cannot rate their own agents. [https://docs.arc.io/arc/tutorials/register-your-first-ai-agent]
- **Validation:** the agent owner calls `validationRequest(address validator, uint256 agentId, string requestURI, bytes32)`. The validator calls `validationResponse(bytes32, uint8 response, string, bytes32, string tag)`. Read with `getValidationStatus`. [https://docs.arc.io/arc/tutorials/register-your-first-ai-agent]

### ERC-8183 (agentic jobs / escrow) — TESTNET ONLY
- Reference "AgenticCommerce" contract on Arc **Testnet** at `0x0747EEf0706327138c69792bF28Cd525089e4583`. The contract-addresses page lists no mainnet address. [https://docs.arc.io/arc/references/contract-addresses]
- **[observed]** The same address has **no bytecode on mainnet**. [https://rpc.mainnet.arc.io]
- Functions: `createJob(provider, evaluator, expiredAt, description, hook)`, `setProvider`, `setBudget(jobId, amount, opt)` (called by the provider), `fund(jobId, opt)` after a USDC `approve`, `submit(jobId, bytes32 deliverable, opt)`, `complete`/`reject(jobId, bytes32 reason, opt)` (evaluator only), `claimRefund(jobId)` after expiry, `getJob`. [https://docs.arc.io/arc/tutorials/create-your-first-erc-8183-job] [https://www.arc.io/blog/running-an-agentic-economic-flow-on-arc-with-erc-8183]
- States: Open → Funded → Submitted → Completed / Rejected / Expired. [https://www.arc.io/blog/running-an-agentic-economic-flow-on-arc-with-erc-8183]
- `getJob()` does not return the deliverable. The hook may be `address(0)`. No protocol fee is documented. [https://docs.arc.io/arc/tutorials/create-your-first-erc-8183-job]

### Registries, marketplace and agent wallets
- **Circle Agent Marketplace** (official): a curated x402 catalog at agents.circle.com/services listing "600+ live services across 15+ blockchain networks". [https://developers.circle.com/agent-stack/agent-marketplace]
  - Listings are reviewed manually via a form, and payout wallets are sanctions-screened. [https://developers.circle.com/agent-stack/agent-marketplace/get-listed]
  - Public Discovery API: `GET https://api.circle.com/v2/x402/discovery/resources`, no key. Listings carry `supportsVanillax402` and `supportsCircleGateway` flags. [https://developers.circle.com/agent-stack/agent-marketplace/discovery-api]
- **Arc Agentic Economy docs page:** covers only ERC-8004, ERC-8183 and the sample apps. No separate Arc agent registry is documented. [https://docs.arc.io/build/agentic-economy]
- **Mainnet blog, planned items:** "Agent Accounts register agents, publishers, versions, and attestations"; an "Agent Sector"; AgentVM (not live); Arc Portal agent wallets with spend limits. No contract addresses are given (UNCONFIRMED as deployed). [https://www.arc.io/blog/arc-economic-os-internet] [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet]
- **Agent Wallets:** [https://developers.circle.com/agent-stack/agent-wallets] [https://developers.circle.com/agent-stack/agent-wallets/wallet-operations/custom-policies] [https://developers.circle.com/agent-stack/agent-wallets/supported-blockchains]
  - Built on user-controlled 2-of-2 MPC. Arc is supported (`ARC` / `ARC-TESTNET`).
  - Spending policies: per-transaction, daily, weekly and monthly USDC caps, plus recipient and contract allow/blocklists, confirmed by email OTP.
  - **Policies are mainnet only.**
  - Gas sponsorship is "capped and subject to change".

## 6. Wallets

- **Circle Wallets on Arc:** [https://developers.circle.com/wallets/supported-blockchains]
  - Developer-controlled: EOA and SCA.
  - User-controlled: EOA and SCA.
  - **Modular: MSCA**.
- **Modular wallets:** [https://developers.circle.com/wallets/modular/how-passkeys-and-modules-work] [https://developers.circle.com/wallets/modular]
  - Signer: WebAuthn **passkey** (secp256r1). Recovery keys use ECDSA.
  - Modules follow ERC-6900. The Address Book allowlist module is at `0x0000000d81083B16EA76dfab46B0315B0eDBF3d0`.
  - Gas can be sponsored via Gas Station (`paymaster: true`). Supports batch and parallel (2D-nonce) user operations.
- **Gas Station** (developer-sponsored gas) supports Arc mainnet and testnet. The contract is `0x7ceA357B5AC0639F89F9e378a1f03Aa5005C0a25`. [https://developers.circle.com/wallets/gas-station] [https://developers.circle.com/wallets/gas-station/contract-addresses]
- **Circle Paymaster** (user pays gas in USDC) is **not listed for Arc**. EntryPoint v0.7 covers Arbitrum and Base; v0.8 covers Arbitrum, Avalanche, Base, Ethereum, Optimism, Polygon and Unichain. On Arc it is unnecessary because gas is already USDC. [https://developers.circle.com/paymaster]
- **ERC-4337 support:** [https://docs.arc.io/arc/tools/account-abstraction] [https://docs.arc.io/integrate/relayers-and-paymasters/deploy-a-paymaster] [https://www.arc.io/blog/sponsored-transactions-on-arc-with-usdc-as-gas]
  - "Arc supports the ERC-4337 standard". EntryPoint v0.6 and v0.7 are supported.
  - Pimlico works as a bundler on testnet.
  - Paymaster EntryPoint deposits are in **18-decimal** native USDC: 10 USDC = `10*10^18`.
  - A reverted UserOperation still charges the paymaster deposit.
- **EIP-7702** is supported (Osaka baseline), so plain EOAs can delegate and then use the 4337 sponsorship path. [https://docs.arc.io/arc/references/evm-differences] [https://www.arc.io/blog/sponsored-transactions-on-arc-with-usdc-as-gas]
- **EIP-3009 gasless USDC transfers:** the Arc USDC EIP-712 domain is `name:"USDC", version:"2"`. Amounts use 6 decimals and nonces are random bytes32. [https://docs.arc.io/integrate/relayers-and-paymasters/eip-3009-relayer]
- **Session keys and spending limits:**
  - Circle-native: Agent Wallet spending policies (section 5) and the Address Book module.
  - Third-party AA providers listed for Arc advertise session keys (Alchemy Wallet APIs, ZeroDev). [https://docs.arc.io/arc/tools/account-abstraction]
  - Circle Modular Wallet session-key modules on Arc: UNCONFIRMED.
- Gateway standard transfers accept ERC-1271 smart-account signatures; nanopayments do not. [https://developers.circle.com/gateway] [https://developers.circle.com/gateway-nanopayments]

## 7. Interop

- **CCTP V2 on Arc, domain 26:** [https://docs.arc.io/arc/references/contract-addresses]
  - Mainnet: TokenMessengerV2 `0x28b5a0e9C621a5BadaA536219b3a228C8168cf5d`, MessageTransmitterV2 `0x81D40F21F12A8F0E3252Bccb954D722d4c464B64`, TokenMinterV2 `0xfd78EE919681417d192449715b2594ab58f5D002`, TokenMessengerWithFees `0x71f54F818671cD0D7ea140Da213e5C8b5C92a408`, MessageV2 `0xec546b6B005471ECf012e5aF77FBeC07e0FD8f78`, CrossChainTokenService `0x431871229103b780868f8C6BB820cd16ECf942BC`
  - Testnet addresses are on the same page.
- **Arc as a CCTP source:** [https://developers.circle.com/cctp/concepts/supported-chains-and-domains] [https://developers.circle.com/cctp/concepts/finality-and-block-confirmations] [https://developers.circle.com/cctp/concepts/fees]
  - Standard ✅, Fast N/A, Upfront fees ✅, Forwarding ✅.
  - Attestation needs 1 block, about 0.5 s.
  - Standard transfer fee is 0 bps.
- **EURC** moves via "CCTP for non-USDC" (lock-and-mint / burn-and-mint). [https://developers.circle.com/cctp/expanded-assets] [https://docs.arc.io/integrate/exchanges/cctp-bridging]
- **Gateway:** instant (<500 ms) once the balance is established; an Arc deposit takes about 0.5 s; there is a 7-day trustless withdrawal path. [https://developers.circle.com/gateway] [https://developers.circle.com/gateway/references/supported-blockchains]
- Arc connects to "20+ blockchains" via CCTP and Gateway. [https://www.arc.io/blog/arc-economic-os-internet]
- Bridge integrators should use **1 confirmation**. [https://docs.arc.io/integrate/infrastructure/bridges]
- Third-party bridges on the ecosystem page: LayerZero and Across. Their status is not documented in the docs. [https://www.arc.io/ecosystem]
- Bridged WETH: mainnet `0x128cC466B61f542da60c70e3aA11c10e19B84EDB` (lock on Ethereum, mint on Arc). The operating bridge is UNCONFIRMED. [https://docs.arc.io/arc/references/contract-addresses]

## 8. Other Arc-native primitives and network facts

- **Chain IDs:** mainnet **5042**; testnet **5042002**. **[observed]** `eth_chainId` returns 0x13b2 (5042). [https://docs.arc.io/arc/references/rpc-endpoints] [https://rpc.mainnet.arc.io]
- **RPC:** mainnet `https://rpc.mainnet.arc.io` / `wss://rpc.mainnet.arc.io` (anonymous, open CORS); testnet `https://rpc.testnet.arc.io`. Also Alchemy, Blockdaemon, dRPC and QuickNode. [https://docs.arc.io/arc/references/rpc-endpoints]
- **Explorers:** explorer.arc.io and explorer.testnet.arc.io. The gas tracker is at explorer.testnet.arc.io/gas-tracker. **Faucet:** faucet.circle.com (testnet USDC and EURC). Status page: status.arc.io. [https://docs.arc.io/arc/references/rpc-endpoints]
- **Stablecoins and assets:** [https://docs.arc.io/arc/references/contract-addresses] [https://docs.arc.io/arc/concepts/stablecoin-native-model]
  - EURC (6 decimals): mainnet `0xbEf5f6d51CB62b58e6A8f77868681825C6fe21c1`, testnet `0x89B50855Aa3bE2F677cD6303Cec089B5F319D72a`.
  - USYC (6 decimals): mainnet `0x8a5D989Bbb96929F689B0200f435f53dA42bF490`, with Entitlements and Teller contracts. Non-US institutions only, $100,000 minimum.
  - cirBTC (8 decimals): mainnet `0x171A4217b86A807A64eB94757Db6849fb4bDbAA0`.
- **StableFX:** an institutional, **permissioned** RFQ stablecoin FX engine with onchain escrow settlement. [https://developers.circle.com/stablefx] [https://docs.arc.io/arc/references/contract-addresses] [https://developers.circle.com/release-notes/stablefx-2026]
  - FxEscrow: mainnet `0xe2E5F173576B513d994073CCbDaCBE027d43DFe6`, testnet `0xd68256f4D69C6BbEcB873D8588AE0Dc6B8E22E10`.
  - Requires a Permit2 allowance.
  - Arc mainnet support was added in September 2026.
  - The mainnet blog claims "20+ fully-reserved stablecoins" with atomic payment-versus-payment settlement. [https://www.arc.io/blog/arc-economic-os-internet]
- **App Kit Swap on Arc** accepts only USDC, EURC and cirBTC. [https://docs.arc.io/app-kit/swap]
- **Oracles listed:** Chainlink, Chronicle, Pyth, RedStone, Stork. [https://docs.arc.io/arc/tools/oracles]
- **ARC token:** [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet] [https://www.arc.io/blog/arc-economic-os-internet]
  - Genesis mint of **10 billion** in the US.
  - Described as a "digital commodity" for security, utility and governance.
  - **Not** a gas token.
  - "No ARC token has been launched"; the mint "is not a commitment to publicly launch ARC".
- **Post-quantum:** SLH-DSA-SHA2-128s *verification* is live on mainnet via a precompile. Native PQ transaction signing is a future milestone ("likely EIP-8141"). [https://docs.arc.io/arc/concepts/post-quantum-security]
- **Node software:** circlefin/arc-node (Apache-2.0); full nodes can be self-hosted. [https://github.com/circlefin/arc-node] [https://docs.arc.io/arc/tutorials/run-an-arc-node]

## 9. Token launch, DEX and launchpad infrastructure

- **No native or protocol-level AMM is documented.** The execution-layer modules are Fee Manager, CallFrom, APS (planned) and Stablecoin Services (planned). The DeFi docs tell protocols to "port" their AMMs using 0x3600… as the pool token. [https://docs.arc.io/arc/concepts/execution-layer] [https://docs.arc.io/integrate/defi] [https://docs.arc.io/integrate/defi/amm-and-pools]
  - StableFX is RFQ, not an AMM. [https://developers.circle.com/stablefx]
- **Uniswap:** the blog says Uniswap deploys on Arc for the September 2026 mainnet and that "Uniswap v4 is the recommended starting point". It mentions Uniswap's "Liquidity Launchpad". No addresses are given (UNCONFIRMED). [https://www.arc.io/blog/how-uniswap-brings-deep-liquidity-for-apps-on-arc]
- **Day-one trading infrastructure** per the press release: Aero, fomo and Uniswap. Also listed: 1inch, Bankr, Dinari, **Doppler**, edgeX, Extended, Hibachi, LI.FI, o1.exchange, pools.trade, **Pump.fun** and Robinhood. Lending: Aave V4 market and Morpho. [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet]
- The mainnet blog adds Curve, KyberSwap and 0x. [https://www.arc.io/blog/arc-economic-os-internet]
- **Argus** appears on arc.io/ecosystem with a logo linking to argus.world, but **no description or category**. [https://www.arc.io/ecosystem]
  - Its mechanics are UNCONFIRMED from primary sources: third-party sources say it is a Uniswap v4 launch-pool platform with a tax hook, but those were not used here.
  - Doppler is described there as a "protocol for creating and distributing tokens". [https://www.arc.io/ecosystem]

## 10. Known risks and limitations stated by Circle

- **Permissioned validators:** "operated by a permissioned validator set", PoA. Any PoS move is "exploratory" (2027) and described as *permissioned* PoS in the docs. [https://www.arc.io/pressroom/circle-announces-founding-validator-cohort-and-major-integrations-for-arc-ahead-of-september-16-mainnet-launch] [https://docs.arc.io/arc/concepts/consensus-layer] [https://www.arc.io/blog/arc-economic-os-internet]
- The litepaper frames decentralization as "strategic collaboration with… systemically important institutions" rather than permissionless participation. [LP]
- **USDC blocklist enforced at the protocol level:**
  - Native transfers, SELFDESTRUCT and ERC-20 calls to or from blocklisted addresses revert.
  - Blocklisted senders are refused at the RPC.
  - The blocklist precompile is driven by the USDC contract, which also has `pause`, `rescue` and `masterMinter` roles.
  - Sources: [https://docs.arc.io/arc/references/evm-differences] [https://docs.arc.io/integrate/infrastructure/compliance] [https://github.com/circlefin/arc-node]
- Usage depends on obtaining USDC for gas; mainnet gas is sourced "through your Circle point of contact". [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet] [https://docs.arc.io/arc/references/rpc-endpoints]
- **Disclaimers:** [https://www.circle.com/pressroom/circle-launches-arc-mainnet-an-economic-operating-system-for-the-internet] [https://www.arc.io/blog/arc-economic-os-internet]
  - Arc is provided "as is" and "as available", with "no recourse for transaction errors or losses".
  - It is "not reviewed or approved by" NYDFS or any regulator.
  - Features "may be modified, delayed, or cancelled at any time without notice".
  - Arc LLC and validators are not responsible for third-party apps.
- The node software is described as "alpha software currently undergoing audits" (README not yet updated for mainnet). [https://github.com/circlefin/arc-node]
- **Gateway / nanopayments trust assumptions:**
  - The batch is signed by an AWS Nitro TEE.
  - Settlement cadence is at Circle's discretion ("periodically").
  - Sellers must wait for `confirmed` before treating funds as received.
  - Sources: [https://developers.circle.com/gateway-nanopayments/concepts/batched-settlement] [https://developers.circle.com/gateway-nanopayments/howtos/x402-seller-reconciliation]
- The Facilitator Service does not verify "transaction purpose" or "agent authority scope". [https://developers.circle.com/facilitator-service]
- Privacy is not live. Post-quantum validator signatures are long-term, and the docs warn of a "transition period" for PQ wallets. [https://docs.arc.io/arc/concepts/opt-in-privacy] [https://docs.arc.io/arc/concepts/post-quantum-security]

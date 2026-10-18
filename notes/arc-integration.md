# UNB on Arc: canonical integration (2026-10-16)

Sources: /tmp/arc-facts.md, built from primary sources only (docs.arc.io, developers.circle.com, circlefin GitHub, Arc mainnet RPC). This file supersedes the custom deposit-and-voucher rail.

> **Status (2026-10-18): §1 is superseded; §2, §3 and §5 still apply.**
> - Payments use the Settlement contract's own deposits and on-chain vouchers (spec §6.2), now in **UNB**: deposits, vouchers, prices and payouts are all in UNB (spec §15, §17). Gateway and CCTP are at most ways to bring USDC to Arc to buy UNB.
> - There is no hosted client and no marketplace listing (spec §8.1).
> - The pool fee is 0.5%, not 4% (spec §14).
> - USDC is still Arc's gas and the asset people buy UNB with, so §5's USDC controls still apply.

## 1. Payments: Circle Gateway nanopayments, not our own deposit and voucher rail

- **Funding.** A payer deposits USDC once into Circle Gateway (GatewayWallet `0x7777…00eE` on Arc mainnet). An Arc deposit is credited in about one block (~0.5 s). A payer can also fund from 20+ other chains through Gateway or CCTP V2 (Arc is domain 26).
  - Withdrawal is Gateway's own, including its 7-day trustless path.
  - The Settlement contract holds no customer deposits.
- **Per call.** After a call succeeds, the client signs an EIP-3009 `TransferWithAuthorization`:
  - in Gateway's EIP-712 domain `GatewayWalletBatched`;
  - with `to` = the Settlement contract (the x402 `payTo`), `value` = the route price in 6-decimal USDC, `validBefore` at least 3 days ahead, and a random 32-byte nonce.
  - It is sent as an x402 `PAYMENT-SIGNATURE`.
  - It is gas-free for both sides. The minimum is $0.000001, so a $0.001 call fits.
  - Failed attempts are never signed, so they are free.
- **Version fee.** Paid the same way, before the route server releases a current version's key: x402 `exact`, verified through Gateway before the key is served.
- **Attribution is ours, because Arc's is not enough.**
  - Gateway's signed fields are only `from, to, value, validAfter, validBefore, nonce`. The resource URL travels unsigned beside them, and Gateway's transfer record has no resource field.
  - So with each payment the client's agent key also signs an EIP-712 **call receipt** binding that payment's nonce to (entry, kind: call | version | outcome, skill, checkPassed).
  - The settler submits each authorisation to Gateway at once. Gateway verifies it and locks the buyer's funds, so a payer cannot withdraw ahead of what it signed.
  - The settler counts a payment only when Gateway reports it `confirmed`.
  - The epoch post must sum exactly to the USDC confirmed to Settlement in that epoch. Unbrowse can therefore misattribute, and receipts let anyone challenge that, but it cannot invent payments.
- **Agent keys, caps and expiry.**
  - Nanopayments accept EOA signatures only (no ERC-1271). Each agent key is therefore a plain key held by the node.
  - Its spending cap is simply its own Gateway balance: the wallet funds it, and it can never spend more.
  - Expiry is enforced by the client, and by `validBefore` on anything signed.
- **Settlement timing.**
  - Gateway batches "periodically", at an unpublished cadence. Its TEE (AWS Nitro) signs the batch, and GatewayWallet checks that signature on-chain.
  - With a 7-day challenge window, an epoch's payouts wait until its payments are `confirmed`.
- **Build gate (unverified).** Can a contract payee withdraw its Gateway balance through ERC-1271? Gateway's standard transfers accept ERC-1271.
  - If not: `payTo` is a 2-of-3 multisig (Unbrowse plus the council) that forwards to Settlement each epoch, and the epoch post stays bound to the confirmed sum.
- **Hosted client.**
  - It sells over x402 with Gateway nanopayments (or Circle's per-payment Facilitator on Arc).
  - It is listed on Circle's Agent Marketplace (agents.circle.com, 600+ services, manually reviewed), with the `supportsCircleGateway` flag. Agents find it through the public Discovery API.

## 2. Wallet and identity

- **User root wallet.** A Circle Modular Wallet:
  - an ERC-6900 modular smart account (MSCA) on Arc, signed by a WebAuthn passkey (secp256r1);
  - with ECDSA recovery keys and gas sponsored through Circle Gas Station.
  - This answers the old open question of "whether Arc verifies passkey signatures natively": the account verifies the passkey.
- **Identity.** The root wallet registers the user's ERC-8004 identity in the IdentityRegistry, live on Arc mainnet (`0x8004A169…a432`).
- **Agent keys.** EOAs, funded from the root wallet into Gateway (§1). EIP-7702 is available if an agent key later needs sponsored on-chain actions.
- **Records in ERC-8004** (all three registries are live on Arc mainnet):
  - Signed verdicts on paid calls and replay outcomes: ReputationRegistry `giveFeedback`, with tags `verdict` and `replay`. ERC-8004 forbids owners rating their own agents, which matches "never check your own routes".
  - Admission of a new entry to the live set: ValidationRegistry. The contributor's client files `validationRequest` naming the drawn panel; panel members answer with `validationResponse`.
- **Not used:** ERC-8183 jobs. They are testnet-only on Arc, and the design has no jobs anyway.

## 3. Chain facts the contracts must respect

- **Chain.** Arc mainnet, chain ID 5042. Consensus is Malachite (Tendermint BFT) with Reth execution. Finality is deterministic in under 1 s, so one confirmation suffices. Blocks come about every 0.51 s (observed).
- **Gas.**
  - Gas is USDC: the native balance has 18 decimals, and the ERC-20 interface at `0x3600…0000` has 6, over one balance.
  - Contracts use only the ERC-20 interface, are `nonpayable`, and never mix `msg.value` with `balanceOf`.
  - Base fee: minimum 20 Gwei (live on mainnet), EWMA-smoothed, target ≈ $0.001 per transfer. Fees go to the block producers and are not burned.
- **No on-chain randomness.** `PREVRANDAO` is always 0.
  - Panel draws and the replay sample use a public drand beacon round, fixed at the epoch's close and published with the epoch, so anyone can recompute the draw.
  - Commit-reveal salts stay client-chosen.
- **Time.** Block timestamps are non-decreasing, not strictly increasing, so epochs and the challenge window are counted in block numbers.
- **Value rules.** A value transfer to `address(0)` reverts, and so does any transfer to or from a blocklisted address. Build and test with Arc Foundry (`arc-anvil --network arc`), never stock anvil.
- **Logs.** `eth_getLogs` is capped at 10,000 blocks per query, so indexers page through history.

## 4. The UNB pool

- Arc has no native AMM. The UNB pool is a Uniswap v4 pool on Arc (Uniswap is live at Arc mainnet per Arc's blog; addresses not yet published).
- The launch route is an open choice between Argus, Doppler and Uniswap's Liquidity Launchpad. None of their mechanics are confirmed from primary sources yet.
- The time-weighted price comes from the pool's own observations. External oracles (Chainlink, Pyth, RedStone and others are listed on Arc) do not price UNB.
- The fee per trade is 0.5% (spec §14; was 4%).

## 5. Limitations to disclose, from Circle's own documents

- **Validators.** A permissioned proof-of-authority set (Circle plus a founding cohort of 11 institutions). Any move to proof of stake is "exploratory" (2027), and described as *permissioned*.
- **USDC controls.** The blocklist is enforced at the protocol level, and USDC also has pause and rescue roles. A blocklisted payer, contributor or contract cannot send or receive.
- **Gateway trust.** Settlement depends on Gateway: a TEE-signed batch at Circle's cadence. The 7-day trustless withdrawal is the user's exit.
- **Privacy is not live on Arc.** Nothing in the design relies on it. Payments, payers and payees are public on-chain.
- **Disclaimers.** Arc is provided "as is", and its features "may be modified, delayed, or cancelled".

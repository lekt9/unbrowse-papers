# Building the protocol on Arc's standards

*Records the design as of 28 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

28 October 2026 · Lewis Tham · Planning note, not a spec change

This replaces the note of the same name in PR #9, which was written against `staging` (spec §1–§32). That version had payments in UNB, a pledge per entry, three-of-five key holders, and relayers paid in UNB at the pool's price. Here the sources are the protocol spec (`protocol/spec/`, rules cited as R<chapter>.<n>), `protocol/params.toml` and spec §41–§53. §41 is where the 26 Oct reading pack was applied: USDC is the operating currency and UNB is the bond you lock to work.

Chain facts are in `archive/notes/arc-facts.md`, built from primary sources on 16 Oct and re-checked on 28 Oct against docs.arc.io (EVM differences, contract addresses) and the ERC-8004 text (still Draft).

## Built so far

| What | Where | Status |
|---|---|---|
| Paged log reads: Arc's RPC refuses an `eth_getLogs` range over 10,000 blocks | unbrowse-core `main`, PR #6 | Merged |
| The remote-call voucher as EIP-712 under Settlement's domain, refusing a replayed nonce | unbrowse-core `main`, PR #6 | Merged. Its amount is still UNB's 18 decimals; step 1 below moves it to USDC's 6 |
| A remote call paid by the caller's running voucher, under `LeanSettlement` | local branch `arc-standards`, `a503f2b` | Superseded: it uses UNB deposits and per-entry pledges |

A prototype Settlement contract after the protocol spec (USDC deposits, ERC-8004 accounts, listing roots, the splits, the refund right, vesting, the bond's price rule) was written on 28 Oct and removed the same day (unbrowse-core PR #7, closed). The spec it followed is not settled, so the contract waits until it is. Building it turned up the gaps listed below.

## Arc's standards, rule by rule

| Arc standard | Rule | How it is used | State |
|---|---|---|---|
| USDC, the ERC-20 at `0x3600…0000` with 6 decimals | R1.26, R3.29 | Deposits, vouchers, lines, claims | Not built. The node still moves UNB |
| ERC-8004 IdentityRegistry, live on mainnet at `0x8004A169…a432` | R1.14–R1.16 | One identity per wallet; accounts keyed by `agentId`; payouts to the agent wallet | Not built |
| ERC-8004 metadata and registration file | R1.15, §53 | `unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`; peers found from metadata | Not built. The peer network on `main` (#2) still reads a shared folder |
| ERC-8004 ReputationRegistry | R5.1 | A paid use MAY carry one rating, its `feedbackHash` committing to the line | Not built |
| ERC-8004 ValidationRegistry | R1.16 | Not used | — |
| EIP-712 | R1.7, R2.14, R3.13 | Vouchers, listings, relayed writes | The node's remote-call voucher (#6); the rest not built |
| EIP-7702 and ERC-4337 (EntryPoint v0.6, v0.7 on Arc) | R9.20 | A paymaster sponsors a new identity's first writes. Later writes are relayed (R1.7) or paid by the writer | Not built |
| Permit2, or a 7702 batch | — | Approve and deposit in one step | Not built |
| Circle Gateway, CCTP | R1.29 | Optional funding from other chains | Not needed by the protocol |
| x402 | R3.10, R4.24 | "Pay on fetch" is x402's `exact` payment in USDC | Not built; see owner question 1 |
| Arc's EVM | R1.28 | Block-counted epochs; no `PREVRANDAO`; the 20 Gwei fee floor | Paged log reads done (#6). Arc Foundry is not yet in CI |

The relayer is now simpler than the 28 Oct morning note said. Writers hold USDC (R1.29), so a write to Circle's registries can pay its own gas. Our relayer only has to cover Settlement's own writes (R1.7). The paymaster is only for the sponsored first writes (R9.20).

## Order of the remaining work

1. **Settle the spec, then the contract.** Once PR #8 is merged and the gaps below are decided, write one test per rule, build the Settlement contract to pass them, and check it against the theorems in `formal/`. Then run it on Arc testnet with the real registry and have it audited before mainnet. Only then move the node onto it: USDC on its devnet, signed listings with posted roots, the new voucher and line shapes.
2. **Arc's toolchain.**
   - `arc-anvil --network arc` for the devnet.
   - `arc-forge` in CI.
   - A fork of Arc testnet, so the ERC-8004 registries and EntryPoint sit at their real addresses.
   - Test keys that avoid Anvil's account #1, which is blocklisted on Arc testnet.
3. **ERC-8004 on Arc.** Registration, metadata and the registration file feed the peer network's discovery (R1.15, §53).
4. **Writes.** The paymaster for the first writes (R9.20), and Settlement's relayed writes once the margin is set (R1.7).
5. **After the pool exists.** The burn swap and bond withholding.
6. **After their open questions are settled.** DNSSEC escrow, fraud proofs and trial credit.

## Spec gaps found while building the prototype

1. **The site's share follows a payer-signed field.** R3.14 puts `domainHash` on the line, which the payer signs. R2.14's listing does not commit to a domain. So a payer can send the 30% to any domain's escrow, including its own. Proposed: the listing's `terms` commit to the domain, and a claim checks the line's `domainHash` against them.
2. **The serving share on a failed line.** R4.3 says a failed line pays the server nothing. R4.22 and R4.24 say a failed line from a payer without the right pays as a passed line. The contract follows R4.22: the server is paid.
3. **Sites in the refund right.** R4.20 counts lines and failures over the window, and the contract does too. It counts distinct sites over the payer's whole record, up to `refund.min_sites`, because windowing a distinct count needs a set per epoch.
4. **When the right is read.** R4.21 reads the record at the start of the voucher's epoch. The contract indexes the record by the epoch each claim was made in, and reads only epochs before the voucher's. So no claim made during an epoch changes that epoch's right.
5. **Ties between listings in one root.** R2.18 breaks them by leaf order. A sorted-pair tree does not record order, so the contract keeps the first listing shown from that root.
6. **What counts as a join.** R6.5 prices joins, and R6.10 leaves a zero-stake join OPEN. The contract counts a join when a wallet's bond first reaches the join price.
7. **Revocation.** R1.22 refuses vouchers "after its revocation". The contract still pays the revocation epoch's own vouchers, because a server may already have served against them, and refuses every later epoch's.

## For the owner

1. **Pay on fetch over x402?** R3.10 and R4.24 have a payer without the refund right pay on fetch. In USDC that is what x402's `exact` scheme does, with an EIP-3009 authorisation. Using it would let any x402 agent pay a node. Check first that Arc's USDC interface accepts EIP-3009 `transferWithAuthorization` outside Gateway.
2. **Gap 1:** should the listing commit to its domain?
3. **Gaps 2 and 7:** confirm the contract's readings, or change them.
4. **Epochs:** the old note's question 3 is settled. R1.28 counts epochs in blocks.

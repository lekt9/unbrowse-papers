# Building the protocol on Arc's standards

28 October 2026 · Lewis Tham · Planning note, not a spec change

This replaces the note of the same name in PR #9, which was written against `staging` (spec §1–§32). That version had payments in UNB, a pledge per entry, three-of-five key holders, and relayers paid in UNB at the pool's price. Here the sources are the protocol spec (`protocol/spec/`, rules cited as R<chapter>.<n>), `protocol/params.toml` and spec §41–§53. §41 is where the 26 Oct reading pack was applied: USDC is the operating currency and UNB is the bond you lock to work.

Chain facts are in `archive/notes/arc-facts.md`, built from primary sources on 16 Oct and re-checked on 28 Oct against docs.arc.io (EVM differences, contract addresses) and the ERC-8004 text (still Draft).

## Built so far

| What | Where | Status |
|---|---|---|
| Paged log reads: Arc's RPC refuses an `eth_getLogs` range over 10,000 blocks | unbrowse-core `main`, PR #6 | Merged |
| The remote-call voucher as EIP-712 under Settlement's domain, refusing a replayed nonce | unbrowse-core `main`, PR #6 | Merged. Its amount is still UNB's 18 decimals; step 1 below moves it to USDC's 6 |
| `UnbSettlement`: the protocol's money on Arc | unbrowse-core branch `settlement-usdc`, `45be63c` | 26 tests pass; the node does not use it yet |
| A remote call paid by the caller's running voucher, under `LeanSettlement` | local branch `arc-standards`, `a503f2b` | Superseded by `UnbSettlement`: its logic carries over in step 1, its code does not |

What `UnbSettlement` covers:

| Rule | Built |
|---|---|
| R1.14, R1.16 | Every account is an ERC-8004 `agentId`; payouts go to `getAgentWallet(agentId)` |
| R1.20–R1.22 | Agent keys with a cap per epoch, an expiry block and revocation |
| R1.26–R1.28 | USDC deposits, the withdrawal delay, epochs counted in blocks |
| R2.17, R2.18 | `postRoot` by anyone; the first claim credits the listing it carries; `correctCredit` for an earlier root |
| R3.13, R3.14, R3.22, R3.23 | EIP-712 vouchers with `lines` and `passedLines`; lines in the R3.14 shape, each paid once within `cumulative` and the cap |
| R4.1–R4.5, R4.9 | The detail and skill splits; site escrow accrues; the burn share accrues |
| R4.20–R4.25 | The payer's record and the refund right |
| R3.27, R6.14 | Vesting of every share, released to the agent wallet |
| R6.1–R6.7, R6.14 | One UNB bond per wallet, priced as `formal/UnbEconomy.lean` defines `bondNext` and `closePrice`, unbonding after `claims.unbond` |

Not built, and why:

| Rule | Waits on |
|---|---|
| R4.6, R4.8: the burn swap | The UNB pool. Burn shares accrue in `burnable` |
| R6.8(b), R6.9: withholding claims into the bond | The same pool |
| R4.11, R4.14: execute prices and escrow release | DNSSEC domain proofs on Arc; execute lines are refused until then |
| R6.15, R6.16: fraud proofs and forfeiture | The credential proof, OPEN |
| R1.7, R6.18: relayed writes | The relayer margin, OPEN |
| R3.35, R9.21: trial credit | The credit budget contract; credit lines are refused until then |

## Arc's standards, rule by rule

| Arc standard | Rule | How it is used | State |
|---|---|---|---|
| USDC, the ERC-20 at `0x3600…0000` with 6 decimals | R1.26, R3.29 | Deposits, vouchers, lines, claims | In `UnbSettlement`. The node still moves UNB |
| ERC-8004 IdentityRegistry, live on mainnet at `0x8004A169…a432` | R1.14–R1.16 | One identity per wallet; accounts keyed by `agentId`; payouts to the agent wallet | Contract done. The node registers nothing yet; the devnet uses `TestIdentityRegistry` |
| ERC-8004 metadata and registration file | R1.15, §53 | `unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`; peers found from metadata | Not built. The peer network on `main` (#2) still reads a shared folder |
| ERC-8004 ReputationRegistry | R5.1 | A paid use MAY carry one rating, its `feedbackHash` committing to the line | Not built |
| ERC-8004 ValidationRegistry | R1.16 | Not used | — |
| EIP-712 | R1.7, R2.14, R3.13 | Vouchers, listings, relayed writes | Vouchers and listings done |
| EIP-7702 and ERC-4337 (EntryPoint v0.6, v0.7 on Arc) | R9.20 | A paymaster sponsors a new identity's first writes. Later writes are relayed (R1.7) or paid by the writer | Not built |
| Permit2, or a 7702 batch | — | Approve and deposit in one step | Not built |
| Circle Gateway, CCTP | R1.29 | Optional funding from other chains | Not needed by the protocol |
| x402 | R3.10, R4.24 | "Pay on fetch" is x402's `exact` payment in USDC | Not built; see owner question 1 |
| Arc's EVM | R1.28 | Block-counted epochs; no `PREVRANDAO`; the 20 Gwei fee floor | Contract follows them. Arc Foundry is not yet in CI |

The relayer is now simpler than the 28 Oct morning note said. Writers hold USDC (R1.29), so a write to Circle's registries can pay its own gas. Our relayer only has to cover Settlement's own writes (R1.7). The paymaster is only for the sponsored first writes (R9.20).

## Order of the remaining work

1. **The node onto `UnbSettlement`.**
   - The devnet deploys `TestUSDC`, `TestIdentityRegistry` and `UnbSettlement`, and the node registers its identity.
   - Deposits, caps and prices move to USDC.
   - A route is listed by a signed `Listing` with a posted root (R2.14, R2.19), not by `listEntry`.
   - Vouchers carry `lines` and `passedLines`, and lines take the R3.14 shape. The serving node is named as `server` and takes the 5% serving share.
   - The remote-call payout logic of `a503f2b` comes across: the caller sends the line, the server checks it and claims it, and both sides skip spent lines.
   - `LeanSettlement` and its devnet path go.
2. **Arc's toolchain.**
   - `arc-anvil --network arc` for the devnet.
   - `arc-forge` in CI.
   - A fork of Arc testnet, so the ERC-8004 registries and EntryPoint sit at their real addresses.
   - Test keys that avoid Anvil's account #1, which is blocklisted on Arc testnet.
3. **ERC-8004 on Arc.** Registration, metadata and the registration file feed the peer network's discovery (R1.15, §53).
4. **Writes.** The paymaster for the first writes (R9.20), and Settlement's relayed writes once the margin is set (R1.7).
5. **After the pool exists.** The burn swap and bond withholding.
6. **After their open questions are settled.** DNSSEC escrow, fraud proofs and trial credit.

## Spec gaps found while building the contract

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

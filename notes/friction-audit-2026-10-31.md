# Onboarding friction audit (31 October 2026)

*Records the design as of 31 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

This is a read-only audit of what a new user meets, from install to withdrawal. It covers unbrowse-core on `route-pool-2026-10-31` (PR #116, unmerged) and the website's `main`, against spec §74 and §75. No transaction was sent. Gas figures are local estimates in USDC. File references are to unbrowse-core (`unbrowse-node/app/src`, `ui`) and the website (`~/unbrowse-landing`).

The user-facing version is `docs/start/what-you-need-to-know.md`. A visual version, with filters, was published as a private artifact for the owner.

## Two blockers

1. **There is no paid network.** Settlement isn't deployed on either Arc network: `deployment: null` in `networks/arc-*.json`. A plain build defaults to a private devnet.
2. **Sign-in hangs.**
   - The node sends `sponsor=` (`link.rs:53`), but the website's `/link` page reads `grant=` (`src/link/main.tsx:20`), and the site has no sponsor route (`worker/index.js:101`).
   - The node waits 10 minutes, then times out (`link.rs:28,221-235`).

## Is a sponsor needed?

Owner, 31 Oct 2026: "if they have to pay a bit already might as well not help at all since gas is a small amt - check if theyre alr paying".

| Who | Holds USDC before its first gas? | Needs a sponsor? |
|---|---|---|
| Local only | Makes no writes, once joining peers waits for sign-in | No |
| Payer | Yes: it deposits USDC to pay fees, and that USDC is Arc's gas | No |
| Verifier | Yes: it pays for checks, or holds vested earnings | No |
| Delegator | Yes: it bought UNB with USDC on Arc | No |
| Earner who never pays | No: about $0.03 short before its first claim | Until the writes below are repaid from the first claim |

| Write | Gas | Who pays today | Could be paid by |
|---|---|---|---|
| ERC-8004 register + metadata | ≈0.0225 | sponsor, else node | the payer's USDC; for an earner, a relayed write repaid from its first claim (R1.7, R6.8) |
| `authorizeAgent` | 0.0018 | node | the payer's USDC (only payers need an agent key) |
| approve + deposit | 0.0033 | sponsor, which breaks R9.20 | the deposit's own USDC, or EIP-3009 / Permit2 |
| `setFee` + `listEntry` + `postRoot` | ≈0.0069 | node, never sponsored | nobody: signed listings, a reserve-posted root (R2.20) and `Listings.showAndClaim` |
| `claimBatch` | 0.018 first, then ~0.002 a line | the payee | the payee (already) |
| `stakeOn`, `collectPool` | 0.003–0.004 | node | the verifier's USDC; `collectPool` repaid from the payout |
| `withdraw`, `withdrawVested` | ≈0.0023 | node | repaid from the amount withdrawn (R1.7) |

**Verdict:** payers, verifiers and delegators need no sponsor. Two changes would remove the sponsor and the faucet entirely:
1. List through `showAndClaim` instead of `listEntry`. This is a node change only.
2. Relay the earner's registration and repay it from the first claim. LeanSettlement says relayed writes are "not built here" (`:46`), so this needs a new deployment.

Until then the sponsor could shrink to one write: an earner's registration. Pending the owner.

## The journey

stage | step | type | asset and amount | gas paid by | friction | note
---|---|---|---|---|---|---
Install | Finds the install line on the website | decision | – | – | high | It gives the hosted MCP line and an API key, not the node (`src/home/Start.tsx:19-23`). The Node page says "in design" (`Node.tsx:22`).
Install | Installs Foundry's Anvil | decision | – | – | high | Every install needs it (`README.md:38-39`). Without it: "Local chain: Failed" (`main.rs:2091`).
Install | `npm i -g unbrowse` or the dmg | wait | – | – | med | The dmg isn't notarized (`README.md:48-49`).
Install | First start makes the root key in Keychain | signature | – | – | low | Touch ID. The window shows the key and the address (`Welcome.tsx:61-70`).
Install | Accepts terms and opens the node; joins peers | decision | – | – | med | `peer_network: true` (`store.rs:753`). Joining on a live chain needs an ERC-8004 registration (`peers.rs:364-366`).
Install | "Backup key: Not built yet"; 24-word phrase | concept | – | – | med | `Welcome.tsx:74-76`, `Wallet.tsx:487`
Local | Makes an agent key by hand | tx + concept | cap | node | high | Every API/MCP call needs a Bearer token (`api.rs:56-61`), shown once (`Wallet.tsx:431`). Making one sends a tx (`main.rs:307-317`).
Local | Pastes the token into the agent's MCP config | decision | – | – | med | `README.md:105-113`
Local | The agent calls `unbrowse_do`; a route is learned | wait | – | – | low | Routes from the owner's browsing are `yours=true` and never listed (`learn.rs:1295`, `autolist.rs:93`).
Sign-in | "Sign in with Privy" opens `/link` | decision | – | – | med | `link.rs:52-55,188-202`
Sign-in | Email or Google one-time code; Privy makes a wallet | signature | – | – | low | `link/main.tsx:96,127`
Sign-in | Owner wallet signs the link; relay holds it 15 min | signature | – | – | low | `main.tsx:54`, `worker/index.js:53-79`
Sign-in | Waits for the sponsored start | wait | – | – | high | The parameter mismatch above; times out after 10 minutes.
Sign-in | Node key delegated to UnbrowseAccount (EIP-7702) | tx | – | sponsor | med | Only on the unmerged `spec-onboarding` branch (`sponsor.rs:5-13`).
Sign-in | Registers the ERC-8004 identity with the node key | tx | ≈0.0225 | sponsor, else node | med | `erc8004.rs` `ensure`/`publish`. The identity isn't the Privy wallet's.
Funding | Sends USDC to the node address, not the Privy wallet | payment | ~0.75 USDC | user | high | No on-ramp, CCTP or Gateway. Two addresses (`Welcome.tsx:184-189`).
Funding | Website faucet "start grant" | payment | 0.25 gas + 0.50 deposit | site | – | `faucet.js:1-15`, `wrangler.jsonc:48-49`. The deposit is the removed credit.
Funding | Node approves and deposits up to the 0.50 floor | tx | 0.50 USDC | sponsor, else node | low | `chain.rs:1472-1557`
Paid call | Node picks an entry, fee ≤ 0.05, no prompt | payment | ≤0.05 | – | low | `api.rs:629`
Paid call | Agent key signs a running voucher | signature | – | – | low | With no agent key, free routes only (`main.rs:1135`).
Paid call | Payee claims (`claimBatch`) | tx | 0.018, then ~0.002 a line | payer | low | `chain.rs:2837`
Paid call | A route paid with a vault card | decision | card | – | med | The owner approves every time (`api.rs:477-512`).
Listing | Route qualifies after 3 days or 5 passed runs | wait | – | – | med | `autolist.rs:28-31`
Listing | `setFee` + `listEntry` + `postRoot` | tx ×3 | ≈0.0069 | node | high | `autolist.rs:183`, `main.rs:900-910`
Listing | No preview of routes to share | concept | – | – | med | R2.8 asks for one; only a log notice (`autolist.rs:359-370`).
Payout | Another node's call passes; payee claims | payment | 55% of fee | payer | low | `LeanSettlement.sol:1332`
Payout | Up to half of each claim swapped to UNB for the bond | concept | UNB | – | med | No note before the first payout (R1.35).
Payout | Vesting, 14 epochs | wait | – | – | high | `LeanSettlement.sol:181`
Payout | `withdrawVested` to the node address | tx | ≈0.0023 | node | med | Needs gas at the node address.
Bond | Optional: approve UNB + `postBond` | tx ×2 | UNB | node | med | `Wallet.tsx:196`, `chain.rs:1580`
Verify | Sets `auto_stake_unb` in settings or the CLI | decision | UNB budget | – | high | No switch in the window (`Settings.tsx:44-49`).
Verify | Needs free bond UNB | concept | UNB | – | high | Comes only from the withheld fill or bought UNB.
Verify | `stakeOn`/`unstakeFrom`, checks, `collectPool` | tx | 0.003–0.004 each; checks ≤0.10/epoch | node | med | `autostake.rs`
Verify | 30-epoch cooling; fraud risk | concept | – | – | med | R6.24, R6.31
Delegate | Approve UNB + `delegate` | tx ×2 | UNB | user | med | `chain.rs:1768`
Withdraw | `requestWithdraw`, 2 epochs, `withdraw` | tx, wait, tx | deposit | node | med | `chain.rs:1564-1578`
Withdraw | Moves USDC from the node to the owner's wallet | – | – | – | high | No send command. The only way out is exporting the 24-word phrase.
Withdraw | Unbonding, 30 epochs | wait | UNB | node | med | `chain.rs:2078`

## Where the code contradicts what's been decided

1. **The fee credit was removed.** The node side is clean, but the website's faucet still grants a 0.50 USDC deposit (`faucet.js`, `wrangler.jsonc:45-51`).
2. **The sponsor pays gas only (R9.20).** The node's third sponsored write is approve + deposit (`sponsor.rs:57-67,93-94`). The writes R9.20 does allow (roots, the fee, agent keys, claims and vested withdrawals) aren't sponsored.
3. **No confirmation (R1.31).** Card payments ask the owner every time (`api.rs:501-512`). The website says writes need confirmation (`Node.tsx:91`).
4. **Local until sign-in, then listed by default (R2.8, R1.35).**
   - Listing never checks for a sign-in link (`autolist.rs:186-199`).
   - The node joins peers before sign-in.
   - Browsed routes are never listed.
   - There is no preview.
5. **Identity and keys are never shown (R1.13, R1.20).**
   - The window shows the key, address, identity, agent keys, the phrase and the bond.
   - The node key registers the identity, and no agent key is made at sign-in.
6. **One switch (§75.3).** "Earn from routes I use" isn't in the window, and "Serve routes for others" reads as a second earning switch.
7. **Arc's contracts first (§75.4).**
   - UnbrowseAccount overlaps Multicall3From and an EntryPoint paymaster.
   - `deploy_shared` has no mainnet guard against stand-in UNB and pool (`chain.rs:1019-1033`).
   - Permit2, CCTP, Gateway, Multicall3From and the CREATE2 factory are unused.
   - EIP-3009 pay-on-fetch (R4.30) isn't built.

## Fixes, ranked by users lost

1. **The website's install line points at the hosted service.** Show `npm i -g unbrowse && unbrowse connect`. *Website; the owner approves the merge.*
2. **Anvil is required even for local use.** Start it only for a devnet, and default releases to the testnet. *Product, ops.*
3. **The agent key is made by hand.** Make agent 0 at first run and have `unbrowse connect` register it. *Product.*
4. **There's no paid network.** Deploy on the testnet, commit the network file, and add the mainnet guard. *Ops, contract.*
5. **The sign-in sponsor hangs.** Drop it for payers, or fix the parameter and remove the deposit write. *Product, owner's call.*
6. **Funding needs two addresses and has no on-ramp.** Fund the node from the Privy wallet on `/link`, or make the Privy wallet the payer with a spending key under it. *Product.*
7. **Earnings get stuck at the node address.** Withdraw straight to the linked owner wallet. *Product.*
8. **An earner with no USDC can't list.** Use `showAndClaim`, then relayed writes repaid from claims. *Product, then contract.*
9. **Routes from the owner's own browsing are never listed.** Privacy against R2.8. *Owner's call.*
10. **UNB, the bond and the keys are on show.** Move them under Advanced, and add the one-time bond note. *Product.*
11. **There's no verify switch in the window.** Add one toggle with a default budget and the risk spelled out. *Product.*
12. **The app isn't notarized, and the website copy is stale** ("trial credits", "email link sign-in"; `Node.tsx:12,57`). *Ops, website.*

Items 3, 4 (the guard), 5 (the parameter only), 6, 7, 10 and 11, and the listing gate of item 4 under the contradictions, were passed to the unbrowse-core work for §75. Items 5 (dropping the sponsor), 8 and 9 wait on the owner.

## Contracts on the path

- **Ours:**
  - Settlement (LeanSettlement, no admin);
  - Bond (a library);
  - Listings;
  - RouteStakes and RoutePool;
  - FraudCourt;
  - the DNSSEC verifier (vendored from ENS; Arc has none);
  - UnbrowseAccount (the EIP-7702 delegate);
  - the USDC, UNB and pool stand-ins, for devnets only.
- **Arc's:**
  - ERC-8004 IdentityRegistry, used;
  - the Reputation and Validation registries, unused (R1.16);
  - USDC, used through approve + deposit;
  - Permit2, CCTP, Gateway, Multicall3From and the CREATE2 factory, all unused.

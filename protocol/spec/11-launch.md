## 11. Staged launch, safety gates and handover

*Informative:* Opening an unproved financial network to the public invites avoidable losses, while keeping a founder in control forever defeats decentralisation. Unbrowse sequences launch across four explicit stages gated by empirical pilot measurements, formal audit and legal review, tracking decentralisation transparently as community listings overtake initial seed routes.

### 11.1 Four launch stages and pilot measurements

**R11.1** Network rollout proceeds sequentially across four phases: (a) genesis token mint (completed), (b) closed pilot, (c) public opening, and (d) operational handover. Each post-token phase begins only after the preceding phase has operated under real workloads.

**R11.3** The closed pilot exercises the complete protocol end to end: deposits, vouchers, batch claims, free-failure bounds, peer serving and dark-entry backoff, listing roots, route coins, limit-order bounties (`coin.bounty-confirm`), domain escrow, and collateral ranking with browser fallback. It MAY run on Arc mainnet using real USDC and UNB restricted to named pilot operators (`open.pilot-coins` tracks pilot configuration for route coins), following testnet integration runs.

*Note:* R11.3's references to entry bonds and legacy stake-bounties are superseded (`bond.none`, `coin.bounty-launch`).

**R11.4** The pilot is private and unannounced, involving named full-node operators and roughly {{launch.pilot_agents:n}} participating agents (predominantly in light mode) over a duration to be set ({{launch.pilot_length}}, open), with zero free UNB distributions.

**R11.5** Although UNB minted at genesis prior to the pilot (R9.1), public opening is gated strictly on satisfying all three conditions of R11.8 rather than a calendar date. Once deployed, Settlement enforces no minimum operator count or per-operator market-share cap.

**R11.10** *(client†)* The closed pilot measures and publishes empirical benchmarks for:

- serving cost per route-month;
- detection latency and backoff accuracy for dark entries serving zero bytes (R7.11);
- payment-graph link-analysis recall on self-paying wallets;
- cost and true-positive catch rate of local LLM semantic checks;
- whether contributors learn to fingerprint canary probes;
- false-failure reporting rates across callers; and
- median time for peers to relearn and replace broken routes after site changes.

**R11.11** Empirical pilot findings calibrate the proposed parameters in Annex A, with any updated values and data sources published prior to public mainnet contract deployment (R10.12).

### 11.2 Pre-opening audit and legal gates

**R11.8** Public network opening is blocked until all three gates pass:

- (a) independent smart-contract security audits covering token distribution, cliff locks, settlement and route-coin contracts, with all findings published, resolved and cross-checked against machine-verified specifications (`formal/launch_defs.json`);
- (b) written legal counsel opinion covering team, treasury and reserve token lines alongside the automated buy-and-burn; and
- (c) publication of R11.10's core pilot measurements (at minimum the first four metrics).

Because UNB minted at genesis before gates (a) and (b) completed, that sequencing risk MUST be disclosed prominently in all public papers and documentation until both gates clear.

**R11.9** Legal review under R11.8(b) SHOULD additionally evaluate public pool terms, card on-ramps, market-making agreements, limit-order bounties, the {{pool.trade_tax}} swap fee, disclosed team launch purchases, securities classification of staked route-coin USDC payouts (`open.counsel`), public token communications, pre-audit genesis risk, and automated bot-challenge handling during browser walks.

### 11.3 Public disclosures and founder handover

**R11.6** Prior to public opening, Unbrowse MUST publish verifiable disclosures covering: wallet addresses holding every R9.3 genesis line, team and treasury lock contracts, the utility-contract reserve address, public pool terms and LP lock ({{pool.seed_lock}}), swap-fee recipient, team launch purchases and wallet addresses (R9.4a), any market-maker arrangements, routes listed and served by founder nodes, off-path company infrastructure (R11.13), and any treasury UNB acquisitions.

**R11.12** During early network growth, a single operator (including the founder) may account for most listed routes while early callers have brief track records; both concentration facts MUST be disclosed plainly.

**R11.13** Until community listings overtake initial coverage, the founder remains the network's primary operational trust point, which MUST be disclosed across three dimensions:

- holder of staked route coins acquired on standard terms as the sponsor half of early bounties (R8.12, disclosure format tracked under `open.treasury-staker`), with zero privileged bounty path;
- custodian of cliff-locked team ({{allocation.team}}) and treasury ({{allocation.treasury_1}}, {{allocation.treasury_2}}) allocations (R9.12) plus up to {{allocation.team_launch_buy_max}} in disclosed open-market launch buys (R9.4a); and
- operator of off-path release signing and opt-out usage telemetry, neither of which sits on the API execution path or can move balances or alter routes.

**R11.14** Handover progress is tracked publicly by the founder's share of live listed routes (alongside pilot-measured share of paid picks); slower third-party listing slows handover and MUST be reported transparently.

**R11.7** Handover proceeds organically from opening without contract changes: independent contributors' routes compete alongside and replace early founder listings on rank, and bounties require zero administrative handover because every sponsor confirms or releases by verified use (`coin.bounty-confirm`) with no central judge.

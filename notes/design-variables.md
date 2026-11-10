# UNB design variables: what we choose, what the world sets, and which settings are best (26 Oct 2026)

*Records the design as of 26 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Owner, 26 Oct 2026: "are you sure that when you did all simulations you reflected on every proper variable that can be tweaked and found the optimal configuration in lean? you seem to miss out on a lot of things."

**Answer: no, until now.** The calculator (branch `sim/calculator`) moves one input at a time and never searched for a joint optimum. The Lean files proved what hand-picked settings guarantee (5 seats, 3 of 5, fee = half the rebuild cost, 1B cap, 48-month halving, 100 UNB per paid dollar). They did not prove those settings best, and several were never questioned. This note lists every variable, says which were tuned, searches the design jointly, and proves optimality where it can be proved.

**Sources.** Baseline: §33 of `notes/unb-spec.md` on branch `proposal/earned-unb-2026-10-26` (PR #3) and whitepaper Draft 51 (branch `whitepaper/v50-ssot`, Annexes B-D). Measured rebuild cost: `sim/rebuild-2026-10-26/` on the proposal branch. Calculator inputs: `calc/params.toml` on `sim/calculator` at 4316407. New here: `sim/design-opt-2026-10-26/` (joint search, `python3 -I sim/design-opt-2026-10-26/optimize.py`, writes `RESULTS.md`) and `formal/UnbDesign.lean` (19 theorems, checked by `sh formal/run_mc.sh`). Nothing here is decided.

**Labels.** PROVEN = a Lean theorem, for every input. SIMULATED = the joint search in this branch, over the ranges stated. MEASURED = a measurement with its source. UNMEASURED = nobody has measured it; a range is a search interval, not an estimate. DECIDE = a value only the owner can set.

## 1. The short answer

- **73 variables**: 45 we choose, 28 the world sets (tables in §3).
- **Never tuned before tonight: 38 of the 45 design variables** (marked "never" in §3). 7 had been swept one at a time or measured; none had been searched jointly.
- **Top five misses** (details in §5):
  1. **Release at a fixed number of UNB per paid dollar is unsafe at every rate tried.** The token's price rises with paid use, so a fixed rate pays more dollars per faked dollar as the network grows. 0 of 1,120 fixed-rate designs pass every corner. §33.4 as proposed makes faking demand pay in all 16 corners tested, and at 20 times annual use and $250k a month it releases 2.5 times paid use in value.
  2. **With the 60/30/10 split, the only safe issuance is zero** (`no_share_no_issuance`). A self-dealer holding every role gets every fee back (`Unb.wash_own_everything`), so nothing stops it but the cost of a fake payer, which was never modelled.
  3. **The token can pay contributors at most the cost of faking one payer, divided by 1.5, per new payer** (`net_subsidy_le`). With the two-hop check that is $0.13. With a card and identity check it is $0.67 to $67, depending on a number nobody has measured.
  4. **The launch gate can be faked for about $5** with the 60/30/10 split: 25 fake payers at a $0.20 record each, the same $25k recycled through the attacker's own routes (`gate_free_without_share`).
  5. **Bribing honest holders was outside every bound.** Reading a key cannot be detected (p_detect_read = 0, Lewis 26 Oct), so a holder loses nothing by selling its piece. Secrecy holds against strangers, not against a buyer. The same gap empties Option B: an earned bond nobody can lose costs an attacker only its carry, $8.33 a month per $1,000 at 10%.
- **Recommended configuration** (§6). Seats: keep 3 of 5, proven the unique balanced threshold for 5 seats (`majority_unique_odd`) and the cheapest that meets the policy in §2 at 99% availability (SIMULATED). Add positions from randomness drawn after registration, and make an identity take all the seats it is assigned or none. Set the fee per seat at ⌈1.5 × rebuild / 3⌉ less the gas the seat already burns: $0 against the scripted engine, about $0.063 against a model-driven rebuild (PROVEN tight, `minFee_least`). Do not promise secrecy. Issuance: release in dollars of UNB at the pool price, never a fixed UNB rate; count only each payer's first $10 to $50; verify payers by card or invoice; v = min(1/1.5, b + fake-payer cost / (1.5 × cap)) per counted dollar. Split: add a 5% upkeep share (the 60/30/5/5 fork). Gate: count only verified payers.
- **Proven vs simulated vs unmeasured.** Proven: the least seat fee and its tightness, that the cheapest safe threshold is the largest available one, the majority threshold, the wash bound and its zero-share corollary, the per-payer subsidy ceiling, the exact halving condition, the cost to fake the gate. Simulated: which (n, t) wins under the policy, what random placement saves, how many fixed-rate designs survive, upkeep and holder funding as the map grows. Unmeasured, and each can change the answer: the cost to fake a verified payer, how often routes break, holder uptime, what UNB will be valued at, rebuild cost on login and hard-walled sites.
- **The one measurement that would most change the answer: what it costs to fake one payer the protocol accepts as unrelated.** It sets the ceiling on everything the token can pay ($0.13 to $67 per new payer, a 500-fold range, §6.7), the cost of faking the launch gate, and whether paid-use issuance is worth having at all. Second: how often routes break, which moves upkeep and seat cost by a factor of 20.

## 2. The objectives, written down

The earlier runs had pass marks but no objective. These are the ones searched:

| Block | Objective | Constraints, in every corner of the ranges at once |
|---|---|---|
| Seats | least honest cost per route-month (seat fees per key version + gas + holder running cost) | attack cost per route read ≥ 1.5 × rebuild cost, for rebuild cost from $0.00017 to $5; availability ≥ α at holder uptime 0.90 to 0.999; policy (DECIDE): t ≥ 2, so no single holder can leak, and blocking share ≥ 0.5, so stalling a route takes half its seats |
| Issuance | most UNB value paid to contributors per new unrelated payer, net of the network share those dollars paid | faking demand never pays, margin 1.5; issued value ≤ paid use / 1.5 (token-economy-design C2); token value 1 to 30 times annual paid use; paid use $1k to $1.5M a month; 5 to 500 new payers a month; fake-payer cost at the low and high end of the payer check |
| Upkeep | the network share b that pays for relearning broken routes | b × paid use ≥ routes × breaks a month × relearn cost |
| Gate | dollars needed to fake it | as high as the gate's purpose needs (DECIDE) |

Margin 1.5 is Lewis's choice, after Durvasula and Roughgarden (arXiv 2407.21785, ITCS 2025): when attacks cost more than they pay by a margin, one loss cannot cascade into a much larger one.

**Why the blocks can be searched separately.** They meet only through the network share b, which pays upkeep, is what a self-dealer cannot recover, and is part of the gate's cost. The search sweeps b in every block. Seat results are per route, so they hold at every map size (`UnbSeats.attack_cost_ge_three_fees`), which answers the owner's point that the site count grows toward the size of the web.

## 3. Every variable

Columns: what it is; current value and where it came from; what it trades off; whether it was swept or optimised before tonight; precedent; recommendation; status.

### 3a. Design variables (45)

| # | Variable | Current value (source) | Trades off / moves | Tuned before? | Precedent | Recommended | Status |
|---|---|---|---|---|---|---|---|
| D1 | Supply cap | 1B UNB (DECIDED, Lewis 26 Oct) | nothing on its own: every result here depends on ratios, so the cap's size cancels. Only decimals matter (Draft 51 Annex B, open) | never | Bitcoin 21M, Helium 223M (docs.helium.com) | keep 1B; set decimals so a $0.001 call splits without rounding to zero | PROVEN irrelevant to the bounds (cancels in `halving_period_iff`) |
| D2 | Halving period T | 48 months (§33.4, "like Bitcoin") | early budget vs issued value vs longevity | swept alone (calc 12-96) | Bitcoin 210,000 blocks ≈ 4 years; Helium 2 years (HIP-20); Filecoin simple minting 6-year half-life (spec) | with dollar release (D3), T only sets how long supply lasts; any fixed-rate release needs T ≥ 6 × 1.5 × band months: 180 at band 20 | PROVEN (`halving_period_iff`, `halving_all_periods`) |
| D3 | Release basis | fixed UNB per paid dollar (§33.4) | a fixed rate pays more dollars per faked dollar as price rises | never | Helium Data Credits fixed in dollars ($0.00001 each, HIP-20); Ocean data farming bounded rewards by fees after wash consuming (Ocean blog, DF9-DF29) | **dollar-denominated**: v dollars of UNB at the pool's time-weighted price; before a market, a claim on v dollars of UNB at the first price after the gate | SIMULATED: 0 of 1,120 fixed-rate designs robust |
| D4 | Release rate r0 | 100 UNB per $ (§33.4, owner to set) | as D3 | never in the earned model | none | drop as a rule; if kept as a ceiling, safe values fall as paid use rises (table in RESULTS §2): at band 20, $25k a month and the two-hop check, at most 2.2 UNB/$ | SIMULATED |
| D5 | Payer check | two hops of funding + a payer record (§33.4) | cost to fake a payer vs friction for real buyers | never costed | airdrop Sybil filters (Arbitrum, LayerZero) catch clusters, not funded attackers; Filecoin Plus notaries (now allocators) vet clients by hand | card or invoice with identity checked, for every dollar that releases UNB or counts toward the gate | SIMULATED; cost UNMEASURED |
| D6 | Lifetime cap per payer u | none | how much one fake payer can farm | never | referral bounties; quadratic funding weights breadth of contributors (Buterin, Hitzig, Weyl 2018) | count only each payer's first $10 to $50 | PROVEN ceiling (`net_subsidy_le`) |
| D7 | Dollar cap v per counted dollar | none | pay per new payer vs wash and C2 | never | Ocean's DCV bound | v = min(1/1.5, b + fake-payer cost / (1.5 u)) | PROVEN (`wash_bound`, `net_subsidy_le`) |
| D8 | Burn of unearned budget | burned each epoch (§33.4) | a rolled-forward budget is what a later wash spree collects | never | Helium net emissions; Filecoin baseline minting releases only as storage grows | keep | not modelled further |
| D9 | Form of pre-gate earnings | non-transferable UNB balances (§33.8) | without a price, a UNB amount has no dollar bound | never | none | record dollars of UNB owed, converted at the first time-weighted price after the gate | follows from D3 |
| D10 | Founder share cap | open: 5, 10 or 20% (§33.7) | founder incentive vs builders' share (C11) | swept alone (calc F-runs) | Filecoin: 15% to Protocol Labs including 4.5% for its team, 5% foundation, 15% mining reserve (spec.filecoin.io, token allocation) | a value choice, not an optimum; disclose it | DECIDE |
| D11 | Price per call | market; $0.001 hosted, $0.01 illustrative (Annex B, pricing page 26 Oct) | revenue vs the buyer's own cost to do it | never | none | price against the buyer's all-in cost to self-serve, not the route: compute to rebuild is $0.00017 (measured), so what is sold is upkeep, reliability and no setup | UNMEASURED (buyer all-in cost) |
| D12 | Contributor share | 60% (Annex B constant) | contributor pay vs everything else | never | none | 60% | fixed by the split |
| D13 | Site share | 30% | site incentive vs pay held in escrow nobody claims (5% claim rate assumed) | never | none | 30% (Annex D forks open) | DECIDE |
| D14 | Holder share | 10% | seat funding on long-tail routes | never | none | 10% funds seats on every route up to 1M routes at $25k a month with scripted rebuild; at model-driven fees only 6% of 1M routes at $250k (RESULTS §4) | SIMULATED |
| D15 | Network share b | 0% (60/30/10); 5% in the 60/30/5/5 fork | the only share a self-dealer cannot get back: pays upkeep, bounds uncapped wash (v ≤ b/1.5), prices the gate | never | The Graph burns 1% curation tax and part of query fees to offset 3% issuance (thegraph.com/docs tokenomics); EIP-1559 burns the base fee | **5%, to the upkeep budget, never to holders or a treasury** (consistent with Draft 51's no buyback, no fee burn rule) | SIMULATED, PROVEN role |
| D16 | Skill split | 90/10 | outside this note | never | none | keep | not modelled |
| D17 | Seats per route n | 5 (Annex B) | storage and coordination vs availability and cost | never | Ethereum targets committees of 128 (TARGET_COMMITTEE_SIZE, eth2book) so random sampling rarely gives an attacker a supermajority | 5 | SIMULATED |
| D18 | Threshold t | 3 of 5 (Annex B, proposed) | reading share vs stalling share vs availability vs honest fee | never | Shamir 1979; majority thresholds in BFT | 3 | PROVEN balanced (`majority_balances`, `majority_unique_odd`); cheapest safe t is the largest available (`best_threshold`) |
| D19 | Placement | ring position H(agentId) at registration (Annex B) | registered and discarded ids grind positions: 217 registrations per chosen route at 200 honest (calc R1) | never | S/Kademlia crypto-puzzle node ids (Baumgart and Mies 2007); eclipse attacks (Heilman et al., USENIX Security 2015); drand and RANDAO beacons | positions from a beacon drawn after registration, per key version | SIMULATED (28% cheaper with D20) |
| D20 | Seat acceptance | not specified | with opt-in payment an attacker pays only where it reads, so random placement buys nothing | never (missed) | Ethereum validators cannot pick committees | all or nothing: take every assigned seat or none | SIMULATED |
| D21 | Fee per seat f | half the rebuild cost (§33.6, Option A) | honest cost vs attack cost | never (only the hand-picked value was proved) | Budish (NBER w24717): a one-off attack needs a one-off cost | ⌈1.5 × rebuild / 3⌉ less gas per seat; $0 scripted, $0.063 model-driven | PROVEN least and tight (`minFee_meets`, `minFee_least`) |
| D22 | Fee basis | flat | one fee overcharges easy routes or undercharges hard ones | never | Filecoin's 10x quality multiplier prices verified storage differently | by route class, from the learn record: scripted vs model-learned | SIMULATED |
| D23 | Seats per write | one write per seat implied | gas per seat | never (missed) | batching | batch; note that at one write per seat, gas alone ($0.006) already covers the scripted bound 70 times (`gas_alone_secures`) | PROVEN |
| D24 | Minimum per identity | $20 (§33.6, farming only) | farming grants vs entry | swept alone (calc X4) | Douceur 2002: only a cost per identity limits Sybils | keep for credit farming; it does nothing for secrecy | calc X4 |
| D25 | Earned bond (Option B) | fills from half of holding income (§33.6) | selection weight vs security | swept alone (calc F1-F6) | proof of stake counts stake only through slashing (Buterin 2016) | drop as security: undetectable reading leaves only the carry (RESULTS §6) | PROVEN (`bond_undetected_is_carry`) |
| D26 | Holder USDC fraud bond | open (§33.6 (ii)) | deters provable faults, not reading | never | Graph indexer slashing 2.5% of self-stake (docs) | size it to faults only; do not sell it as secrecy | DECIDE |
| D27 | What is slashable | provable fraud only (§9) | false accusations vs deterrence | never | Graph fishermen disputes | keep | DECIDE |
| D28 | Traceable key pieces | none | could make share selling attributable | never (missed) | traceable secret sharing (Goyal, Song, Srinivasan, CRYPTO 2021; Boneh, Partap, Rotem, CRYPTO 2024) | research item; tracing works against a reconstruction device, and a buyer who recombines once and keeps the plaintext leaves nothing to trace (our reading, UNVERIFIED for this use) | UNMEASURED |
| D29 | Re-key on each version | yes, pieces per version (§33.6) | fee per version vs stale-piece reuse | never (a hypothesis of the fee proof) | proactive secret sharing (Herzberg, Jarecki, Krawczyk, Yung, CRYPTO 1995) | keep | PROVEN as hypothesis of the fee bound |
| D30 | Re-share cadence | none between versions | a slow attacker gathering pieces over time (mobile adversary, Ostrovsky and Yung, PODC 1991) | never | proactive refresh each epoch | not needed for the fee bound (it charges per seat ever held); worth it only with D28 | not modelled |
| D31 | Insider ban | on (§33.7) | insider capture (calc Q11) vs fewer holders | swept (Q11) | none | keep | calc Q11 |
| D32 | Operator cap | 2% (calc pos brief) | concentration vs Sybil splitting | never (DECIDED in the calc brief, not swept) | Ethereum has none in protocol | keep as a client rule; splitting defeats it | not robust to Sybils |
| D33 | Unbonding | 30 epochs | exit speed vs time to catch faults | never | Ethereum exit queue | keep | not modelled |
| D34 | Withholding eviction | 1 to 32 epochs (Annex B) | stalling vs false eviction | simulated once (E5) | none | keep | market_mc E5 |
| D35 | Probe cadence for broken routes | not set | detection delay vs probe cost | never | none | set from the break rate once measured | UNMEASURED dependency |
| D36 | Pay for relearning a broken route | not set | upkeep vs budget | never | Ostrom: those who use a commons pay to maintain it | from the 5% upkeep share, per relearned version | SIMULATED need (RESULTS §3) |
| D37 | Relearn method | scripted engine or model | $0.00017 vs $0.126 a route | measured, not chosen | none | scripted by default: with a model, upkeep of a 1B-route map needs 25 times all revenue at $250k a month (RESULTS §3) | SIMULATED |
| D38 | Gate: paid use | $25k a month (§33.8) | time to market vs pricing hope | never | Draft 51 §18: one measured month | keep | DECIDE |
| D39 | Gate: payers | 25 | as above | never | none | keep | DECIDE |
| D40 | Gate: months | 3 | as above | never | none | keep | DECIDE |
| D41 | Gate: which payers count | "unrelated outside payers" | at b = 0 the volume test is free to fake | never (missed) | none | verified payers only; with b = 5% faking costs $3,755 to $6,250 (RESULTS §5) | PROVEN (`gate_free_without_share`) |
| D42 | Margin m | 1.5 (DECIDED) | safety vs cost | never (a target, set by Lewis) | Durvasula and Roughgarden | keep | DECIDED |
| D43 | Availability target α | never set | t and n | never (missed) | none | 99%, since a failed fetch falls back to the browser (Draft 51 A8). At 99.9%, 3 of 5 needs holder uptime of at least 0.953 (§6.1) | DECIDE |
| D44 | Blocking-share floor | never set | stalling vs reading | never (missed) | BFT one-third | 0.5 | DECIDE |
| D45 | Bribe floor (t ≥ 2) | never set | a single holder can leak at t = 1 | never (missed) | none | t ≥ 2 | DECIDE |

### 3b. Environment variables (28): measure or sweep

| # | Variable | Value or range (source) | What it moves | Status |
|---|---|---|---|---|
| E1 | Rebuild cost per route | $0.00017 scripted, $0.0010 at a cloud-browser price, $0.126 model-driven median (n = 26); $0.38 calc rerun; hard and login sites up to $5 assumed | seat fee, copy value, buyer's alternative | MEASURED, hi UNMEASURED |
| E2 | Learn success per attempt | 26 of 35 (74%) scripted, one attempt | rebuild cost per kept route | MEASURED |
| E3 | Route breaks per month | 0.01 to 0.2 (calc flywheel.route_decay) | upkeep share, seat fees per month, copy shelf life | UNMEASURED |
| E4 | Holder uptime q | 0.90 to 0.999 | which (n, t) meets α | UNMEASURED |
| E5 | Holder running cost per seat | $0 to $0.0001 a month | n | UNMEASURED |
| E6 | Gas per write | $0.006 (Draft 51 §12) | seat cost floor | DOCUMENTED |
| E7 | Honest holders H | 20 to 2,000 (calc) | grinding cost, small-ring odds | UNMEASURED |
| E8 | Routes R | 1,019 today (641 sites × 1.59), growing toward the web, swept to 1B | upkeep share, long-tail seat funding | MEASURED today, UNMEASURED path |
| E9 | Routes per site | 1.59 (1.18 to 3.12) | R | MEASURED partly (200 of 641 sites listed) |
| E10 | Paid use a month | $0 today; swept $1k to $1.5M | everything | MEASURED $0 |
| E11 | Growth of paid use | 0 to 50% a month (calc) | price path under the valuation model | UNMEASURED |
| E12 | New unrelated payers a month | 5 to 500 | issuance released | UNMEASURED |
| E13 | Spend per payer | not modelled beyond the cap | how much of paid use counts | UNMEASURED |
| E14 | Demand skew over routes (Zipf s) | 0.6 to 1.5 (calc) | share of routes that fund their seats | UNMEASURED |
| E15 | Calls per paid dollar | 100 ($0.01) or 1,000 ($0.001) | holder income per route | DOCUMENTED / MEASURED |
| E16 | Token value / annual paid use (band) | 1 to 30; Lewis's target band 10 to 30 | dollars per UNB released | UNMEASURED |
| E17 | Cost to fake a payer | two-hop $0.20 to $1; card and identity $1 to $100 | the token's whole pay ceiling | UNMEASURED: **the one to measure** |
| E18 | Attacker horizon | 1 to 12 months held | bond carry | UNMEASURED |
| E19 | Attacker capital cost | 3 to 30% a year (calc) | bond carry | UNMEASURED |
| E20 | Bribe price per honest holder | about zero when reading is undetectable | real cost of reading | UNMEASURED; argued from Bonneau 2016 |
| E21 | Chance reading is detected | 0 (DECIDED, Lewis 26 Oct) | slashing as a cost | DECIDED |
| E22 | Chance a leak is traced | 0 without D28 | bribery cost | UNMEASURED |
| E23 | Buyer's all-in cost to self-serve | not measured | price ceiling | UNMEASURED |
| E24 | Contributor reservation pay | $100 a month assumed (calc) | supply | UNMEASURED |
| E25 | Site claim rate | 5% assumed | escrow held unclaimed | UNMEASURED |
| E26 | Token crash and volatility | -80% stress (DECIDED); 0.2 to 1.5 a month | bonds in UNB | DECIDED stress |
| E27 | Lending market for UNB | none at launch assumed | rented stake | UNMEASURED |
| E28 | Copy value above rebuild cost | not measured: time to market, hard routes | whether rebuild cost bounds the prize | UNMEASURED |

Tuned before tonight (design): D2, D10, D24, D25, D31 (swept one at a time in the calculator), D34 (simulated once, E5), D37 (measured, not chosen). Never: the other 38.

## 4. What the literature says, and where we depart

- **Threshold sharing (n, t).** Shamir (1979) gives t of n with any t. Committee-sampling systems choose large committees so that a random draw rarely hands an attacker a supermajority: Ethereum targets 128 per committee (eth2book, TARGET_COMMITTEE_SIZE). We use 5. That is fine only because the fee bound does not rely on random draws; with random placement alone, 5 seats leak routes to attackers holding well under half the identities (`UnbSeats.capture_formula`). Departure: we use a small committee priced per seat, not a large one secured by sampling.
- **Proactive resharing and mobile attackers.** Herzberg, Jarecki, Krawczyk and Yung (1995) refresh pieces so that pieces from different periods do not combine; Ostrovsky and Yung (1991) name the attacker who corrupts holders one at a time. Our fee bound charges per seat ever held, so it does not need refresh. Neither defends against a holder selling its current piece.
- **Selling pieces.** Bonneau (FC 2016 workshops, "Why buy when you can rent?") shows that long-term stake does not stop short-term bribes, and that every holder must refuse them, a tragedy of the commons. Traceable secret sharing (Goyal, Song, Srinivasan 2021; Boneh, Partap, Rotem 2024) makes sold pieces attributable to a tracer holding the buyer's reconstruction device. Our design has no answer to bribery; §33.6's recommended line "secrecy is not promised" is the honest one.
- **Sybil cost and placement.** Douceur (2002): without a cost per identity, one actor can be many. S/Kademlia (Baumgart and Mies 2007) makes node ids expensive to choose; eclipse attacks on Bitcoin (Heilman et al. 2015) show what placement grinding buys. ERC-8004 hands out ids from a counter, but the next id is public, so register-and-discard grinds (calc R1). A beacon after registration removes it.
- **Cost of corruption against profit from corruption.** The proof-of-stake frame (Buterin's 2016 design philosophy; Durvasula and Roughgarden 2024) needs the cost to be lost in the attack: slashing. Budish (2018) adds that a one-off attack must meet a one-off cost, which is why the seat fee is paid per seat, not per month. Where reading cannot be detected, stake is no cost at all; that is why Option B fails as security.
- **Issuance.** Bitcoin releases on a clock, not on use, and pays security, not users. Filecoin's baseline minting releases only as storage grows, and Filecoin Plus weights verified deals 10 times, with notaries vetting clients. Helium's burn-and-mint fixes Data Credits in dollars and halves HNT every two years (HIP-20); its earlier coverage rewards paid for supply nobody used. Ocean's data farming learned that rewarding consume volume invites wash consuming, and bounded rewards by fees paid until wash consuming no longer paid (Ocean blog, DF9 to DF29). Burn-and-mint equilibrium (Samani, Multicoin, 2018) ties issuance to burned fees. Our §33.4 departs from all of these in one way that matters: it pays a fixed token amount per paid dollar with no share of that dollar destroyed and no per-payer limit. Every precedent that rewarded use had to add one of those.
- **Curation and upkeep.** The Graph burns a 1% curation tax and issues about 3% a year to indexers (thegraph.com docs); indexers are slashed 2.5% of self-stake for bad proofs. Arweave prices permanence as an endowment assuming storage cost falls 0.5% a year (Arweave docs and ArDrive; we did not check the yellow paper itself). Ostrom (1990): a commons lasts when users pay for its upkeep and monitors are not the claimants. Samuelson (1954) and Olson (1965): per-use payment under-supplies shared upkeep. Our upkeep share b is the Ostrom answer; Draft 51 pays for relearning only through the contributor's own fees.
- **Holding demand.** Spending creates little lasting demand (Buterin 2017, "On medium-of-exchange token valuations"; Samani 2017 on velocity). Nothing in this note makes anyone hold UNB longer; that is deliberate. A design whose security needs a high token price fails in the crash case (calc Q1: a UNB bond is worth 22% of a dollar bond after -80%).

## 5. What the models missed

**Variables held fixed that should not have been.** The release basis (D3), the payer check's cost (D5, E17), a per-payer cap (D6), the network share (D15), seat acceptance (D20), the fee basis by route class (D22), seats per write (D23), traceability (D28), the availability target (D43), and the policy floors (D44, D45).

**Interactions never modelled.**
1. Price and release rate. Under Lewis's own KPI (token value = band × annual paid use), the dollar value of a fixed UNB release per paid dollar grows in step with paid use. Halving every 48 months cannot keep up with growth. Worked case at band 20 and m = 1.5: the budget binds above $104k a month, and from then on period-0 issuance is worth 6 × 20 / 48 = 2.5 times paid use. Holding it at 1/1.5 needs T ≥ 180 months (`halving_period_iff`, with the decide checks for 48, 179 and 180).
2. The split and issuance. 60/30/10 returns every fee to someone a self-dealer can be. Proved: with no unrecoverable share, the only safe release is zero (`no_share_no_issuance`).
3. The split and the launch gate. The gate's dollar test is free to fake when b = 0 (`gate_free_without_share`).
4. Seat acceptance and placement. Random placement saves honest cost only if an identity cannot decline the seats where it would not read. With all-or-nothing, an attacker pays for 4.17 seats per route read at 3 of 5 instead of 3, so the honest fee per route drops from 1.67 to 1.20 times the target (RESULTS §1). With opt-in, it saves nothing.
5. Gas and the fee. At one write per seat, the $0.006 write already makes reading a scripted-rebuild route cost 18,000 micro-dollars against a 255 bound; the fee matters only against model-driven rebuilds.
6. Map growth and holder funding. Seat income per route falls along the Zipf tail as the map grows. At 1M routes and $250k a month, model-priced seats pay for themselves on 6% of routes; scripted-priced seats on all of them. At 1B routes and $1.5M a month, scripted-priced seats pay on 16% (RESULTS §4, s = 1.1).
7. Upkeep and relearn method. With model-driven relearning, upkeep of a 100M-route map at 5% breaks a month needs 2.5 times revenue at $250k a month; scripted needs 0.34% (RESULTS §3). A web-sized map is affordable only if relearning stays scripted.

**Attacks not modelled.** Bribing honest holders (§4). Faking the launch gate (§6.5). Washing before the gate into non-transferable balances that later convert (the pre-gate form, D9). An earned bond as a cost of corruption when nothing can be slashed (RESULTS §6).

## 6. The joint search

Script: `sim/design-opt-2026-10-26/optimize.py`, standard library, deterministic, under a second. Full output: `sim/design-opt-2026-10-26/RESULTS.md` and `results.json`.

### 6.1 Seats

94 designs (every n ≤ 9 and t ≤ n, both placements, plus committee sizes 16, 32, 128) × 2 batching choices, each checked in all 180 environment corners (5 rebuild costs × 4 uptimes × 3 running costs × 3 break rates).

| Availability target | Robust designs | Cheapest under policy t ≥ 2, blocking share ≥ 0.5 | Its worst-corner honest cost a route-month | 3 of 5 |
|---|---|---|---|---|
| 99% | 54 | 5 of 8 with beacon ($1.78); 3 of 5 with beacon within 1% ($1.80) | $1.78 | robust: $1.80 with beacon, $2.50 for any placement |
| 99.9% | 40 | 5 of 9 with beacon | $1.93 | **not robust**: at uptime 0.90 it is available 99.14% of the time; it needs uptime ≥ 0.953 |

Read: for n holders and threshold t written "t of n". At 99%, the cheapest are 5 of 8 ($1.78) and 3 of 5 ($1.80), within 1%; 3 of 5 needs 3 fewer holders per route and gives a higher blocking share (0.6 against 0.5), so it is recommended. At 99.9% and uptime as low as 0.90, 3 of 5 fails and 5 of 9 is cheapest. Which one is right depends on holder uptime, which nobody has measured.

The worst-corner dollar figures are set by the $5 rebuild case at 20% breaks a month. At the measured $0.126 and 5% breaks, 3 of 5 costs honest holders $0.0158 a route-month (RESULTS §7); at the scripted $0.00017 the fee is zero and only gas remains.

Without the policy floors, the cheapest robust design is 1 of 2 (1 of 3 at 99.9%): plain replication. That is what the numbers say when secrecy is worth only the rebuild cost and bribery is out of scope. The floors are a choice the owner has to make, not a result.

### 6.2 Issuance

2,520 designs (7 halving periods × 5 release bases × 4 network shares × 2 payer checks × 5 per-payer caps, with the dollar cap at its largest safe value) × 96 corners.

- Robust: 980. Fixed-rate designs with no dollar cap: 0 of 1,120.
- Best worst-corner net subsidy per new payer: $0.667 with a card and identity check (fake cost $1 at the low end), $0.133 with the two-hop check ($0.20). Every robust design with a dollar release reaches it, whatever its halving period, cap or share: exactly fake cost / 1.5, as `net_subsidy_le` says.
- §33.4 as written: faking demand pays in 16 of 16 corners; issued value exceeds paid use / 1.5 in 7 of 16, up to 3.75 times paid use at band 30.

### 6.3 Upkeep

b needed = routes × breaks a month × relearn cost / paid use. At 1M routes, 5% breaks, model-driven relearn: 25% of revenue at $25k a month, 2.5% at $250k. Scripted: 0.034% and 0.0034%. A 5% share covers scripted upkeep up to 1B routes at $250k a month (b needed 3.4%), and model-driven upkeep only on a small map (at 1M routes it needs $250k a month to get down to 2.5%).

### 6.4 Holders

Above (§5 item 6).

### 6.5 Launch gate

| Payer check | b | Cost to fake |
|---|---|---|
| two-hop | 0 | $5 to $25 |
| two-hop | 5% | $3,755 to $3,775 |
| card and identity | 0 | $25 to $2,500 |
| card and identity | 5% | $3,775 to $6,250 |

### 6.6 Earned bond

Per $1,000 of bond nobody can lose: $2.50 to $300 to an attacker, depending on capital cost (3 to 30% a year) and months held (1 to 12). That is carry, not security.

### 6.7 Sensitivity

| Input, across its range | Output | Low | High |
|---|---|---|---|
| fake-payer cost, card and identity | net subsidy per new payer | $0.67 | $66.7 |
| fake-payer cost, two-hop | same | $0.13 | $0.67 |
| breaks a month | upkeep share at 1M routes, $250k, model relearn | 0.5% | 10% |
| rebuild cost | seat cost per route-month | $0.00002 | $0.63 |
| holder uptime | seat cost (3 of 5) | no change while 3 of 5 stays available | |

Rebuild cost moves the seat answer most in relative terms, but it is already measured for easy routes, and the absolute amounts are cents. The fake-payer cost moves the token's whole job by 500 times and is not measured. That is why it is the measurement to make.

## 7. Lean: what is proved optimal, and what cannot be

`formal/UnbDesign.lean`, 19 theorems, Lean 4.35 core, no sorry; `sh formal/run_mc.sh` checks it with UnbEconomy.lean (46) and the Monte Carlo (0 mismatches).

| Theorem | Statement |
|---|---|
| `minFee_meets`, `minFee_least` | ⌈target / t⌉ is the least fee per seat that makes t seats cost the target: it meets it, and every smaller fee misses. Tight. |
| `gas_alone_secures` (+ decide check) | If gas per seat already reaches the target, no fee is needed: 3 × $0.006 against 1.5 × $0.00017 |
| `minFee_antitone`, `honest_cost_antitone` | A higher threshold never needs a higher fee, and never costs honest holders more |
| `avail_antitone`, `available_down` | Availability falls as the threshold rises; the available thresholds are a down-set |
| `best_threshold` | **The cheapest safe threshold is the largest one that meets the availability target** |
| decide checks | At uptime 0.9: 3 of 5 meets 99%, 4 of 5 does not, 3 of 5 misses 99.9% |
| `majority_balances`, `majority_unique_odd` | t = n/2 + 1 maximises the smaller of the seats needed to read and to stall; for 5 seats, 3 is the only such t |
| `wash_bound`, `wash_profitable` | Release worth v per faked dollar is safe with margin m iff m·v ≤ b; above b, faking pays |
| `no_share_no_issuance` | With no unrecoverable share (60/30/10), the only safe release is zero |
| `net_subsidy_le` | With a lifetime cap per payer, the net subsidy per new payer is at most fake-payer cost / m, whatever the cap or rate |
| `halving_period_iff`, `halving_all_periods` (+ decide checks) | Period-0 release under band × annual use stays within paid use / m iff T ≥ 6·m·band; then every later period does too. Band 20: 48 fails, 179 fails, 180 holds |
| `gate_free_without_share` (+ decide checks) | With b = 0 the gate costs only its fake payers: $5 at 25 × $0.20 |
| `bond_undetected_is_carry` | An earned bond that cannot be slashed costs an attacker only its carry |

**Not provable, and why.**
- *Which (n, t) is cheapest overall.* It depends on holder uptime and the availability target, both unset; `best_threshold` proves the rule (largest available t), not the number. The search fills in the number per corner.
- *That random placement saves 28%.* That is an expectation over random rings (n / max c(p)/p = 4.17 seats per route read at 3 of 5), true only on average and on large rings; small rings vary (calc R1: p10-p90 47.9% to 55.6% at 200 holders). It is simulated, not proved. The proved bound (`UnbSeats.attack_cost_ge_three_fees`) holds for any placement and is what the recommended fee rests on.
- *Anything about price.* The valuation model (band × annual use) is Lewis's KPI, not a law. `halving_period_iff` is exact under it and says nothing without it.
- *Bribery.* There is no bound to prove: without detection, a holder's price for its piece has no floor.

## 8. Recommended configuration, in one place

| Area | Setting | Why | Status |
|---|---|---|---|
| Seats | 3 of 5 | balanced (`majority_unique_odd`); cheapest under the policy at 99% (SIMULATED) | PROVEN + SIMULATED |
| Placement | beacon after registration, per key version; all-or-nothing seats | removes grinding; 28% lower honest fee | SIMULATED |
| Seat fee | ⌈1.5 × rebuild of the route's class / 3⌉ less gas: $0 scripted, $0.063 model-learned | least fee meeting the bound for any placement | PROVEN |
| Secrecy | not promised | bribery has no bound | argued (§4) |
| Option B bond | not counted as security | cost is carry only | PROVEN |
| Release | dollars of UNB at the pool's time-weighted price; pre-gate as dollar claims | fixed rates fail every corner | SIMULATED + PROVEN |
| Counted dollars | each verified payer's first $10 to $50 | caps what one fake payer farms | PROVEN ceiling |
| Payer check | card or invoice with identity | the two-hop check caps the subsidy at $0.13 | UNMEASURED cost |
| Split | 60/30/5/5, the 5% to upkeep | the only unrecoverable share; pays relearns; prices the gate | SIMULATED |
| Halving | any; 180 months or more if a fixed-rate ceiling is kept | `halving_period_iff` | PROVEN under the valuation model |
| Gate | $25k, 25 payers, 3 months, verified payers only | otherwise $5 to fake | PROVEN |

**What this means for the token, said plainly.** The token can pay contributors for bringing new paying customers, at most what faking a customer costs divided by 1.5. With today's two-hop check that is 13 cents a customer. Whether paid-use issuance is worth having depends on measuring what a verified payer costs to fake. If it is a few dollars, issuance is a small customer bounty, not a way to fund supply before revenue.

## 9. To measure, in order

1. Cost to fake one payer under a card or invoice check (E17).
2. How often routes break (E3).
3. Holder uptime (E4), which decides 3 of 5 against 5 of 9.
4. Rebuild cost on login and hard-walled sites (E1 high end).
5. The buyer's all-in cost to run its own browser agent (E23), the real price ceiling.

## 10. Where this note could be wrong (red team of its own results)

- **The valuation model.** "Token value = band × annual paid use" is Lewis's KPI, not a market fact. If UNB trades far lower, a fixed rate pays fewer dollars. It does not rescue §33.4: with no unrecoverable share, any release above zero lets a self-dealer profit (`no_share_no_issuance`), at any price.
- **Self-dealing on real sites.** A faker who washes through routes on sites it does not own loses the 30% site share, so those lines are not free. The bound assumes the faker lists routes on its own domains, which nothing prevents (`Unb.wash_own_everything`).
- **The seat worst case.** It is set by the $5 rebuild case, which is not measured. At measured costs the dollar amounts are cents; the ranking of designs does not change, because the fee is linear in the rebuild cost.
- **Random placement.** The 28% saving is an average over large rings. An attacker who leaves and re-registers to draw new positions pays for every seat it is assigned each time under all-or-nothing, so this is costly but not proved impossible.
- **The policy floors.** t ≥ 2 and blocking share ≥ 0.5 are choices. Drop them and replication wins. The note recommends them because a single bribed holder should not be enough, not because a number says so.

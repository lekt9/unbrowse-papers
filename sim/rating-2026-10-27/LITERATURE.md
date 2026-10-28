# Mechanisms for honest ratings and refund policing: the literature (27 Oct 2026)

A literature search done for the rating-mechanism simulation in this folder. The question: can callers be paid, or otherwise rewarded, for reporting honestly whether a route worked, without opening a door to laziness, collusion, bribes, Sybils or wash trading? Each entry is checked against a primary source or abstract unless marked **unverified**. Fit is judged against two constraints: signed-in responses never leave the caller's node, and any payout worth more than 5% (the burn share) of a faked payment makes self-payment profitable (`wash_bound`, `formal/README.md`).

Key to "Addresses": **H** honest pass/fail reports, **L** lazy raters, **R** false-failure refund abuse, **W** wash trading, **B** bought ratings, **C** bribery or collusion, **S** Sybils, **D** speed of detecting broken routes, **P** poisoned routes.

## Two findings that matter more than any one mechanism

1. **The refund right is cheap to get and loose once held.** A fresh identity earns it for about 20 × $0.01 = $0.20 and 2 days. After that it can falsely mark uses as failed up to 25% minus the route's true failure rate. Card networks act at about 1.5%: Visa's merchant "Excessive" threshold is 150 bps from 1 April 2026, with a minimum of 1,500 events a month. The fix is to judge a payer against what other payers saw on the same route in the same window, not against a fixed 25%.
2. **Only positive payouts are bound by the 5% burn share.** Peer-prediction rewards and bounty pools must stay below 5% of each payment dollar. Losing rating weight, losing the refund right, and forfeiting a deposit are not payouts, so they can be as large as the design needs.

## A. Peer prediction (paying for honest reports without knowing the truth)

| # | Mechanism | Source | How it works | Addresses | Known failure | Fit |
|---|---|---|---|---|---|---|
| 1 | Determinant Mutual Information (DMI) | Kong, SODA 2020, doi:10.1137/1.9781611975994.147, arXiv 1911.00272 | Two raters' shared tasks are split into halves. Score = det(M1)·det(M2) of the 2×2 joint answer tables. Truthful reporting is dominant once there are ≥ 2C tasks (4 for pass/fail) | H L C | Uninformative strategies score about 0; they gain nothing but aren't penalised. Assumes tasks are alike a priori | Good: only the bit is shared. Use as weight, or cap the money at 5% |
| 2 | Peer Truth Serum | Radanovic, Faltings, Jurca, ACM TIST 7(4) 2016, doi:10.1145/2856102 | Pays 1[match]/R(x) − 1, where R is the public share of answer x. Rare correct answers pay more, which removes the reward for herding | H L D | Needs a shared prior. With R(fail) = 0.05 a matching fail pays 19×, far over 5% | Partial: clip it, or use it as weight |
| 3 | Robust Bayesian Truth Serum | Witkowski, Parkes, AAAI 2012, doi:10.1609/aaai.v26i1.8261 | Each rater reports a bit plus a prediction of others' reports, scored by a shadowed quadratic rule. Incentive-compatible for n ≥ 3 with binary signals | H L | Binary only; uninformative equilibria remain | Partial: cheap for machines, adds a field |
| 4 | Peer prediction with heterogeneous users | Agarwal, Mandal, Parkes, Shah, EC 2017; ACM TEAC 8(1) 2020 | Cluster raters, then run Correlated Agreement within each cluster (ε-informed truthfulness) | H C | Clustering errors; a Sybil can pick its cluster | Good: payers do differ (mechanical vs semantic checks) |
| 5 | Output agreement with negative payments | Witkowski, Bachrach, Key, Parkes, HCOMP 2013 | +a for agreeing, −b for disagreeing; low-quality raters stay out. Banning negatives made the quality oracle 2–5× costlier | L H | Coordination on a fixed answer | Good: the penalty is a deposit, outside the wash bound |
| 6 | Machine-learning-aided peer prediction | Liu, Chen, EC 2017 | Score each rater against a classifier trained on other reports and task features | H L P | Poisoned reports poison the classifier | Good: features can be hashes |
| 7 | Collusion-resistant feedback payments | Jurca, Faltings, EC 2007, doi:10.1145/1250910.1250940; JAIR, arXiv 1401.3451 | A linear program finds the cheapest payment table under which coalitions of size k don't gain by lying | C B H | Needs a prior over route failure; exact theorems **unverified** | Partial: a tool for designing the rule |
| 8 | Tournament payments | Zhang, Schoenebeck, WWW 2023, doi:10.1145/3543507.3583334 | Fixed prizes by rank of peer-prediction score; limited liability, bounded budget | L H | Pool grows with faked volume unless capped; risk-taking **unverified** | Partial: the pool must be ≤ 5% of real volume |
| 9 | Evidence that peer prediction gets gamed | Gao, Mao, Chen, Adams, EC 2014; Shnayder, Frongillo, Parkes, IJCAI 2016 | In repeated play, people settled on uninformative equilibria. Replicator dynamics measure how large the region converging to truth is | C L | — | A test method: the simulation uses it |

## B. Bribery, collusion and private voting

| # | Mechanism | Source | How it works | Addresses | Known failure | Fit |
|---|---|---|---|---|---|---|
| 10 | MACI / receipt-free voting | Buterin, ethresear.ch 2019; maci.pse.dev. Benaloh, Tuinstra, STOC 1994 **(unverified)** | Votes encrypted to a coordinator; voters can secretly change keys, so a briber can't confirm a vote. ZK proof of the tally | C B | Coordinator trusted for privacy; key rental in trusted hardware (#11) | Poor for ratings (failure rates are public by design); partial for dispute juries |
| 11 | Dark DAOs (attack model) | Daian, Kell, Miers, Juels, hackingdistributed.com, 2 Jul 2018; Austgen et al., arXiv 2311.03530 | Cartels inside trusted hardware buy votes or keys with enforceable, invisible contracts | the threat to B and C | — | Design assumption: every rating can be bought at its marginal value, so make each worth little |

## C. Optimistic oracles and dispute games

| # | Mechanism | Source | How it works | Known failure | Calibration | Fit |
|---|---|---|---|---|---|---|
| 12 | UMA Optimistic Oracle + DVM 2.0 | docs.uma.xyz | Proposer bonds a claim; undisputed after the window. Disputes go to a commit-reveal vote of staked holders; the loser's bond goes to the winner | March 2025, $7M Polymarket market resolved "Yes" with no deal; one holder alleged to cast about 25% of the vote (The Block, Cointelegraph; disputed) | Window 2 h default (2 h–2 d); wrong votes slashed 0.05–0.1% | Partial: a "failed" claim as an assertion the contributor can dispute; re-run only for public routes |
| 13 | Reality.eth escalation bonds | realitio.github.io/docs/html/fees.html | Each new answer posts at least 2× the previous bond. The final right answer takes the wrong answers' bonds; anyone can call arbitration for a fee | The deepest pocket can escalate | bond_k = 2^k·b0 | Good for public routes (the last round is a re-run); poor for signed-in |
| 14 | Kleros courts | Kleros blog, "Parameterization of Kleros courts" | Staked jurors; each appeal round has 2M+1 jurors; incoherent jurors lose minStake·α | p+ε and arbitrator/case split attacks; General Court p+ε budget about 110M PNK | Coherence 0.917 (round 1), 0.779 (round 2), 0.886 overall; appeals 54 of 300 (2019); juries 3 → 7 → 15; appeal deposits 1.5–2× winner, 2–3× loser; about 14.5 days per round | Partial: too slow and costly per $0.01; batches only |
| 15 | Tellor tiered disputes | docs.tellor.io; TellorLayer paper 2025 | A dispute jails the reporter; slash by tier; the fee doubles each round up to the slash | Large holders can capture governance | Slash 1% / 5% / 100%; 2.5% to voters; 2-day vote | Good as a ladder for sizing penalties |
| 16 | The Graph fishermen + Arbitration Charter | GIP-0007; forum.thegraph.com | A fisherman disputes a signed answer; the arbitrator slashes and rewards the fisherman. A non-determinism bug is ruled a **draw**. Statute of limitations | Trusted arbitrator; current slash % **unverified** (Pinax 2024: 2.5%) | — | Good for the draw idea: a site change is a no-fault draw, unlike poisoning |
| 17 | Filecoin declared vs undeclared faults | docs.filecoin.io; spec.filecoin.io | A provider that declares a fault pays less than one caught by the check | Strategic declaration to dodge checks | Fault fee about 3.51 days of expected block reward per faulty day | Good: speeds detection with no payout |
| 18 | Livepeer caller-side checks and exit | forum.livepeer.org (Streamflow); Trail of Bits audit | On-chain slashing for transcoding was disabled; broadcasters spot-check with an ML verifier and leave bad orchestrators | Checking cost; no penalty beyond lost business | — | Good: this is the current Unbrowse design |
| 19 | EigenLayer intersubjective forking | Eigen Foundation docs and blog, 2024 | Faults that are agreed but not provable are slashed by forking the staking token | Mostly unbuilt at launch (CoinDesk, 1 May 2024) | — | Poor as a mechanism; useful taxonomy: objective vs intersubjective faults |
| 20 | Nexus Mutual claim assessment | docs.nexusmutual.io | Staked assessors vote; a late vote extends the deadline; a denied claimant's deposit pays the assessors | 2023: a fresh wallet staked 10k wNXM at the deadline (forum); reformed by NMPIP-261 | 3–6 days | Poor per claim |

## D. Reputation and Sybil resistance

| # | Mechanism | Source | How it works | Known failure | Calibration | Fit |
|---|---|---|---|---|---|---|
| 21 | EigenTrust | Kamvar, Schlosser, Garcia-Molina, WWW 2003 | t = (1−a)Cᵀt + a·p, with pre-trusted seeds | Weak when the seeds are inactive or malicious (Carchiolo et al. 2013) | Robust to 70% malicious peers in their simulation; a = 0.1–0.2 | Partial: the seed choice can be attacked |
| 22 | Beta reputation with forgetting | Jøsang, Ismail, Bled eCommerce 2002 | (r+1)/(r+s+2), with old evidence decayed by λ | No Sybil resistance alone | λ = 0.9–0.99 | Good for estimating route pass rates |
| 23 | Sybil-proof reputation | Cheng, Friedman, P2PEcon 2005; Seuken, Parkes, AAMAS 2014 | Symmetric reputation functions can't be Sybil-proof; flow- or path-based ones seen from one viewer can | The result is a limit | — | Warning: weighting by age, spend and spread is symmetric. It holds only because a rating costs real money, about $0.20 |
| 24 | Influence limiter | Resnick, Sami, RecSys 2007 (lower bound RecSys 2008) | A rater's influence is capped by reputation earned by a proper score on outcomes that come true later. Damage per Sybil ≤ ε | Slow to use newcomers' information | — | Good: no payouts, and outcomes (later uses) arrive by themselves |
| 25 | SybilRank / SybilGuard | Cao et al., NSDI 2012; Yu et al., SIGCOMM 2006 **(unverified)** | Short random walks from trusted seeds; Sybil clusters with few links to honest nodes rank low | Attackers who build links into the honest region | Tuenti: about 90% precision on the lowest-ranked 200K, against 5% for user reports | Good against wash rings on the payment graph |
| 26 | Cluster filtering | Dellarocas, EC 2000 (venue **unverified**) | Split a seller's ratings into two clusters and drop the inflated one | Handles inflation, not bad-mouthing | — | Partial |
| 27 | Pairwise-bounded QF / Gitcoin COCM | Buterin, ethresear.ch 5553, 2019; Gitcoin blog and forum | Discount each pair by how coordinated it is | Honest large groups are discounted; COCM gains are Gitcoin's own figures, no peer-reviewed paper found | k_ij = M/(M + overlap) | Good against rating rings |
| 28 | Reputation inflation; private feedback | Filippas, Horton, Golden, Marketing Science 41(4) 2022; Fradkin, Grewal, Holtz, Marketing Science 40(6) 2021 | 5-star share 33% → 85% in 6 years; 28.4% of private "won't rehire" became public 4+ stars. Hiding reviews until both sides submit cut retaliation and lowered ratings | Is itself the failure | — | Design rule: rank on pass/fail bits normalised per rater, hidden until the epoch closes |
| 29 | Markets for fake reviews | He, Hollenbeck, Proserpio, Marketing Science 41(5) 2022; Luca, Zervas, Management Science 62(12) 2016 | Bought Amazon reviews lifted ratings only briefly; about half were deleted, after more than 100 days; mostly bought for new, low-quality products. About 16% of Yelp reviews filtered | Is itself the failure | — | Calibration for the bought-rating attacker |

## E. Payments: chargebacks and refund policing

| # | Mechanism | Source | How it works | Calibration | Fit |
|---|---|---|---|---|---|
| 30 | Visa VAMP; Mastercard chargeback programs | Visa VAMP fact sheet 2025 (corporate.visa.com, text extracted); Mastercard figures second-hand (JPMorgan guide 2019, Braintree) | Ratio = (fraud reports + disputes) ÷ settled card-not-present transactions, monthly, with minimum counts | Visa acquirer 50 / 70 bps. Visa merchant Excessive 220 → 150 bps from 1 Apr 2026, with ≥ 1,500 events a month. Mastercard ECM 100 chargebacks and 150 bps; HECM 300 and 300 bps. Friendly fraud about 19–20% of disputes (Javelin 2025, second-hand) | Good, adapted: excess failures over the route cohort, with a minimum count |
| 31 | Visa Compelling Evidence 3.0 | Adyen and Checkout.com help pages (Visa's own rules not fetched) | A merchant beats a CNP fraud dispute with 2 earlier undisputed transactions, 120–365 days before, sharing identifiers | Covers reason code 10.4 only; 2026 changes **unverified** | Good: rebut a failure claim with other payers' concurrent passes on the same shape hash, using only hashes |

## F. Crowdsourcing quality control

| # | Mechanism | Source | Calibration | Fit |
|---|---|---|---|---|
| 32 | Gold questions, honeypots, Dawid–Skene | Oleson et al., HCOMP 2011; Dawid, Skene, JRSS C 28(1) 1979; Ipeirotis, Provost, Wang, HCOMP 2010; Gadiraju et al., CHI 2015 | 432 of 1,000 CrowdFlower workers failed at least 1 of 2 gold questions; 22.3% of MTurk Masters failed an attention check (arXiv 2101.04459). Workers learn to spot gold; Dawid–Skene breaks with a Sybil majority | Good for public routes (canaries); can't reach signed-in routes. Refund eligibility on the estimated false-fail rate rather than the raw rate |

## G. Markets and staked lists

| # | Mechanism | Source | Known failure | Fit |
|---|---|---|---|---|
| 33 | LMSR markets on "does this route work"; token-curated registries | Hanson, Information Systems Frontiers 5(1) 2003; Asgaonkar, Krishnamachari, arXiv 1809.01756 | Thin markets; contributors buy "yes" on their own routes. TCRs have both "accept all" and "reject all" equilibria | LMSR partial (signed-in callers could trade on private knowledge); TCR poor |

## Most promising five (before simulation)

1. Multi-task peer prediction on pass/fail bits (DMI, or Correlated Agreement within payer clusters), with canaries on public routes, rewarded as rating weight or forfeitable deposits rather than money.
2. The influence limiter for rating weight: a provable bound on damage per Sybil or bought identity.
3. Chargeback-style cohort monitoring with a minimum count, plus rebuttal by concurrent passes on the same shape hash, replacing the fixed 25% cap.
4. Declared vs undeclared faults, caller spot checks and exit, and a no-fault draw for site drift.
5. Payment-graph Sybil and ring detection (SybilRank plus pairwise discount), alongside the Lean wash bound.

## Not found or not verified

- No published figure for how widespread weight copying is on Bittensor. The docs say commit-reveal fails when miners' scores change little between commit and reveal.
- Resnick and Zeckhauser's exact eBay figures; Kittur et al.'s 48.6%; current Graph slash percentages; Mastercard tiers from a primary source; whether UMA's 65% threshold passed; the authors of COCM.
- Brave and Helium were dropped: only forum anecdotes, with no measured gaming rate.

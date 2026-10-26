# Draft 50 (26 October 2026): what changed and why

1. **Single source of truth.** The whitepaper now holds every current rule, number, decision and open question; the spec, companion papers, PRD, memo, notes and sim moved to `archive/` (same paths). Why: seven docs disagreed and agents read stale ones.
2. **New annexes.** B Parameters, C Decision log, D Open decisions, E Operations and pilot. Why: §18's lists and the spec's decision log needed one home each; `capture-audit.md` maps every archived item to its place.
3. **Positioning.** A drop-in browser for agents first; the shared index second. Registry count 641 sites (26 Oct), not 703.
4. **Free listing.** A listing is a contributor-signed record spread between nodes, no per-listing chain write. Any node posts Merkle roots of new listing hashes; no bond; earliest root wins; reserve pays about one root a day. The payout contract learns a listing at claim time. Why: listing cost and chain writes blocked contributors; commit/reveal and the running hash are gone.
5. **Zero-stake start.** No pledge until an entry earns. Floor, scaled pledge and holding pledge fill from payouts via the withheld half; write fees come out of the first claim batch; $0 before first payout. Honest cost stated: fraud on a never-paid listing has no pledge to burn. The $10 starter pledge is retired as a consequence.
6. **Stake stays pass/fail**, never a ranking weight; "stake gates capacity" wording removed.
7. **Bounties for missed requests.** Requester-funded escrow (dollars auto-bought to UNB), stacking, refund at deadline, paid on the requester's own first passed paid use; optional small capped treasury match paid only on other wallets' later use; never from the rewards reserve.
8. **Proposed, not decided (Annex D).** 5% newcomer share; dropping the $5 deposit; evidence-based public failure reports before any deploy; a written constitution; site-level rules; retroactive funding from leftover reserve; the 60/35/5 (and 60/30/5/5) split forks vs 60/30/10.
9. **Carried in from archived docs.** DNSSEC site proof, voucher line counters, `setSitePolicy`, the caller's code check and optional model check, 5-minute confirmation timeout, simulation figures, Lean assumptions, node app targets and milestones, fork-republish risk, competing-interests note.
10. **Stale wording fixed.** Descriptions on chain, reveal events, running hash and locked holding pledges replaced by signed listings and anchored holding records (§6, Table 3, Figure 3, Table 15).
11. **Proofs.** `formal/UnbEconomy.lean` 46 -> 54 theorems (zero-stake start: withheld never exceeds claimed, pledge reaches the requirement, fee from payout conserves); Monte Carlo T7, 470,000 scenarios, 0 mismatches.
12. **PDF.** `unbrowse-whitepaper-v50.pdf`, 70 pages. The v49 PDF is in `archive/`.
13. **Not changed.** The arXiv paper (`arxiv/`) is stale against Draft 50 (703 sites, commit/reveal, starter pledge); rewrite pending.
14. **Lands how.** Branch `whitepaper/v50-ssot` for owner review; not merged to staging.

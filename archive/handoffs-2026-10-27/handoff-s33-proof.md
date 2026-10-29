# Handoff: spec §33 proof + measurement (hub run 3eaac36dfa314afcb26a46b279348b58), paused 2026-10-26 at 85% weekly usage

Status: read-only so far. No files changed in formal/ or notes/. Nothing committed or pushed. PR #3 untouched.

## Done
- Read notes/unb-spec.md §33 (lines 1321-1458), formal/README.md, run_mc.sh (lean UnbEconomy.lean, then --run UnbMonteCarlo.lean; 46 theorems).
- memory-index search "unbrowse learning cost per route": NO measured per-route learn cost exists. Only: $0.67/route/mo upkeep (2026-10-24 price-path sim, assumed), 703 public sites in registry (2026-10-13, D38 status table). Both need re-checking.

## Analysis so far (UNVERIFIED in Lean yet; to be proven next)
1. Binomial is the wrong model. Seats = 5 nearest ring positions to H(route) among N=A+H identities. For a uniformly random route point, by exchangeability the 5 nearest are a uniform 5-subset -> capture prob is HYPERGEOMETRIC P(X>=3), X~Hyp(N,A,5). Binomial c(p) is only the N->inf limit. Realised fraction across routes is correlated (shared arcs), not independent per route.
2. Grinding breaks "nobody can place an identity next to a chosen route": agentId is free to choose, so attacker grinds keys off-chain and registers only ids whose H(agentId) lands next to target routes. Fix needed: position from a post-registration randomness beacon, or registry-assigned ids. Otherwise the c(p) curve does not bound anything.
3. k (routes per holder) is not free: mean seats per identity = 5R/N. k=100 means R = 20N.
4. The §33.6 formula f = 1.5 x rebuild x min_ratio x k/5 is incoherent (with k=100 it gives ~$91, not $0.91; min_ratio 1.996 is a per-identity-normalised quantity mixed with a per-seat fee).
5. Robust replacement (placement-free, survives grinding): reading a route needs >=3 of its seats; seats on different routes are distinct (identity,route) pairs; if a non-refundable fee f is paid per seat held, attack cost >= 3f x routes read. So f >= rebuild/2 gives cost >= 1.5 x rebuild of ANY set read, any placement, any map size. Hypotheses: fee paid for every seat at the time it is assigned (incl. seats gained by ring churn), shares from re-keyed seats are not cumulative with stale shares (key rotation must invalidate old shares), insiders banned.
6. Under random (beacon) placement the cheaper expected bound: cost = 5Rpf, prize = c(p)R*rebuild, need f >= 0.3*rebuild*max_p c(p)/p; max_p c(p)/p ~ 1.20 at p ~ 0.724 (binomial; hand calc, verify) -> f >= ~0.36 rebuild. Worst case (5) is f = 0.5 rebuild and needs no randomness assumption.

## Next steps
A. formal/: add UnbSeats.lean (or extend UnbEconomy.lean): binomial capture formula over Nat/Rat; c(p)/p bound; seat-fee theorem `attack_cost_ge_three_fee_per_route_read` (Finset-free, lists); hypergeometric vs binomial; exact enumeration/MC cross-check of ring model in UnbMonteCarlo.lean, 0 mismatches. Keep run_mc.sh green, no sorry.
B. Measure rebuild cost: search ~/work/unbrowse, ~/unbrowse6, ~/work/unbrowse-core, eval results, logs for token counts / wall time / attempts. Else run >=20 live learns with unbrowse CLI. Query live registry for route/site counts.
C. Rewrite §33.1, 33.6, 33.10, 33.11 with proven + measured numbers; commit as Lewis Tham <lewis@unbrowse.ai>, no trailers; push branch; update PR #3 body. Do not merge.
D. memory-index observation on Unbrowse (798fb3b73449); run_report.

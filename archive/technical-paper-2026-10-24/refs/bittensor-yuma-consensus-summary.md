# Yuma Consensus — extracted summary (not verbatim)

Source: https://www.bittensor.com/docs/internals/consensus (raw HTML saved alongside as yuma-consensus-internals-bittensor.html), fetched 2026-10-24.
No formal Yuma Consensus paper/PDF is linked from the official page; the mechanism is documented in docs + Subtensor code (`epoch`, `epoch_mechanism`; `Yuma3On` enables liquid-alpha bonds).
The 2020 arXiv paper (2003.03917, Steeves/Shaabana/McAteer, v1 saved here) was later withdrawn on arXiv; bittensor.com/whitepaper hosts the project's own version ("BitTensor: A Peer-to-Peer Intelligence Market", Yuma Rao).

Page structure: Problem definition → Consensus mechanism → Game-theoretic framework (preliminaries, consensus policy, validator bonding, reward distribution, math definitions, subtensor epoch) → Monte Carlo simulations → Consensus guarantees (retention graphs, subjectivity variance, κ, β, ξ) → Reproduce plots.

Mechanism (notation: W_ij validator i's weight on server j; S_i normalized stake; κ≈0.5; β bonds penalty; α EMA rate ≈0.1; ξ emission ratio):
- Consensus weight: W̄_j = argmax_w ( Σ_i S_i·[W_ij ≥ w] ≥ κ )   (κ-stake-majority "median")
- Clipping: W̄_ij = min(W_ij, W̄_j)
- Bond weights: W̃_ij = (1−β)W_ij + β W̄_ij
- Bonds: ΔB_ij = S_i W̃_ij / Σ_k S_k W̃_kj ;  B_ij(t) = α ΔB_ij + (1−α) B_ij(t−1)
- Rank/incentive: R_j = Σ_i S_i W̄_ij ; I_j = R_j / Σ_k R_k ; dividends D_i = Σ_j B_ij I_j
- Emission: E_i = ξ D_i + (1−ξ) I_i (implementation normalizes so split ≈ 0.5)
- Trust: T_j = R_j / P_j with P_j = Σ_i S_i W_ij ; validator trust T_vi = Σ_j W̄_ij

Guarantee claimed: honest stake retained (S_H ≤ E_H) under worst-case collusion given enough honest utility — supported by Monte Carlo (512 nodes, 64 validators), not by proof.

/-
  Top-ups (spec §60, R6.23). Any address may supply the UNB for a wallet's
  top-up, but the top-up is the wallet's own signed write and the UNB becomes
  the wallet's. The bond is one number, what the wallet staked plus every
  top-up; nothing reads who supplied it, and a fraud proof burns all of it
  (R6.16).

  The rest of this file (the bond target of §57 to §59, retired by §71) left
  on 4 November 2026 (spec §92); git keeps it. This theorem stays because the
  papers cite it.

  Check:  sh formal/run_mc.sh   (Lean 4 core only)
-/

namespace UnbShare

/-- The bond of a wallet that posted `own` and took top-ups `ups`, each a
funder and an amount. The funders are dropped. -/
def backed (own : Nat) (ups : List (Nat × Nat)) : Nat := own + (ups.map (·.2)).sum

/-- **A backer's UNB is forfeited with the bond**: every top-up, whoever
supplied it, is part of what a fraud proof burns. -/
theorem backer_part_forfeited (own : Nat) (ups : List (Nat × Nat)) (u : Nat × Nat) (h : u ∈ ups) :
    u.2 ≤ backed own ups := by
  unfold backed
  have : u.2 ≤ (ups.map (·.2)).sum := by
    induction ups with
    | nil => cases h
    | cons v vs ih =>
      simp only [List.map_cons, List.sum_cons]
      rcases List.mem_cons.1 h with rfl | h'
      · omega
      · have := ih h'; omega
  omega

end UnbShare

#print axioms UnbShare.backer_part_forfeited

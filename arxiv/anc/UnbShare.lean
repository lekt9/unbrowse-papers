/-
  Stake backs market share (spec §57, adopted by the owner 28 October 2026).

  Picks stay by results (R5.17). A wallet's bond target grows with its share
  of the clean fees:

      target = max(B, ⌈B · m · F / (10000 · F̄)⌉)

  where `B` is the bond price, `m` the multiple in basis points, `F` the
  wallet's clean fees over the vesting window and `F̄` the mean over earning
  wallets. A wallet short of its target has part of each claim withheld into
  its bond (R6.9); it is never skipped for picks.

  Proved for every input: the target is at least the bond and rises with fees;
  it is scale-free (multiplying every fee by the same factor, such as a change
  of unit or price, leaves it unchanged, so no rule converts USDC into UNB);
  splitting a wallet's fees across any number of wallets never lowers the
  total target; and withholding fills toward the target without passing it.

  Adopted with §57 and §58 (the target's price is the wallet's base price, the
  lowest bond price since it joined) and §59 (a claim counts toward the
  target when it is made, before its own withholding, so claiming in batches
  never withholds less) and §60 (anyone may supply the UNB for a wallet's
  top-up, but it becomes the wallet's and is forfeited with the bond):
  counted in the model's 335 theorems.

  Check:  sh formal/run_mc.sh   (imports UnbEconomy; Lean 4 core only)
-/
import UnbEconomy

namespace UnbShare

/-- Division rounding up, for `d > 0`. Targets round against the wallet. -/
def ceilDiv (a d : Nat) : Nat := (a + d - 1) / d

theorem ceilDiv_le_iff (a d q : Nat) (hd : 0 < d) : ceilDiv a d ≤ q ↔ a ≤ q * d := by
  unfold ceilDiv
  have h := Nat.div_lt_iff_lt_mul (x := a + d - 1) (k := d) (y := q + 1) hd
  have e : (q + 1) * d = q * d + d := Nat.succ_mul q d
  constructor
  · intro hq
    have : (a + d - 1) / d < q + 1 := by omega
    have := h.1 this
    omega
  · intro hq
    have : a + d - 1 < (q + 1) * d := by omega
    have := h.2 this
    omega

theorem le_ceilDiv_mul (a d : Nat) (hd : 0 < d) : a ≤ ceilDiv a d * d :=
  (ceilDiv_le_iff a d _ hd).1 (Nat.le_refl _)

/-- Rounding up never gains by splitting: `⌈(a+b)/d⌉ ≤ ⌈a/d⌉ + ⌈b/d⌉`. -/
theorem ceilDiv_add_le (a b d : Nat) (hd : 0 < d) :
    ceilDiv (a + b) d ≤ ceilDiv a d + ceilDiv b d := by
  rw [ceilDiv_le_iff _ _ _ hd, Nat.add_mul]
  have := le_ceilDiv_mul a d hd
  have := le_ceilDiv_mul b d hd
  omega

/-- The same ratio in other units rounds up to the same number. -/
theorem ceilDiv_scale (a d c : Nat) (hd : 0 < d) (hc : 0 < c) :
    ceilDiv (c * a) (c * d) = ceilDiv a d := by
  have hcd : 0 < c * d := Nat.mul_pos hc hd
  have key : ∀ q, (ceilDiv (c * a) (c * d) ≤ q ↔ ceilDiv a d ≤ q) := by
    intro q
    rw [ceilDiv_le_iff _ _ _ hcd, ceilDiv_le_iff _ _ _ hd]
    rw [show q * (c * d) = c * (q * d) by rw [Nat.mul_left_comm]]
    exact Nat.mul_le_mul_left_iff hc
  exact Nat.le_antisymm ((key _).2 (Nat.le_refl _)) ((key _).1 (Nat.le_refl _))

/-- The bond target of a wallet with clean fees `F`, when earning wallets
average `Fbar`, the bond price is `B` and the multiple is `m` basis points. -/
def target (B m Fbar F : Nat) : Nat := max B (ceilDiv (B * m * F) (10000 * Fbar))

/-- **The target is never below the bond.** -/
theorem target_ge_bond (B m Fbar F : Nat) : B ≤ target B m Fbar F := Nat.le_max_left _ _

/-- **More fees never lower the target.** -/
theorem target_mono (B m Fbar F F' : Nat) (hF : F ≤ F') (hb : 0 < Fbar) :
    target B m Fbar F ≤ target B m Fbar F' := by
  unfold target
  have hd : 0 < 10000 * Fbar := Nat.mul_pos (by decide) hb
  have : ceilDiv (B * m * F) (10000 * Fbar) ≤ ceilDiv (B * m * F') (10000 * Fbar) := by
    rw [ceilDiv_le_iff _ _ _ hd]
    exact Nat.le_trans (Nat.mul_le_mul_left _ hF) (le_ceilDiv_mul _ _ hd)
  omega

/-- **The target reads no price**: multiplying every wallet's fees, and so the
mean, by the same factor (a change of unit, or of what a fee is worth in UNB)
leaves every target unchanged. -/
theorem target_scale_free (B m Fbar F c : Nat) (hb : 0 < Fbar) (hc : 0 < c) :
    target B m (c * Fbar) (c * F) = target B m Fbar F := by
  unfold target
  have hd : 0 < 10000 * Fbar := Nat.mul_pos (by decide) hb
  rw [show B * m * (c * F) = c * (B * m * F) by rw [Nat.mul_left_comm],
      show 10000 * (c * Fbar) = c * (10000 * Fbar) by rw [Nat.mul_left_comm],
      ceilDiv_scale _ _ _ hd hc]

/-- **Splitting into two wallets never lowers the total target.** -/
theorem split_two (B m Fbar F G : Nat) (hb : 0 < Fbar) :
    target B m Fbar (F + G) ≤ target B m Fbar F + target B m Fbar G := by
  unfold target
  have hd : 0 < 10000 * Fbar := Nat.mul_pos (by decide) hb
  have := ceilDiv_add_le (B * m * F) (B * m * G) _ hd
  rw [Nat.mul_add] at *
  omega

/-- **Splitting into any number of wallets never lowers the total target.**
(It also costs a full bond per extra wallet, at least.) -/
theorem split_never_lowers (B m Fbar F : Nat) (fs : List Nat) (hb : 0 < Fbar) :
    target B m Fbar (F + fs.sum) ≤ target B m Fbar F + (fs.map (target B m Fbar)).sum := by
  induction fs generalizing F with
  | nil =>
    simp only [List.sum_nil, Nat.add_zero, List.map_nil]
    exact Nat.le_refl _
  | cons g gs ih =>
    simp only [List.sum_cons, List.map_cons]
    have h1 := split_two B m Fbar F (g + gs.sum) hb
    have h2 := ih g
    omega

/-- **A wallet with more of the fees owes more of the bond**: the target of a
wallet at `k` times the mean is at least `k` bonds (at `m` = 10000). -/
theorem target_at_multiple (B Fbar k : Nat) (hb : 0 < Fbar) :
    k * B ≤ target B 10000 Fbar (k * Fbar) := by
  unfold target
  have hd : 0 < 10000 * Fbar := Nat.mul_pos (by decide) hb
  rw [show B * 10000 * (k * Fbar) = (k * B) * (10000 * Fbar) by ac_rfl]
  have h := le_ceilDiv_mul ((k * B) * (10000 * Fbar)) (10000 * Fbar) hd
  have := Nat.le_of_mul_le_mul_right h hd
  omega

/-! ## The price a wallet's target uses (spec §58, settles R6.10)

A wallet's base price starts at the bond price its join paid (R6.5) and, at
each epoch close, becomes the lower of itself and the close price:
`base ← min(base, B_t)`, the lowest price since the wallet joined. `basePrice`
is that one step, applied every epoch. A join wave raises the price only for
the wallets that join in it; every wallet gains when the price falls. -/

/-- One epoch's update of a wallet's base price: the lower of the stored base
and the close price. -/
def basePrice (joined current : Nat) : Nat := min joined current

/-- **A higher bond price never lowers a target.** -/
theorem target_mono_bond (B B' m Fbar F : Nat) (hB : B ≤ B') (hb : 0 < Fbar) :
    target B m Fbar F ≤ target B' m Fbar F := by
  unfold target
  have hd : 0 < 10000 * Fbar := Nat.mul_pos (by decide) hb
  have : ceilDiv (B * m * F) (10000 * Fbar) ≤ ceilDiv (B' * m * F) (10000 * Fbar) := by
    rw [ceilDiv_le_iff _ _ _ hd]
    have h1 : B * m * F ≤ B' * m * F := Nat.mul_le_mul_right F (Nat.mul_le_mul_right m hB)
    exact Nat.le_trans h1 (le_ceilDiv_mul _ _ hd)
  omega

/-- A wallet's base price after a run of epoch closes: the lowest price since
it joined, starting from its join price. -/
def baseRun (joined : Nat) (closes : List Nat) : Nat := closes.foldl basePrice joined

/-- **A join wave never raises an existing wallet's target**: whatever the
closes since a wallet joined, however high they go, its target is at most
what it was at its join price. -/
theorem wave_never_raises_target (joined m Fbar F : Nat) (closes : List Nat) (hb : 0 < Fbar) :
    target (baseRun joined closes) m Fbar F ≤ target joined m Fbar F := by
  have hle : ∀ (j : Nat) (cs : List Nat), cs.foldl basePrice j ≤ j := by
    intro j cs
    induction cs generalizing j with
    | nil => exact Nat.le_refl _
    | cons c cs ih =>
      simp only [List.foldl_cons]
      exact Nat.le_trans (ih _) (Nat.min_le_left _ _)
  exact target_mono_bond _ _ m Fbar F (hle joined closes) hb

/-- **A price rise reaches only newcomers**: when the close price is at or above
a wallet's stored base, the base stays as it was. -/
theorem rise_leaves_base (joined current : Nat) (h : joined ≤ current) :
    basePrice joined current = joined := Nat.min_eq_left h

/-- **Every wallet gains when the price falls**: a lower close price never
gives a higher target. -/
theorem fall_lowers_base (joined current current' m Fbar F : Nat) (h : current' ≤ current)
    (hb : 0 < Fbar) :
    target (basePrice joined current') m Fbar F ≤ target (basePrice joined current) m Fbar F := by
  apply target_mono_bond _ _ m Fbar F _ hb
  unfold basePrice; omega

/-! ## The reference: clean fees per filled bond (spec §58.3)

`φ̄` is the earning wallets' clean fees divided by the number of filled bonds
among them. Each wallet counts as the share of its base price it has filled,
at most one (in basis points here). A wallet whose bond is empty counts as
nothing, and stake above a full bond never counts, so idle stake can't raise
anyone's target and a wave of wallets that haven't posted stake can't either.
If no bond is filled the reference is 0 and every target is one bond. -/

/-- How much of a wallet counts toward the number of filled bonds, in basis
points: the share of its base price `B` it has filled, at most 10000. -/
def fillWeight (S B : Nat) : Nat := if B = 0 then 10000 else min 10000 (S * 10000 / B)

/-- An earning wallet: its clean fees, its filled bond and its base price. -/
structure Earner where
  fees : Nat
  stake : Nat
  base : Nat

def feesSum (ws : List Earner) : Nat := (ws.map (·.fees)).sum
def weightSum (ws : List Earner) : Nat := (ws.map fun w => fillWeight w.stake w.base).sum

/-- The reference `φ̄`: clean fees per filled bond (0 if no bond is filled). -/
def refFees (ws : List Earner) : Nat := feesSum ws * 10000 / weightSum ws

/-- **Stake above a full bond never counts.** -/
theorem excess_never_counts (S x B : Nat) (h : B ≤ S) (hB : 0 < B) :
    fillWeight (S + x) B = fillWeight S B := by
  unfold fillWeight
  have h1 : 10000 ≤ S * 10000 / B := by
    rw [Nat.le_div_iff_mul_le hB, Nat.mul_comm 10000 B]; exact Nat.mul_le_mul_right _ h
  have h2 : 10000 ≤ (S + x) * 10000 / B := by
    rw [Nat.le_div_iff_mul_le hB, Nat.mul_comm 10000 B]; exact Nat.mul_le_mul_right _ (by omega)
  simp only [Nat.ne_of_gt hB, ite_false]
  omega

/-- A higher reference never raises a target. -/
theorem target_anti_ref (B m Fbar Fbar' F : Nat) (h : Fbar ≤ Fbar') (hb : 0 < Fbar) :
    target B m Fbar' F ≤ target B m Fbar F := by
  unfold target
  have hd : 0 < 10000 * Fbar := Nat.mul_pos (by decide) hb
  have hd' : 0 < 10000 * Fbar' := Nat.mul_pos (by decide) (by omega)
  have : ceilDiv (B * m * F) (10000 * Fbar') ≤ ceilDiv (B * m * F) (10000 * Fbar) := by
    rw [ceilDiv_le_iff _ _ _ hd']
    exact Nat.le_trans (le_ceilDiv_mul _ _ hd) (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ h))
  omega

/-- **A wallet with an empty bond never raises anyone's target**: adding an
earning wallet that has filled nothing leaves the number of filled bonds as it
was and can only add fees, so the reference can only rise. -/
theorem empty_bond_never_raises_target (ws : List Earner) (f base B m F : Nat)
    (hbase : 0 < base) (hr : 0 < refFees ws) :
    target B m (refFees (⟨f, 0, base⟩ :: ws)) F ≤ target B m (refFees ws) F := by
  apply target_anti_ref _ _ _ _ _ _ hr
  unfold refFees feesSum weightSum
  simp only [List.map_cons, List.sum_cons, fillWeight, Nat.ne_of_gt hbase, ite_false,
    Nat.zero_mul, Nat.zero_div, Nat.min_eq_right (Nat.zero_le _), Nat.zero_add]
  exact Nat.div_le_div_right (Nat.mul_le_mul_right _ (Nat.le_add_left _ _))

/-- **With no bond filled, every target is one bond.** -/
theorem nothing_filled_one_bond (ws : List Earner) (B m F : Nat) (h : weightSum ws = 0) :
    target B m (refFees ws) F = B := by
  unfold target refFees
  rw [h, Nat.div_zero, Nat.mul_zero]
  unfold ceilDiv
  simp

/-- **Withholding fills toward the target and never past it**, and a wallet at
its target is paid in full: R6.9's rule with the target as the requirement. -/
theorem withhold_to_target (claim filled B m Fbar F : Nat) :
    filled + Unb.withheld claim filled (target B m Fbar F) ≤ max filled (target B m Fbar F) ∧
    (target B m Fbar F ≤ filled → Unb.withheld claim filled (target B m Fbar F) = 0) :=
  Unb.withhold_within_shortfall claim filled _

/-! ## Fees count when claimed (spec §59)

A claim's fees enter `φ_a` when the claim is made, and what is withheld from
that claim is read against the target with the claim already counted. Read
from vested fees instead, the target trailed claims by a vesting window: a
wallet claiming in large batches was always judged against its old target.
`claimStep` is one claim `c` on fees `φ` and filled bond `S`, with the target
a function `T` of the wallet's fees (the epoch's base price and reference held
fixed). -/

/-- One claim: its fees count at once, and the withholding reads the target
with them counted. -/
def claimStep (T : Nat → Nat) (st : Nat × Nat) (c : Nat) : Nat × Nat :=
  (st.1 + c, st.2 + Unb.withheld c st.2 (T (st.1 + c)))

/-- A run of claims. -/
def claimRun (T : Nat → Nat) (st : Nat × Nat) (cs : List Nat) : Nat × Nat :=
  cs.foldl (claimStep T) st

/-- **A claim that takes a wallet past its filled bond is withheld from at
once**, whatever the target was before the claim. -/
theorem claim_counts_at_once (T : Nat → Nat) (φ S c : Nat) (hS : S < T (φ + c)) (hc : 2 ≤ c) :
    S < (claimStep T (φ, S) c).2 := by
  simp only [claimStep, Unb.withheld]; omega

/-- Separate claims fill at most half their total, and never past the target
that all of them together give. -/
theorem claimRun_bound (T : Nat → Nat) (hT : ∀ x y, x ≤ y → T x ≤ T y) (cs : List Nat) (φ S : Nat) :
    (claimRun T (φ, S) cs).2 ≤ S + cs.sum * 5000 / 10000 ∧
    (claimRun T (φ, S) cs).2 ≤ max S (T (φ + cs.sum)) := by
  induction cs generalizing φ S with
  | nil =>
    simp only [claimRun, List.foldl_nil, List.sum_nil, Nat.add_zero]; omega
  | cons c rest ih =>
    have h := ih (φ + c) (S + Unb.withheld c S (T (φ + c)))
    have hw := Unb.withhold_within_shortfall c S (T (φ + c))
    have hm := hT (φ + c) (φ + c + rest.sum) (by omega)
    have e : φ + (c + rest.sum) = φ + c + rest.sum := by omega
    simp only [claimRun, List.foldl_cons, claimStep, List.sum_cons] at *
    rw [e]
    simp only [Unb.withheld] at *
    omega

/-- **Claiming in batches never withholds less**: one claim of a batch fills
the bond at least as far as the same fees claimed separately. So delaying
claims can't get around withholding. -/
theorem batch_never_withholds_less (T : Nat → Nat) (hT : ∀ x y, x ≤ y → T x ≤ T y)
    (φ S : Nat) (cs : List Nat) :
    (claimRun T (φ, S) cs).2 ≤ (claimStep T (φ, S) cs.sum).2 := by
  have h := claimRun_bound T hT cs φ S
  simp only [claimStep, Unb.withheld]
  omega

/-- The same, for R6.22's target. -/
theorem batch_never_withholds_less_target (B m Fbar φ S : Nat) (cs : List Nat) (hb : 0 < Fbar) :
    (claimRun (target B m Fbar) (φ, S) cs).2 ≤ (claimStep (target B m Fbar) (φ, S) cs.sum).2 :=
  batch_never_withholds_less _ (fun x y h => target_mono B m Fbar x y h hb) φ S cs

/-! ## Backing another wallet's bond (spec §60)

Any address may supply the UNB for a wallet's top-up, but the top-up is the
wallet's own signed write and the UNB becomes the wallet's. The bond is one
number: what the wallet posted plus every backed top-up. Nothing reads who
supplied it, a fraud proof burns all of it (R6.16), and unbonding pays the
wallet alone. Nothing a backer adds buys picks, capacity or a lower target
(`target` takes no stake; `Unb.capacity_ignores_stake`). -/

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

/-- **Backing only ever lowers the wallet's withholding**: a top-up never
makes a claim withhold more. -/
theorem topup_never_raises_withholding (c S x T : Nat) :
    Unb.withheld c (S + x) T ≤ Unb.withheld c S T := by
  unfold Unb.withheld; omega

/-- **Backing counts for at most one bond in the reference**: however much a
wallet is backed, it counts as at most one filled bond toward `φ̄`. -/
theorem fill_at_most_one (S B : Nat) : fillWeight S B ≤ 10000 := by
  unfold fillWeight; split <;> omega

end UnbShare

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbShare.target_ge_bond
#print axioms UnbShare.target_mono
#print axioms UnbShare.target_scale_free
#print axioms UnbShare.split_two
#print axioms UnbShare.split_never_lowers
#print axioms UnbShare.target_at_multiple
#print axioms UnbShare.withhold_to_target
#print axioms UnbShare.target_mono_bond
#print axioms UnbShare.wave_never_raises_target
#print axioms UnbShare.rise_leaves_base
#print axioms UnbShare.fall_lowers_base
#print axioms UnbShare.excess_never_counts
#print axioms UnbShare.target_anti_ref
#print axioms UnbShare.empty_bond_never_raises_target
#print axioms UnbShare.nothing_filled_one_bond
#print axioms UnbShare.claim_counts_at_once
#print axioms UnbShare.claimRun_bound
#print axioms UnbShare.batch_never_withholds_less
#print axioms UnbShare.batch_never_withholds_less_target
#print axioms UnbShare.backer_part_forfeited
#print axioms UnbShare.topup_never_raises_withholding
#print axioms UnbShare.fill_at_most_one

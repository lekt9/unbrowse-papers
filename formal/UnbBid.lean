/-
  Bidding for route stake: earlier stake earns more pool weight (PROPOSED for the
  owner, 4 November 2026; not in the adopted count).

  Under spec §71 (R6.26) a route's pool pays counted stake pro rata, so a UNB
  staked on the first day of a route and a UNB staked a year later earn alike.
  The ladder below sells pool weight on a rising price instead. Each route keeps
  `C`, the cumulative UNB ever staked on it, which never falls (not on unstake,
  not on forfeit). A deposit of `d` UNB made when the cumulative is `C` gets a
  fixed weight `W C d`, the sum of the per-UNB weights of the units it fills:
  unit `x` sits in tranche `x / T` and weighs `max B (M - (x / T) * δ)` basis
  points, so the first tranche weighs `M` (a multiple of `B = 1x`) and later
  tranches decline by `δ` each, down to `1x`. The pool pays pro rata to weights.
  Unstaking returns the wallet's own UNB at par and removes its weight.

  Proved for every input: splitting a deposit, or spreading it over many wallets
  in order, gains nothing (`ladder_split`, `ladder_many_wallets`); the same
  deposit later gets no more weight (`ladder_later_le`); weights stay between
  1x and the first tranche's multiple (`ladder_bounds`); unstaking and staking
  again never buys back an earlier place (`ladder_restake_no_gain`); a flat
  ladder is §71's pro-rata rule (`ladder_flat_is_pro_rata`); and the pool never
  pays out more than it holds (`ladder_pool_within`).

  For contrast, the Graph-style curve where an exit is paid back along the curve
  (`curve_exit_takes_from_late`, `curve_exit_zero_sum`): an early staker that
  leaves after a late one is paid more UNB than it put in, exactly what the late
  staker can no longer get back. The ladder pays exits at par, so it has no such
  transfer; early stake gains only a larger share of fees.

  Check:  sh formal/run_mc.sh   (imports UnbPool; Lean 4 core only)
-/
import UnbPool

namespace UnbBid

open UnbPool

/-! ## 1. The ladder -/

/-- Per-UNB weight of tranche `i`, in basis points: `M` for the first tranche,
falling by `δ` a tranche, never under `B` (1x). -/
def tw (B M δ i : Nat) : Nat := max B (M - i * δ)

/-- Weight of the unit at cumulative position `x`, with tranches of `T` UNB. -/
def wAt (B M δ T x : Nat) : Nat := tw B M δ (x / T)

/-- Weight of a deposit of `d` UNB made when the route's cumulative stake is `C`:
the sum of the weights of units `C, C+1, ..., C+d-1`. -/
def W (B M δ T C : Nat) : Nat → Nat
  | 0 => 0
  | d + 1 => W B M δ T C d + wAt B M δ T (C + d)

/-- Per-unit weight never rises along the ladder. -/
theorem wAt_antitone (B M δ T x y : Nat) (h : x ≤ y) : wAt B M δ T y ≤ wAt B M δ T x := by
  unfold wAt tw
  have h1 : y / T * δ ≥ x / T * δ := Nat.mul_le_mul_right _ (Nat.div_le_div_right h)
  have h2 : M - y / T * δ ≤ M - x / T * δ := Nat.sub_le_sub_left h1 M
  exact Nat.max_le.mpr ⟨Nat.le_max_left _ _, Nat.le_trans h2 (Nat.le_max_right _ _)⟩

/-- **Splitting gains nothing**: a deposit of `a + b` weighs exactly a deposit of
`a` followed by one of `b`. -/
theorem ladder_split (B M δ T C a b : Nat) :
    W B M δ T C (a + b) = W B M δ T C a + W B M δ T (C + a) b := by
  induction b with
  | zero => rfl
  | succ b ih =>
    show W B M δ T C (a + b) + wAt B M δ T (C + (a + b))
        = W B M δ T C a + (W B M δ T (C + a) b + wAt B M δ T (C + a + b))
    rw [ih, Nat.add_assoc C a b, Nat.add_assoc]

/-- Weights of deposits made in order, starting at cumulative `C`. -/
def weightsFrom (B M δ T : Nat) : Nat → List Nat → List Nat
  | _, [] => []
  | C, d :: ds => W B M δ T C d :: weightsFrom B M δ T (C + d) ds

/-- **Many wallets in order weigh what one wallet would**: deposits `ds` made one
after another weigh, in all, one deposit of their sum. -/
theorem ladder_many_wallets (B M δ T : Nat) (ds : List Nat) :
    ∀ C, (weightsFrom B M δ T C ds).sum = W B M δ T C ds.sum := by
  induction ds with
  | nil => intro C; rfl
  | cons d ds ih =>
    intro C
    simp only [weightsFrom, List.sum_cons]
    rw [ih (C + d), ladder_split]

/-- **Later gets no more**: the same deposit made at a later cumulative position
weighs no more. -/
theorem ladder_later_le (B M δ T C C' d : Nat) (h : C ≤ C') :
    W B M δ T C' d ≤ W B M δ T C d := by
  induction d with
  | zero => exact Nat.le_refl _
  | succ d ih =>
    show W B M δ T C' d + wAt B M δ T (C' + d) ≤ W B M δ T C d + wAt B M δ T (C + d)
    exact Nat.add_le_add ih (wAt_antitone B M δ T _ _ (by omega))

/-- **Bounds**: every UNB weighs at least 1x (`B`) and at most the first
tranche's multiple `M`. -/
theorem ladder_bounds (B M δ T C d : Nat) (hBM : B ≤ M) :
    B * d ≤ W B M δ T C d ∧ W B M δ T C d ≤ M * d := by
  induction d with
  | zero => simp [W]
  | succ d ih =>
    have lo : B ≤ wAt B M δ T (C + d) := by unfold wAt tw; exact Nat.le_max_left _ _
    have hi : wAt B M δ T (C + d) ≤ M := by
      unfold wAt tw; exact Nat.max_le.mpr ⟨hBM, Nat.sub_le _ _⟩
    show B * (d + 1) ≤ W B M δ T C d + wAt B M δ T (C + d)
        ∧ W B M δ T C d + wAt B M δ T (C + d) ≤ M * (d + 1)
    rw [Nat.mul_succ, Nat.mul_succ]
    exact ⟨Nat.add_le_add ih.1 lo, Nat.add_le_add ih.2 hi⟩

/-- **Unstaking and staking again never buys back an earlier place**: the
cumulative only grows, so restaking `d` once the route has taken at least `d`
more (the wallet's own `d` included) weighs no more than the first time. -/
theorem ladder_restake_no_gain (B M δ T C C' d : Nat) (h : C + d ≤ C') :
    W B M δ T C' d ≤ W B M δ T C d :=
  ladder_later_le B M δ T C C' d (by omega)

/-- **A flat ladder is §71**: with `M = B` every UNB weighs `B`, so pool weights
are stake times a constant and the pool pays stake pro rata. -/
theorem ladder_flat_is_pro_rata (B δ T C d : Nat) : W B B δ T C d = B * d := by
  induction d with
  | zero => rfl
  | succ d ih =>
    have : wAt B B δ T (C + d) = B := by
      unfold wAt tw; exact Nat.max_eq_left (Nat.sub_le _ _)
    show W B B δ T C d + wAt B B δ T (C + d) = B * (d + 1)
    rw [ih, this, Nat.mul_succ]

/-- **The pool never pays more than it holds**: paying a pool `P` pro rata to the
ladder weights of any deposits pays at most `P` in all (R6.26's bound, with
weights in place of stake). -/
theorem ladder_pool_within (B M δ T C P : Nat) (ds : List Nat) :
    let ws := weightsFrom B M δ T C ds
    (ws.map (fun x => payout P x ws.sum)).sum ≤ P :=
  pool_payouts_within_pool P _

/-! ## 2. Rejected for contrast: exit paid back along the curve (Graph-style) -/

/-- UNB to buy `n` shares when `S` are out, on a linear curve: share `k` (counting
from zero) costs `k + 1`. Selling `n` of `S` pays back `buyCost (S - n) n`. -/
def buyCost (S : Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => buyCost S n + (S + n + 1)

theorem buyCost_split (S a b : Nat) : buyCost S (a + b) = buyCost S a + buyCost (S + a) b := by
  induction b with
  | zero => rfl
  | succ b ih =>
    show buyCost S (a + b) + (S + (a + b) + 1) = buyCost S a + (buyCost (S + a) b + (S + a + b + 1))
    rw [ih]; omega

theorem buyCost_lt (S S' n : Nat) (h : S < S') (hn : 0 < n) : buyCost S n < buyCost S' n := by
  induction n with
  | zero => omega
  | succ n ih =>
    show buyCost S n + (S + n + 1) < buyCost S' n + (S' + n + 1)
    by_cases h0 : n = 0
    · subst h0; simp [buyCost]; omega
    · have := ih (by omega); omega

/-- **Exit along the curve takes from the late staker**: an early staker buys `n`
shares, a late one buys `m`, then the early one sells. It is paid more UNB than
it put in, and the late staker's shares now sell for less than it paid. -/
theorem curve_exit_takes_from_late (n m : Nat) (hn : 0 < n) (hm : 0 < m) :
    buyCost 0 n < buyCost m n ∧ buyCost 0 m < buyCost n m :=
  ⟨buyCost_lt 0 m n hm hn, buyCost_lt 0 n m hn hm⟩

/-- **And the early gain is exactly the late loss**: what the two paid in equals
what they take out, so the curve only moves UNB from late to early. -/
theorem curve_exit_zero_sum (n m : Nat) :
    buyCost 0 n + buyCost n m = buyCost m n + buyCost 0 m := by
  have h1 := buyCost_split 0 n m
  have h2 := buyCost_split 0 m n
  simp only [Nat.zero_add] at h1 h2
  rw [← h1, Nat.add_comm n m, h2, Nat.add_comm]

end UnbBid

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbBid.ladder_split
#print axioms UnbBid.ladder_many_wallets
#print axioms UnbBid.ladder_later_le
#print axioms UnbBid.ladder_bounds
#print axioms UnbBid.ladder_restake_no_gain
#print axioms UnbBid.ladder_flat_is_pro_rata
#print axioms UnbBid.ladder_pool_within
#print axioms UnbBid.curve_exit_takes_from_late
#print axioms UnbBid.curve_exit_zero_sum

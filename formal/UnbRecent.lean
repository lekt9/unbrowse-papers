/-
  Dormant stake under spec §91 (PROPOSED for the owner, 4 November 2026; not in
  the adopted count).

  Spec §91 retired the 4-epoch check timer: once a wallet has checked a route,
  its stake counts in `Σ_r` in every later epoch until it unstakes, a fraud proof
  takes it or its identity moves (R6.27; `UnbVerify.countedOnceChecked`). The
  first part below puts the consequence on record: stake that checked once and
  then went idle for any number of epochs is paid from the route's pool exactly
  as stake that keeps checking, and it dilutes the wallets that do keep checking.
  Spec §89 removed delegation as a passive path to pool earnings; this is
  another one.

  The second part is one candidate fix, for the owner to decide: stake counts
  only while its wallet's last check is within `L` epochs (`countedRecent`),
  read lazily at claim time from one last-check epoch per (route, wallet)
  (§91 item 4 keeps a first-check epoch; this would update it on each check),
  so no lapse buckets come back. Proved for every input: it
  never counts more than §91's rule; a wallet that checked within the last `L`
  epochs keeps its whole count; after `L` idle epochs dormant stake counts
  nothing and so dilutes nobody.

  Check:  sh formal/run_mc.sh   (imports UnbVerify; Lean 4 core only)
-/
import UnbVerify

namespace UnbRecent

open UnbPool UnbVerify

/-! ## 1. Under §91 as adopted: idle stake earns like active stake -/

/-- **Idle stake keeps earning (the gap, on record)**: a wallet that checked once
and has been idle for `idle` epochs since its warm-up is paid from the pool
exactly as a wallet with the same stake that checked this epoch. -/
theorem dormant_earns_as_active (added idle s P S : Nat) :
    payout P (countedOnceChecked added (added + 1 + idle) s true) S = payout P s S := by
  rw [checked_counts_after_warmup added (added + 1 + idle) s (by omega)]

/-- **Idle stake dilutes active stake**: an active wallet's pool share with
dormant stake `d` on the route is never more than without it. -/
theorem dormant_dilutes (P a d : Nat) : payout P a (a + d) ≤ payout P a a := by
  unfold payout
  by_cases ha : a = 0
  · subst ha; simp
  · have h1 : ¬ (a + d = 0) := by omega
    simp only [h1, ha, ite_false]
    exact Nat.le_trans (Nat.div_le_div_left (by omega) (by omega)) (Nat.le_of_eq rfl)

/-! ## 2. Candidate fix (PROPOSED): count stake only while its last check is recent -/

/-- Stake counts only past its warm-up, once checked, and while its last check
`last` is within `L` epochs of `now`. -/
def countedRecent (added last now L s : Nat) (checked : Bool) : Nat :=
  if added < now ∧ checked = true ∧ now ≤ last + L then s else 0

/-- **It never counts more than §91's rule.** -/
theorem recent_le_once (added last now L s : Nat) (checked : Bool) :
    countedRecent added last now L s checked ≤ countedOnceChecked added now s checked := by
  unfold countedRecent countedOnceChecked
  by_cases h1 : added < now <;> cases checked <;> by_cases h3 : now ≤ last + L <;> simp [h1, h3]

/-- The last check at or before `now`, from the epochs of a wallet's checks. -/
def lastBefore (cs : List Nat) (now : Nat) : Nat := (cs.filter (· ≤ now)).foldl max 0

theorem foldl_max_init_le (xs : List Nat) : ∀ m, m ≤ xs.foldl max m := by
  induction xs with
  | nil => intro m; simp
  | cons z zs ih => intro m; simp only [List.foldl_cons]; exact Nat.le_trans (Nat.le_max_left _ _) (ih _)

theorem foldl_max_ge (xs : List Nat) : ∀ m x, x ∈ xs → x ≤ xs.foldl max m := by
  induction xs with
  | nil => intro m x h; simp at h
  | cons y ys ih =>
    intro m x h
    simp only [List.foldl_cons]
    rcases List.mem_cons.mp h with h | h
    · subst h
      exact Nat.le_trans (Nat.le_max_right m x) (foldl_max_init_le _ _)
    · exact ih _ _ h

/-- **A wallet that checked within the last `L` epochs keeps its whole count**:
if any of its checks `c` has `c ≤ now ≤ c + L`, its stake counts in full. -/
theorem recent_checker_keeps_count (added now L s c : Nat) (cs : List Nat)
    (hw : added < now) (hc : c ∈ cs) (h1 : c ≤ now) (h2 : now ≤ c + L) :
    countedRecent added (lastBefore cs now) now L s true = s := by
  have : c ≤ lastBefore cs now := by
    unfold lastBefore
    exact foldl_max_ge _ 0 c (List.mem_filter.mpr ⟨hc, by simpa using h1⟩)
  unfold countedRecent
  have h3 : now ≤ lastBefore cs now + L := by omega
  simp [hw, h3]

/-- **After `L` idle epochs, dormant stake counts nothing**, so it earns nothing
and dilutes nobody. -/
theorem dormant_counts_nothing (added last now L s P S : Nat) (h : last + L < now) :
    payout P (countedRecent added last now L s true) S = 0 := by
  unfold countedRecent
  have : ¬ (now ≤ last + L) := by omega
  simp [this, payout_zero]

end UnbRecent

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbRecent.dormant_earns_as_active
#print axioms UnbRecent.dormant_dilutes
#print axioms UnbRecent.recent_le_once
#print axioms UnbRecent.recent_checker_keeps_count
#print axioms UnbRecent.dormant_counts_nothing

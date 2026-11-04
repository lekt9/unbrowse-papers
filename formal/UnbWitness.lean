/-
  Spec §87 (proposed, 3 November 2026): a domain witness whose reveal names a wallet
  other than the round's settled answer loses part of its answer deposit (R4.15 item 4).
  Core Lean 4 only, no imports, every proof finished. Not in the adopted count.
-/
namespace Unb

/-! ### 12b. A witness that names the wrong wallet loses part of its deposit (spec §87, R4.15 item 4)

A round's reveals settle on `some s` when `domain.majority` of them name wallet `s`.
A witness's answer is `some a` (the wallet its fetch found) or `none` (it found no file).
Its answer deposit is `d`; the share lost is `num / den` (`domain.minority_loss`). -/

/-- What a witness keeps of its answer deposit `d` once the round is counted. -/
def witnessKept (settled answer : Option Nat) (d num den : Nat) : Nat :=
  match settled, answer with
  | some s, some a => if a = s then d else d - d * num / den
  | _, _ => d

/-- The share a reveal off the settled answer loses is never more than its deposit. -/
theorem witness_loss_le_deposit (d num den : Nat) (h : num ≤ den) : d * num / den ≤ d := by
  rcases Nat.eq_zero_or_pos den with h0 | hpos
  · simp [h0]
  · apply Nat.div_le_of_le_mul
    calc d * num ≤ d * den := Nat.mul_le_mul_left d h
      _ = den * d := Nat.mul_comm d den

/-- **A lazy answer loses (§87).** A reveal naming a wallet other than the settled
answer never keeps its whole deposit, once the loss rounds to something. -/
theorem witness_off_settled_loses (s a d num den : Nat) (hne : a ≠ s)
    (hpos : 0 < d * num / den) (hle : num ≤ den) :
    witnessKept (some s) (some a) d num den < d := by
  have hb := witness_loss_le_deposit d num den hle
  unfold witnessKept
  simp only [hne, ite_false]
  omega

/-- A reveal naming the settled answer keeps its whole deposit. -/
theorem witness_on_settled_keeps (s d num den : Nat) :
    witnessKept (some s) (some s) d num den = d := by
  simp [witnessKept]

/-- A witness that found no file loses nothing, whatever the round settled on. -/
theorem witness_no_file_keeps (settled : Option Nat) (d num den : Nat) :
    witnessKept settled none d num den = d := by
  cases settled <;> simp [witnessKept]

/-- A round with no settled answer returns every deposit. -/
theorem witness_unsettled_keeps (answer : Option Nat) (d num den : Nat) :
    witnessKept none answer d num den = d := by
  cases answer <;> simp [witnessKept]

/-- **Griefing is bounded (§87).** Whatever a site shows a witness, it loses at most
`d · num / den` of its deposit. -/
theorem witness_loss_bounded (settled answer : Option Nat) (d num den : Nat) :
    d - witnessKept settled answer d num den ≤ d * num / den := by
  unfold witnessKept
  generalize d * num / den = x
  split
  · split <;> omega
  · omega

end Unb

#print axioms Unb.witness_loss_le_deposit
#print axioms Unb.witness_off_settled_loses
#print axioms Unb.witness_on_settled_keeps
#print axioms Unb.witness_no_file_keeps
#print axioms Unb.witness_unsettled_keeps
#print axioms Unb.witness_loss_bounded

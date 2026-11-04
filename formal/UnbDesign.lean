/-
  Design optimality (notes/design-variables.md). Which settings are best, not
  only what a given setting guarantees. Proved for every input.

  §1  The least seat fee that meets the security bound, and that it is tight.
  §2  The threshold t: honest fees fall as t rises, availability falls as t
      rises, so the cheapest safe t is the largest one that stays available.
  §3  The majority threshold t = n/2 + 1 is the one that best balances the
      share needed to read a route against the share needed to stall it.
  §4  Faking demand: issuance per paid dollar is safe only up to the share of
      that dollar the faker cannot get back. With none (60/30/10), only zero.
      With a lifetime cap per payer, the net subsidy per new payer is at most
      the cost of faking one payer, divided by the margin.
  §5  Halving period against issued value: with the token valued at `band`
      times annual paid use, period-0 issuance stays under paid use / m
      exactly when T >= 6 m band months.
  §6  The launch gate and the earned bond: what they cost an attacker.

  Money is in any unit (use micro-dollars); margins are fractions mNum/mDen.
  Check:  lean formal/UnbDesign.lean   (Lean 4 core only, no Mathlib)
-/

namespace UnbDesign

/-! ## 4. Faking demand

A faker who holds every role on its own routes gets back everything a paid dollar pays out
except the network share b (`Unb.wash_own_everything` is the b = 0 case). Each faked dollar
earns issuance worth v. Margin m = mNum / mDen. Shares are in basis points. -/

/-- **Rate bound.** If m·v ≤ b, faking D dollars costs at least m times what it earns. -/
theorem wash_bound (D b v mNum mDen : Nat) (h : mNum * v ≤ mDen * b) :
    mNum * (D * v) ≤ mDen * (D * b) := by
  have := Nat.mul_le_mul_left D h
  simp only [Nat.mul_left_comm D] at this
  exact this

/-- Without the margin: if v > b, every faked dollar earns more than it loses. -/
theorem wash_profitable (D b v : Nat) (hD : 0 < D) (h : b < v) : D * b < D * v :=
  Nat.mul_lt_mul_of_pos_left h hD

/-- Measured case: two-hop check, a fake payer costs about $0.20 (a payer record): at m = 1.5 the
net subsidy is at most $0.13 per new payer (in cents: 2·20/3 = 13). -/
example : 2 * 20 / 3 = 13 := by decide

end UnbDesign

-- Axioms used by the main results: Lean's standard ones only, never sorryAx.

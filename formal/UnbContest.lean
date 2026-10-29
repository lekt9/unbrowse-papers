/-
  Contests on results (spec §56, 28 October 2026; proposed, nothing adopted).

  A challenger entry commits contest stake `x` against another entry of the
  same route; that entry's contributor answers with `y`. Only `m = min x y`
  is at risk on each side. Both entries are re-run on the same calls, and the
  verdict is R5.17's switch test on the re-run counts: the challenger wins only
  if its bound beats the incumbent's rate by δ; ties go to the incumbent. The
  winner gets its `m` back plus the prize, `m` less the burn at β basis points;
  the burn is the rest; each side pays its half `h` of the re-run fee. No
  reserve, earmark, fee or bond enters a contest, and the verdict moves no
  default entry.

  Proved for every input: conservation, the most each side can lose, the
  unmatched stake never at risk, a self-contest always losing, and the verdict
  inheriting the switch test's monotonicity. Not proved: that re-runners
  report truthfully, or that the test's bound is accurate (an input here, as
  in `UnbLaunch` §6.2).

  Not in the 335-theorem count of the adopted model until §56 is adopted.

  Check:  sh formal/run_mc.sh   (imports UnbLaunch; Lean 4 core only)
-/
import UnbLaunch

namespace UnbContest
open UnbLaunch

/-! ## 1. Settlement -/

/-- The stake at risk on each side: the smaller commitment. -/
def matched (x y : Nat) : Nat := min x y

/-- What the winner takes from the loser: `m` less the burn, rounding down,
so the burn takes the rounding remainder. `β` is in basis points. -/
def prize (β m : Nat) : Nat := m * (10000 - β) / 10000

/-- What is burned: the rest of the loser's matched stake. -/
def burned (β m : Nat) : Nat := m - prize β m

/-- Balances touched by one contest: the winner's and loser's contest stake,
the burn and the re-runners. -/
structure Books where
  winner : Nat
  loser : Nat
  burn : Nat
  rerun : Nat
deriving Repr, DecidableEq

/-- Settle a contest with matched stake `m` and half fee `h`. The caller has
already locked `m + h` from each side, which is what the hypotheses of the
theorems below say. -/
def settle (β m h : Nat) (b : Books) : Books :=
  { winner := b.winner + prize β m - h
    loser := b.loser - m - h
    burn := b.burn + burned β m
    rerun := b.rerun + 2 * h }

theorem prize_le (β m : Nat) : prize β m ≤ m := by
  unfold prize
  have : m * (10000 - β) ≤ 10000 * m := by
    rw [Nat.mul_comm 10000 m]; exact Nat.mul_le_mul_left m (Nat.sub_le 10000 β)
  exact Nat.div_le_of_le_mul this

theorem prize_add_burned (β m : Nat) : prize β m + burned β m = m := by
  unfold burned; have := prize_le β m; omega

/-- **A contest creates and destroys nothing**: winner + loser + burn +
re-runners is the same before and after. -/
theorem contest_conserves (β m h : Nat) (b : Books) (hw : h ≤ b.winner) (hl : m + h ≤ b.loser) :
    let a := settle β m h b
    a.winner + a.loser + a.burn + a.rerun = b.winner + b.loser + b.burn + b.rerun := by
  simp only [settle]
  have := prize_add_burned β m
  omega

/-- **The loser loses exactly its matched stake and its half fee**, whatever it
committed beyond the match. -/
theorem loser_loses_matched (β m h : Nat) (b : Books) (hl : m + h ≤ b.loser) :
    (settle β m h b).loser + m + h = b.loser := by
  simp only [settle]; omega

/-- **The unmatched part is never at risk**: committing more than the other side
changes nothing either side can win or lose. -/
theorem excess_never_at_risk (x y : Nat) (hxy : y ≤ x) : matched x y = y ∧ matched y x = y := by
  unfold matched; omega

/-- **The winner never gains more than the matched stake.** -/
theorem winner_gain_le (β m h : Nat) (b : Books) :
    (settle β m h b).winner ≤ b.winner + m := by
  simp only [settle]; have := prize_le β m; omega

/-- With any positive burn, the burn takes at least one unit of every contest
with stake at risk. -/
theorem burned_pos (β m : Nat) (hβ : 0 < β) (hβ' : β ≤ 10000) (hm : 0 < m) : 0 < burned β m := by
  unfold burned prize
  have hlt : m * (10000 - β) < m * 10000 := Nat.mul_lt_mul_of_pos_left (by omega) hm
  have : m * (10000 - β) / 10000 < m := (Nat.div_lt_iff_lt_mul (by omega)).2 hlt
  omega

/-- **Contesting yourself always loses**: when one owner holds both sides,
its two balances together end lower by the burn plus the whole re-run fee,
whichever side wins. -/
theorem self_contest_loses (β m h : Nat) (b : Books) (hw : h ≤ b.winner) (hl : m + h ≤ b.loser) :
    let a := settle β m h b
    a.winner + a.loser + burned β m + 2 * h = b.winner + b.loser := by
  simp only [settle]
  have := prize_add_burned β m
  omega

theorem self_contest_loses_pos (β m h : Nat) (b : Books) (hw : h ≤ b.winner) (hl : m + h ≤ b.loser)
    (hβ : 0 < β) (hβ' : β ≤ 10000) (hm : 0 < m) :
    (settle β m h b).winner + (settle β m h b).loser < b.winner + b.loser := by
  have h1 := self_contest_loses β m h b hw hl
  have h2 := burned_pos β m hβ hβ' hm
  simp only at h1
  omega

/-! ## 2. The verdict is R5.17's switch test on re-run counts -/

/-- The challenger wins when the switch test, run on the re-run uses of both
entries, would switch: the incumbent's shrunk rate on its re-run passes `p` of
`n` calls against the challenger's bound on its re-run uses. -/
def challengerWins (lcb : Nat → Nat → Nat) (c p n δ : Nat) (us : List Use) : Bool :=
  switches lcb (shrunkRate c p n) δ us

/-- **More re-run passes never make the challenger lose a contest it had won.** -/
theorem contest_passes_never_lose (lcb : Nat → Nat → Nat)
    (hmono : ∀ p u k, p ≤ u → lcb p u ≤ lcb (p + k) (u + k))
    (c p n δ : Nat) (us : List Use) (k : Nat)
    (h : challengerWins lcb c p n δ us = true) :
    challengerWins lcb c p n δ (us ++ List.replicate k ⟨true, true⟩) = true :=
  passes_never_lose_switch lcb hmono _ δ us k h

/-- **More re-run failures of the incumbent never make the challenger lose.** -/
theorem incumbent_failures_help (lcb : Nat → Nat → Nat) (c p n f δ : Nat) (us : List Use)
    (hpos : 0 < n + c) (h : challengerWins lcb c p n δ us = true) :
    challengerWins lcb c p (n + f) δ us = true := by
  unfold challengerWins at *
  exact higher_incumbent_harder lcb _ _ δ us (failures_lower_rate c p n f hpos) h

/-- **Ties go to the incumbent**, as in R5.17: unless the challenger's bound is
strictly above the incumbent's re-run rate plus δ, the incumbent wins. -/
theorem contest_tie_to_incumbent (lcb : Nat → Nat → Nat) (c p n δ : Nat) (us : List Use)
    (h : lcb (countedPasses us) (countedUses us) ≤ shrunkRate c p n + δ) :
    challengerWins lcb c p n δ us = false := by
  simp only [challengerWins, switches, decide_eq_false_iff_not]; omega

end UnbContest

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbContest.contest_conserves
#print axioms UnbContest.loser_loses_matched
#print axioms UnbContest.excess_never_at_risk
#print axioms UnbContest.winner_gain_le
#print axioms UnbContest.burned_pos
#print axioms UnbContest.self_contest_loses
#print axioms UnbContest.self_contest_loses_pos
#print axioms UnbContest.contest_passes_never_lose
#print axioms UnbContest.incumbent_failures_help
#print axioms UnbContest.contest_tie_to_incumbent

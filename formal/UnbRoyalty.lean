/-
  Royalty units: an entry's credit as a transferable royalty (spec §96, owner, 5 November 2026; R2.18a, R6.25).

  At an entry's first claim the contract records its credited contributor (R2.18) and mints `royaltyUnits` units for
  that entry to it, already staked. The entry share of every line the entry serves (R6.25) is paid to staked units pro
  rata, through one running sum per entry, as the route pool pays stake (R6.26). Units move only once the credit is
  final (`listing.credit_final`), when a correction can no longer reassign it.

  Proved here, for every input:
  * holders together are never paid more than the entry share (`royalty_payouts_within`);
  * units that aren't staked earn nothing (`unstaked_earns_nothing`);
  * a transfer keeps the total number of units (`transfer_conserves`);
  * an entry's units are minted once, whatever order its claims arrive in (`mint_once`);
  * a transfer and a credit correction are never both allowed at the same epoch (`transfer_or_correct`).
-/
import UnbPool

namespace UnbRoyalty

/-- Units minted for an entry at its first claim (`royalty.units`). -/
def royaltyUnits : Nat := 1000000

/-- What a holder with `s` staked units is paid from entry share `e` when `S` units are staked. -/
def royaltyPay (e s S : Nat) : Nat := UnbPool.payout e s S

/-- **Holders are never paid more than the entry share**, whatever the split of staked units. -/
theorem royalty_payouts_within (e : Nat) (ss : List Nat) :
    (ss.map (fun s => royaltyPay e s ss.sum)).sum ≤ e := UnbPool.pool_payouts_within_pool e ss

/-- **Units that aren't staked earn nothing.** -/
theorem unstaked_earns_nothing (e S : Nat) : royaltyPay e 0 S = 0 := by
  unfold royaltyPay UnbPool.payout
  split <;> simp

/-- A transfer of `x` units from a holder with `a` to one with `b`. -/
def transfer (a b x : Nat) : Nat × Nat := if x ≤ a then (a - x, b + x) else (a, b)

/-- **A transfer keeps the total number of units.** -/
theorem transfer_conserves (a b x : Nat) : (transfer a b x).1 + (transfer a b x).2 = a + b := by
  unfold transfer
  split <;> simp <;> omega

/-- Units minted when a claim arrives: all of them at the first claim, none after. -/
def mintAt (minted : Bool) : Nat := if minted then 0 else royaltyUnits

/-- **An entry's units are minted once**: over any sequence of claims, at most `royaltyUnits` exist. -/
theorem mint_once (claims : List Unit) :
    (claims.foldl (fun (st : Bool × Nat) _ => (true, st.2 + mintAt st.1)) (false, 0)).2 ≤ royaltyUnits := by
  suffices h : ∀ (cs : List Unit) (st : Bool × Nat), (st.1 = false → st.2 = 0) → (st.1 = true → st.2 ≤ royaltyUnits) →
      (cs.foldl (fun (st : Bool × Nat) _ => (true, st.2 + mintAt st.1)) st).2 ≤ royaltyUnits by
    exact h claims (false, 0) (fun _ => rfl) (by simp)
  intro cs
  induction cs with
  | nil =>
    intro st h0 h1
    cases hb : st.1 with
    | false => simp [h0 hb]
    | true => exact h1 hb
  | cons c rest ih =>
    intro st h0 h1
    simp only [List.foldl]
    apply ih
    · intro h; simp at h
    · intro _
      cases hb : st.1 with
      | false => simp [mintAt, hb, h0 hb]
      | true => simp [mintAt]; exact h1 hb

/-- Units may move once the credit is final: `window` epochs after the first credit. -/
def canTransfer (now first window : Nat) : Bool := decide (first + window ≤ now)

/-- A correction (`correctCredit`, R2.18) is accepted only within the window. -/
def canCorrect (now first window : Nat) : Bool := decide (now < first + window)

/-- **A transfer and a correction are never both allowed at the same epoch**, so no one can sell units a correction
later takes away. -/
theorem transfer_or_correct (now first window : Nat) :
    ¬ (canTransfer now first window = true ∧ canCorrect now first window = true) := by
  unfold canTransfer canCorrect
  intro ⟨h1, h2⟩
  simp at h1 h2
  omega

end UnbRoyalty

#print axioms UnbRoyalty.royalty_payouts_within
#print axioms UnbRoyalty.unstaked_earns_nothing
#print axioms UnbRoyalty.transfer_conserves
#print axioms UnbRoyalty.mint_once
#print axioms UnbRoyalty.transfer_or_correct

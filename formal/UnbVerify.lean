/-
  Verifiers earn the route pool; delegation replaces partner bonds; backing
  fraud costs the route's collateral (spec §73, adopted by the owner
  31 October 2026; amends §71), with the red-team amendments of §73.5.

  The serving entry keeps 70% of the contributor share (R6.25). The route's
  pool is paid to its verifiers: wallets whose stake on the route counts
  because, within the last `route_pool.check_every` epochs, their live entry
  served a claimed passed line paid by another identity, or they paid another
  identity's entry a claimed passed check at its listed price (R6.27, R6.29).
  Any address may delegate UNB to a bonded wallet, which pays its delegators
  `1 − κ` of its pool earnings pro rata (R6.30). A fraud proof forfeits the
  fraudster's whole bond; the first valid commitment to it wins
  `fraud.reporter_share` of the fraudster's own bond, and the rest is burned
  (R6.16). An equivocation also takes, pro rata and capped at
  `fraud.backing_cap` times the fraudster's own bond, the stake of backers
  whose checks went through the fraudulent entry, and marks them (R6.31,
  R6.33); a vote may release that stake and those marks, never add to them
  (R6.34).

  Proved for every input: lapsed stake, stake still warming up and self-paid or
  underpriced lines earn or count nothing; serving another identity's payer and
  paying a check both keep stake counting; lapsed stake's earnings are frozen at
  its lapse; the verifiers together are never paid more than the pool; a check
  never pays the checker back its price; the delegation split conserves the
  wallet's pool earnings, and its delegators are paid at most their part, never
  any of the entry share, and lose at most what they delegated; backers lose at
  most the cap in all, nothing if the fraudster had no bond of its own, nothing
  if they never checked through the entry, nothing for a credential leak or a
  retracted version, and each at most its stake on the route at the fraud,
  never its unassigned bond or other routes; only backers whose stake is taken
  are marked; a vote never convicts; the first valid commitment wins the share
  and a copier gets nothing; the reporter's share comes only from the
  fraudster's own bond, and the burn is everything forfeited less that share;
  proving one's own fraud loses at least `1 − ρ` of one's own bond, however
  much is delegated to it; a marked wallet and its delegators collect nothing;
  and a leaked-credential proof (§73.7) takes only the leaker's bond, marks
  nobody, pays its share by the same commit rule, and after its takedown no
  later line on the entry is paid.

  Check:  sh formal/run_mc.sh   (imports UnbPool; Lean 4 core only)
-/
import UnbPool

namespace UnbVerify

/-! ## 1. Checks and lapse (R6.27, R6.29) -/

/-- What a wallet did on a route in an epoch, as the contract sees it from
claimed lines. -/
inductive Act where
  /-- its live entry on the route served a claimed passed line -/
  | served
  /-- it paid a passed detail line on the route that has been claimed (a check) -/
  | checked
  /-- neither -/
  | idle

/-- Serving and paying a check both count as checking the route. -/
def Act.isCheck : Act → Bool
  | .served => true
  | .checked => true
  | .idle => false

/-- The contract's last-check epoch for a wallet on a route, after epoch `e`'s act. -/
def record (last e : Nat) (a : Act) : Nat := if a.isCheck then max last e else last

/-- Stake `s`, added at epoch `added` and last checked at epoch `last`, as it
counts in `Σ_r` at epoch `now`, with check window `w`: from the epoch close
after it was added (the warm-up), until `w` epochs after its last check. -/
def countedAt (added last now w s : Nat) : Nat :=
  if added < now ∧ now ≤ last + w then s else 0

theorem payout_zero (P S : Nat) : UnbPool.payout P 0 S = 0 := by
  unfold UnbPool.payout; split <;> simp

/-- **Lapsed stake earns nothing** (R6.27): stake whose last check is older
than the window is out of `Σ_r`, and its share of any pool is zero. Kept
because the papers cite it; §91 dropped the timer that let stake lapse. -/
theorem lapsed_earns_nothing (added last now w s P S : Nat) (h : last + w < now) :
    UnbPool.payout P (countedAt added last now w s) S = 0 := by
  have hn : ¬ (added < now ∧ now ≤ last + w) := fun ⟨_, h2⟩ => by omega
  unfold countedAt; simp only [hn, ↓reduceIte]; exact payout_zero P S

/-- **Stake still warming up earns nothing**: stake counts only from the epoch
close after it was added. -/
theorem warmup_earns_nothing (added last now w s P S : Nat) (h : now ≤ added) :
    UnbPool.payout P (countedAt added last now w s) S = 0 := by
  have hn : ¬ (added < now ∧ now ≤ last + w) := fun ⟨h1, _⟩ => by omega
  unfold countedAt; simp only [hn, ↓reduceIte]; exact payout_zero P S

/-- Past the warm-up and within the window, the whole stake counts. -/
theorem check_keeps_counting (added last now w s : Nat) (h1 : added < now)
    (h2 : now ≤ last + w) : countedAt added last now w s = s := by
  unfold countedAt; simp only [h1, h2, and_self, ↓reduceIte]

/-- **Any check renews the window**: after a check in epoch `e`, the stake
counts in every epoch up to `e + w` past its warm-up, whatever came before. -/
theorem check_renews (added last e now w s : Nat) (a : Act) (ha : a.isCheck = true)
    (h1 : added < now) (h2 : now ≤ e + w) :
    countedAt added (record last e a) now w s = s := by
  apply check_keeps_counting _ _ _ _ _ h1
  unfold record; simp only [ha, ↓reduceIte]; omega

/-- **Serving counts as a check**: a builder verifies its own route by serving it. -/
theorem serving_counts_as_check (added last e now w s : Nat) (h1 : added < now)
    (h2 : now ≤ e + w) : countedAt added (record last e .served) now w s = s :=
  check_renews added last e now w s .served rfl h1 h2

/-- Spec §91: once a wallet has checked a route (`checked = true`), its stake `s`
counts in `Σ_r` in every epoch after its warm-up (`added < now`), with no lapse
timer (`route_pool.check_every` retired). -/
def countedOnceChecked (added now s : Nat) (checked : Bool) : Nat :=
  if added < now ∧ checked = true then s else 0

/-- **Unchecked stake earns nothing** (R6.27, spec §91): a wallet that has never
served or paid a passed check on the route earns nothing from its pool. -/
theorem unchecked_earns_nothing (added now s P S : Nat) :
    UnbPool.payout P (countedOnceChecked added now s false) S = 0 := by
  unfold countedOnceChecked; simp [payout_zero]

/-- **Checked stake counts after warm-up** (R6.27, spec §91): once checked by
active/passive use or serving, the stake counts without repeated checks. -/
theorem checked_counts_after_warmup (added now s : Nat) (h : added < now) :
    countedOnceChecked added now s true = s := by
  unfold countedOnceChecked; simp [h]

/-- A claimed passed line on the route, as the claim carries it: the identity that
owns the serving entry, the identity the payer wallet is linked to (the staker
links a fresh payer wallet when it submits the check, R6.29), the price paid and
the price in the entry's signed listing. -/
structure Line where
  owner : Nat
  payer : Nat
  paid : Nat
  listed : Nat

/-- What a claimed line counts as for identity `staker` (R6.27, R6.29). A line
paid by its entry's own identity counts for nobody; serving counts for the
entry's owner; a check counts for the payer only at the listed price. -/
def actFor (staker : Nat) (l : Line) : Act :=
  if l.owner = l.payer then .idle
  else if l.owner = staker then .served
  else if l.payer = staker ∧ l.paid = l.listed then .checked
  else .idle

/-- **A line an identity pays its own entry is never a check or a serve**, for anyone. -/
theorem self_paid_never_counts (staker : Nat) (l : Line) (h : l.owner = l.payer) :
    actFor staker l = .idle := by
  simp [actFor, h]

/-- **A check below the listed price never counts.** -/
theorem underpriced_check_never_counts (staker : Nat) (l : Line) (ho : l.owner ≠ staker)
    (hp : l.paid ≠ l.listed) : actFor staker l = .idle := by
  simp [actFor, ho, hp]

/-- Serving a line paid by another identity counts for the entry's owner. -/
theorem other_paid_serve_counts (l : Line) (h : l.owner ≠ l.payer) :
    actFor l.owner l = .served := by
  simp [actFor, h]

/-- A wallet's stake on a route, as the contract keeps it. -/
structure Stake where
  added : Nat
  last : Nat
  s : Nat

/-- The counted stakes of a route's wallets at epoch `now`. -/
def countedList (now w : Nat) (xs : List Stake) : List Nat :=
  xs.map (fun x => countedAt x.added x.last now w x.s)

/-- **The verifiers together are never paid more than the pool**: through the
contract's accumulator, over the stake that counts at the claim. -/
theorem verifiers_within_pool (P K now w : Nat) (xs : List Stake) :
    ((countedList now w xs).map
      (fun s => UnbPool.accPay P s (countedList now w xs).sum K)).sum ≤ P :=
  UnbPool.acc_payouts_within_pool P K _

/-- **A check never pays the checker back its price** (R6.29): on its own check
line of price `p ≥ 1`, what the checker takes back as a staker on the route,
even as the serving entry too, is under `p`. -/
theorem check_never_free (p s S : Nat) (served : Bool) (hs : s ≤ S) (hp : 1 ≤ p) :
    UnbPool.linePay (Unb.contribShare p) s S served < p :=
  UnbPool.wash_pool_never_free p s S served hs hp

/-! ## 4. The fraudster and the reporter (R6.16, R6.32) -/

/-- The reporter's share of the fraudster's own forfeited bond `o`, `ρ` in bps. -/
def reporterPay (ρ o : Nat) : Nat := o * ρ / 10000

/-- A fraud proof: the fraudster's own bond `o`, the UNB delegated to it `d`, its
vesting claims `v` (as the UNB they buy) and the backers' stake taken `B`, and
whether a valid commitment won the share (`won`). Returns (paid to the
submitter, burned). -/
def fraudOutcome (ρ o d v B : Nat) (won : Bool) : Nat × Nat :=
  let r := if won then reporterPay ρ o else 0
  (r, o + d + v + B - r)

/-- A commitment to a fraud proof, `hash(proof, submitter, salt)`, in the order committed:
its submitter and whether it is revealed as a valid proof no earlier than
`fraud.reveal_delay` and within `claims.vest` of committing (otherwise it is void). -/
structure Commit where
  who : Nat
  valid : Bool

/-- The first valid commitment wins the reporter's share (R6.16). -/
def winner : List Commit → Option Nat
  | [] => none
  | c :: cs => if c.valid then some c.who else winner cs

/-- What wallet `a` is paid for a proof's commitments `cs`. -/
def sharePaid (ρ o : Nat) (cs : List Commit) (a : Nat) : Nat :=
  if winner cs = some a then reporterPay ρ o else 0

/-- **The first valid commitment wins**: its submitter is paid the share, and a
wallet that copies the proof later is paid nothing. -/
theorem first_commit_wins (ρ o : Nat) (c : Commit) (cs : List Commit) (hc : c.valid = true)
    (a : Nat) (ha : a ≠ c.who) :
    sharePaid ρ o (c :: cs) c.who = reporterPay ρ o ∧ sharePaid ρ o (c :: cs) a = 0 := by
  have hw : winner (c :: cs) = some c.who := by simp [winner, hc]
  refine ⟨by simp [sharePaid, hw], ?_⟩
  have : ¬ (some c.who = some a) := fun h => ha (Option.some.inj h).symm
  simp [sharePaid, hw, this]

/-- **A proof revealed without a valid commitment pays nobody**: the share is burned. -/
theorem uncommitted_share_burned (ρ o : Nat) (cs : List Commit) (h : winner cs = none) (a : Nat) :
    sharePaid ρ o cs a = 0 := by
  simp [sharePaid, h]

theorem reporterPay_le (ρ o : Nat) (h : ρ ≤ 10000) : reporterPay ρ o ≤ o := by
  unfold reporterPay
  apply Nat.div_le_of_le_mul
  rw [Nat.mul_comm 10000 o]
  exact Nat.mul_le_mul_left o h

/-- **The reporter's share comes only from the fraudster's own bond**: it is at
most that bond, and the same whatever was delegated to the fraudster, whatever
its claims and whatever backed the route. -/
theorem reporter_from_own_bond (ρ o d v B d' v' B' : Nat) (won : Bool) (h : ρ ≤ 10000) :
    (fraudOutcome ρ o d v B won).1 ≤ o ∧
      (fraudOutcome ρ o d v B won).1 = (fraudOutcome ρ o d' v' B' won).1 := by
  refine ⟨?_, rfl⟩
  cases won
  · exact Nat.zero_le o
  · exact reporterPay_le ρ o h

/-- **Burned = forfeited − the reporter's share**: everything forfeited is either
paid to the submitter or burned, and nothing else is paid. -/
theorem fraud_burn_conserves (ρ o d v B : Nat) (won : Bool) (h : ρ ≤ 10000) :
    (fraudOutcome ρ o d v B won).1 + (fraudOutcome ρ o d v B won).2 = o + d + v + B := by
  have := reporterPay_le ρ o h
  cases won <;> simp only [fraudOutcome, Bool.false_eq_true, ite_true, ite_false] <;> omega

/-- What a fraudster that proves its own fraud from another wallet loses, both
wallets together: its own bond `o` and vesting claims `v`, less what the proof
pays its submitter when its commitment wins. The UNB delegated to it, `d`, is
its delegators' and is burned in full; the backers' `B` is burned too, and any
stake the reporter wallet itself backed the route with is only a further loss. -/
def selfReportLoss (ρ o d v B : Nat) : Nat := o + v - (fraudOutcome ρ o d v B true).1

/-- **Self-reporting never pays** (R6.32): with `ρ < 1`, the fraudster and its
reporter wallet together lose at least `(1 − ρ)` of the fraudster's own bond,
and lose something whenever that bond is positive, for any amount `d` delegated
to the fraudster and any backing `B`. -/
theorem self_report_loses (ρ o d v B : Nat) (h : ρ < 10000) :
    (10000 - ρ) * o ≤ 10000 * selfReportLoss ρ o d v B ∧
      (0 < o → 0 < selfReportLoss ρ o d v B) := by
  show (10000 - ρ) * o ≤ 10000 * (o + v - reporterPay ρ o) ∧ (0 < o → 0 < o + v - reporterPay ρ o)
  have hr : 10000 * reporterPay ρ o ≤ o * ρ := Nat.mul_div_le (o * ρ) 10000
  have hle := reporterPay_le ρ o (Nat.le_of_lt h)
  have hsplit : (10000 - ρ) * o + o * ρ = 10000 * o := by
    rw [Nat.sub_mul, Nat.mul_comm o ρ]
    exact Nat.sub_add_cancel (Nat.mul_le_mul_right o (Nat.le_of_lt h))
  refine ⟨?_, fun ho => ?_⟩
  · rw [Nat.mul_sub, Nat.mul_add]
    generalize reporterPay ρ o = r at hr hle ⊢
    generalize (10000 - ρ) * o = a at hsplit ⊢
    generalize o * ρ = x at hr hsplit
    have : 10000 * r ≤ 10000 * o := Nat.mul_le_mul_left 10000 hle
    omega
  · have hlt : reporterPay ρ o < o := by
      unfold reporterPay
      apply (Nat.div_lt_iff_lt_mul (by decide : 0 < 10000)).2
      exact Nat.mul_lt_mul_of_pos_left h ho
    omega

end UnbVerify

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbVerify.unchecked_earns_nothing
#print axioms UnbVerify.checked_counts_after_warmup
#print axioms UnbVerify.warmup_earns_nothing
#print axioms UnbVerify.serving_counts_as_check
#print axioms UnbVerify.self_paid_never_counts
#print axioms UnbVerify.underpriced_check_never_counts
#print axioms UnbVerify.other_paid_serve_counts
#print axioms UnbVerify.verifiers_within_pool
#print axioms UnbVerify.check_never_free
#print axioms UnbVerify.first_commit_wins
#print axioms UnbVerify.uncommitted_share_burned
#print axioms UnbVerify.reporter_from_own_bond
#print axioms UnbVerify.fraud_burn_conserves
#print axioms UnbVerify.self_report_loses

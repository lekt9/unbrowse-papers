/-
  Verifiers earn the route pool; delegation replaces partner bonds; backing
  fraud costs the route's collateral (spec §73, adopted by the owner
  31 October 2026; amends §71).

  The serving entry keeps 70% of the contributor share (R6.25). The route's
  pool is paid to its verifiers: wallets whose stake on the route counts
  because, within the last `route_pool.check_every` epochs, their live entry
  served a claimed passed line or they paid a claimed passed check on the
  route (R6.27, R6.29). Any address may delegate UNB to a bonded wallet, which
  pays its delegators `1 − κ` of its pool earnings pro rata (R6.30). A fraud
  proof forfeits the fraudster's whole bond, pays `fraud.reporter_share` of the
  fraudster's own bond to the submitter and burns the rest (R6.16); it also
  burns the stake backing the route, and nothing else of a backer's (R6.31);
  and it marks each backer, whose pool earnings are burned while marked
  (R6.33).

  Proved for every input: stake that has lapsed, or is still warming up,
  earns nothing; serving and paying a check both keep stake counting; lapsed
  stake's earnings are frozen at its lapse epoch; the verifiers together are
  never paid more than the pool; a check never pays the checker back its
  price; the delegation split conserves the wallet's pool earnings, its
  delegators are paid at most their part and never any of the entry share,
  and they lose at most what they delegated; a backing forfeit takes at most
  the backer's stake on the route plus stake recently taken off it, and never
  its unassigned bond or its other routes, so no wallet is slashed whole; the
  reporter's share comes only from the fraudster's own bond, and the burn is
  everything forfeited less that share; proving one's own fraud loses at least
  `1 − ρ` of one's own bond, however much is delegated to it (a share taken on
  delegated UNB too would pay); and a marked wallet and its delegators collect
  nothing.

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
than the window is out of `Σ_r`, and its share of any pool is zero. -/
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

/-- An epoch with no claimed serve and no claimed check renews nothing. -/
theorem idle_renews_nothing (last e : Nat) : record last e .idle = last := rfl

/-- A wallet's pending pool earnings read at epoch `now` (R6.26): stake `s`
checkpointed at `d`, against the route's per-epoch accumulator snapshots `acc`,
read at the stake's lapse epoch once it has lapsed. -/
def pendingAt (acc : Nat → Nat) (s d now lapse K : Nat) : Nat :=
  s * (acc (min now lapse) - d) / K

/-- **Lapsed stake's earnings are frozen** at its lapse epoch: whatever the
route earns after the lapse, the stake's pending earnings don't grow. -/
theorem lapsed_stake_frozen (acc : Nat → Nat) (s d now lapse K : Nat) (h : lapse ≤ now) :
    pendingAt acc s d now lapse K = pendingAt acc s d lapse lapse K := by
  unfold pendingAt; rw [Nat.min_eq_right h, Nat.min_self]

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

/-! ## 2. Delegation (R6.30) -/

/-- The delegators' part of a wallet's pool earnings `E`: `1 − κ` of it, `κ` the
commission in bps, in proportion of delegated `d` to total bond `o + d`. -/
def delegPart (E κ o d : Nat) : Nat :=
  if o + d = 0 then 0 else E * (10000 - κ) / 10000 * d / (o + d)

/-- What the wallet keeps: the rest, so rounding never loses a unit. -/
def walletPart (E κ o d : Nat) : Nat := E - delegPart E κ o d

theorem net_le (E κ : Nat) : E * (10000 - κ) / 10000 ≤ E := by
  apply Nat.div_le_of_le_mul
  rw [Nat.mul_comm 10000 E]
  exact Nat.mul_le_mul_left E (Nat.sub_le 10000 κ)

theorem delegPart_le (E κ o d : Nat) : delegPart E κ o d ≤ E := by
  unfold delegPart
  split
  · exact Nat.zero_le E
  · refine Nat.le_trans ?_ (net_le E κ)
    apply Nat.div_le_of_le_mul
    rw [Nat.mul_comm (o + d)]
    exact Nat.mul_le_mul_left _ (Nat.le_add_left d o)

/-- **The delegation split conserves the wallet's pool earnings**: commission
part + delegators' part = earnings. -/
theorem deleg_split_conserves (E κ o d : Nat) :
    walletPart E κ o d + delegPart E κ o d = E := by
  have := delegPart_le E κ o d
  unfold walletPart; omega

/-- **Delegators are paid at most their part**: paid through an accumulator over
their shares, as the contract does, they together never get more than it. -/
theorem delegators_within_part (E κ o K : Nat) (ds : List Nat) :
    (ds.map (fun x => UnbPool.accPay (delegPart E κ o ds.sum) x ds.sum K)).sum
      ≤ delegPart E κ o ds.sum :=
  UnbPool.acc_payouts_within_pool _ K ds

/-- **Delegators get none of the entry share**: on a line, what the wallet's
delegators are paid is within the route pool's part, `c` less the entry's part. -/
theorem delegators_no_entry_share (c s S κ o d : Nat) (hs : s ≤ S) :
    delegPart (UnbPool.poolPart c * s / S) κ o d ≤ c - UnbPool.entryPart c :=
  Nat.le_trans (delegPart_le _ κ o d) (UnbPool.poolShare_le c s S hs)

/-- The delegators' part of a forfeit `F` of the wallet's bond, pro rata. -/
def delegLoss (F o d : Nat) : Nat := if o + d = 0 then 0 else F * d / (o + d)

/-- **Delegators lose at most what they delegated**: any forfeit of the wallet's
bond, the whole of it included, shared pro rata. -/
theorem deleg_loss_le (F o d : Nat) (h : F ≤ o + d) : delegLoss F o d ≤ d := by
  unfold delegLoss
  split
  · exact Nat.zero_le d
  · apply Nat.div_le_of_le_mul
    exact Nat.mul_le_mul_right d h

/-! ## 3. The backing forfeit (R6.31) -/

/-- A backer of route `r`: its unassigned bond, its stake on `r`, the stake it
took off `r` within `claims.unbond` (still cooling), and its stake on other
routes. Own and delegated UNB alike. -/
structure Backer where
  unassigned : Nat
  onRoute : Nat
  cooling : Nat
  others : List Nat

def Backer.total (b : Backer) : Nat := b.unassigned + b.onRoute + b.cooling + b.others.sum

/-- A fraud proof about an entry on `r`, for a wallet that isn't the fraudster:
burns its stake on `r` and its cooling stake from `r`, unless it submitted the
proof. Returns (burned, the backer after). -/
def backForfeit (submitter : Bool) (b : Backer) : Nat × Backer :=
  if submitter then (0, b) else (b.onRoute + b.cooling, { b with onRoute := 0, cooling := 0 })

/-- **A backer loses at most its stake on the route plus what it recently took off it.** -/
theorem backing_loss_bounded (sub : Bool) (b : Backer) :
    (backForfeit sub b).1 ≤ b.onRoute + b.cooling := by
  cases sub <;> simp [backForfeit]

/-- **A backing forfeit never touches the backer's unassigned bond or its other routes.** -/
theorem backing_spares_rest (sub : Bool) (b : Backer) :
    (backForfeit sub b).2.unassigned = b.unassigned ∧ (backForfeit sub b).2.others = b.others := by
  cases sub <;> simp [backForfeit]

/-- What is burned plus what the backer keeps is what it had. -/
theorem backing_forfeit_conserves (sub : Bool) (b : Backer) :
    (backForfeit sub b).1 + (backForfeit sub b).2.total = b.total := by
  cases sub <;> simp [backForfeit, Backer.total] <;> omega

/-- **No wallet is slashed whole**: a backer with any bond outside the route
(unassigned, or on other routes) still holds it after the forfeit. -/
theorem no_wallet_slashed_whole (sub : Bool) (b : Backer) :
    b.unassigned + b.others.sum ≤ (backForfeit sub b).2.total := by
  have ⟨h1, h2⟩ := backing_spares_rest sub b
  unfold Backer.total; rw [h1, h2]; omega

/-- The proof's submitter keeps its own stake on the route. -/
theorem submitter_keeps_stake (b : Backer) : backForfeit true b = (0, b) := rfl

/-! ## 4. The fraudster and the reporter (R6.16, R6.32) -/

/-- The reporter's share of the fraudster's own forfeited bond `o`, `ρ` in bps. -/
def reporterPay (ρ o : Nat) : Nat := o * ρ / 10000

/-- A fraud proof: the fraudster's own bond `o`, the UNB delegated to it `d`, its
vesting claims `v` (as the UNB they buy) and the backers' collateral `B`.
Returns (paid to the submitter, burned). -/
def fraudOutcome (ρ o d v B : Nat) : Nat × Nat :=
  (reporterPay ρ o, o + d + v + B - reporterPay ρ o)

theorem reporterPay_le (ρ o : Nat) (h : ρ ≤ 10000) : reporterPay ρ o ≤ o := by
  unfold reporterPay
  apply Nat.div_le_of_le_mul
  rw [Nat.mul_comm 10000 o]
  exact Nat.mul_le_mul_left o h

/-- **The reporter's share comes only from the fraudster's own bond**: it is at
most that bond, and the same whatever was delegated to the fraudster, whatever
its claims and whatever backed the route. -/
theorem reporter_from_own_bond (ρ o d v B d' v' B' : Nat) (h : ρ ≤ 10000) :
    (fraudOutcome ρ o d v B).1 ≤ o ∧ (fraudOutcome ρ o d v B).1 = (fraudOutcome ρ o d' v' B').1 :=
  ⟨reporterPay_le ρ o h, rfl⟩

/-- **Burned = forfeited − the reporter's share**: everything forfeited is either
paid to the submitter or burned, and nothing else is paid. -/
theorem fraud_burn_conserves (ρ o d v B : Nat) (h : ρ ≤ 10000) :
    (fraudOutcome ρ o d v B).1 + (fraudOutcome ρ o d v B).2 = o + d + v + B := by
  have := reporterPay_le ρ o h
  unfold fraudOutcome; simp only; omega

/-- What a fraudster that proves its own fraud from another wallet loses, both
wallets together: its own bond `o` and vesting claims `v`, less what the proof
pays its submitter. The UNB delegated to it, `d`, is its delegators' and is
burned in full; the backers' `B` is burned too. -/
def selfReportLoss (ρ o d v B : Nat) : Nat := o + v - (fraudOutcome ρ o d v B).1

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

/-- Why the share is taken on the fraudster's own bond only: taken at 25% on
own plus delegated UNB, a fraudster with 4 units of its own and 16 delegated
would be paid 5 for proving its own fraud, more than the 4 it loses. -/
theorem share_on_delegated_pays : 4 < (4 + 16) * 2500 / 10000 := by decide

/-! ## 5. The mark (R6.33) -/

/-- Whether a wallet marked at epoch `since` for `len` epochs is marked at `now`. -/
def marked (since len now : Nat) : Bool := decide (since ≤ now ∧ now < since + len)

/-- Collecting pool earnings `E` (R6.26, R6.30): (paid to the wallet, paid to
its delegators, burned). While marked, all of it is burned. -/
def collect (m : Bool) (E κ o d : Nat) : Nat × Nat × Nat :=
  if m then (0, 0, E) else (walletPart E κ o d, delegPart E κ o d, 0)

/-- **A marked wallet collects nothing, and neither do its delegators**: while
the mark lasts, its pool earnings on every route are burned when collected. -/
theorem marked_collects_nothing (since len now E κ o d : Nat) (h1 : since ≤ now)
    (h2 : now < since + len) :
    (collect (marked since len now) E κ o d).1 = 0 ∧
      (collect (marked since len now) E κ o d).2.1 = 0 := by
  have : marked since len now = true := by unfold marked; simp [h1, h2]
  rw [this]; exact ⟨rfl, rfl⟩

/-- Collecting conserves the earnings: paid to the wallet, to its delegators and burned. -/
theorem collect_conserves (m : Bool) (E κ o d : Nat) :
    (collect m E κ o d).1 + (collect m E κ o d).2.1 + (collect m E κ o d).2.2 = E := by
  cases m
  · simp only [collect, Bool.false_eq_true, ite_false]
    have := deleg_split_conserves E κ o d; omega
  · simp [collect]

/-- The mark ends: `len` epochs after it was set, the wallet collects as before. -/
theorem mark_expires (since len now : Nat) (h : since + len ≤ now) :
    marked since len now = false := by
  unfold marked; simp only [decide_eq_false_iff_not]; omega

end UnbVerify

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbVerify.lapsed_earns_nothing
#print axioms UnbVerify.warmup_earns_nothing
#print axioms UnbVerify.check_renews
#print axioms UnbVerify.serving_counts_as_check
#print axioms UnbVerify.lapsed_stake_frozen
#print axioms UnbVerify.verifiers_within_pool
#print axioms UnbVerify.check_never_free
#print axioms UnbVerify.deleg_split_conserves
#print axioms UnbVerify.delegators_within_part
#print axioms UnbVerify.delegators_no_entry_share
#print axioms UnbVerify.deleg_loss_le
#print axioms UnbVerify.backing_loss_bounded
#print axioms UnbVerify.backing_spares_rest
#print axioms UnbVerify.backing_forfeit_conserves
#print axioms UnbVerify.no_wallet_slashed_whole
#print axioms UnbVerify.reporter_from_own_bond
#print axioms UnbVerify.fraud_burn_conserves
#print axioms UnbVerify.self_report_loses
#print axioms UnbVerify.share_on_delegated_pays
#print axioms UnbVerify.marked_collects_nothing
#print axioms UnbVerify.collect_conserves
#print axioms UnbVerify.mark_expires

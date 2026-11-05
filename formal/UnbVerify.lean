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

  Since then, spec §89 removed delegation (UNB enters a bond only as the
  wallet's own stake) and §91 retired the check window: stake counts once
  checked and never lapses (`countedOnceChecked`). The delegation and
  window lemmas below are kept as history.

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

/-- An epoch with no claimed serve and no claimed check renews nothing. -/
theorem idle_renews_nothing (last e : Nat) : record last e .idle = last := rfl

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

/-! ## 3. The backing forfeit (R6.31, R6.33, R6.34) -/

/-- The kind of a fraud proof (R6.15): two conflicting signed statements, or a
published body that holds a credential. -/
inductive Proof where
  | equivocation
  | credential

/-- A backer of route `r` at a fraud proof about an entry on `r`: its unassigned
bond, its stake on `r` now, its stake cooling from `r`, its stake on other routes
(own and delegated UNB alike), the stake it had on `r` at the fraud's epoch, and
whether one of its checks in the window before the fraud went through the
fraudulent entry. -/
structure Backer where
  id : Nat
  unassigned : Nat
  onRoute : Nat
  cooling : Nat
  others : List Nat
  atFraud : Nat
  reviewed : Bool

def Backer.total (b : Backer) : Nat := b.unassigned + b.onRoute + b.cooling + b.others.sum

/-- What a backer has at risk: if it reviewed the fraudulent entry, the stake it
had on `r` at the fraud's epoch, as far as it is still on `r` or cooling from it. -/
def exposure (b : Backer) : Nat :=
  if b.reviewed then min b.atFraud (b.onRoute + b.cooling) else 0

/-- Whether backers answer for the proof: an equivocation the contributor had not
marked broken itself before any proof was committed. A credential leak never
takes backers' stake. -/
def backersAnswer : Proof → Bool → Bool
  | .equivocation, retracted => !retracted
  | .credential, _ => false

/-- One exposure's part of the cap: in full if the backers' exposures `E` in all
fit under `k` times the fraudster's own forfeited bond `o`, else pro rata. -/
def take (k o E e : Nat) : Nat := if E ≤ k * o then e else e * (k * o) / E

/-- What a fraud proof takes from one backer, given the backers' exposures `E` in all. -/
def backerTake (k o : Nat) (p : Proof) (retracted : Bool) (E : Nat) (b : Backer) : Nat :=
  if backersAnswer p retracted then take k o E (exposure b) else 0

/-- What a proof takes from every backer of the route. -/
def takes (k o : Nat) (p : Proof) (retracted : Bool) (bs : List Backer) : List Nat :=
  bs.map (backerTake k o p retracted (bs.map exposure).sum)

theorem take_le (k o E e : Nat) : take k o E e ≤ e := by
  unfold take
  split
  · exact Nat.le_refl e
  · apply Nat.div_le_of_le_mul
    rw [Nat.mul_comm E e]
    exact Nat.mul_le_mul_left e (by omega)

theorem sum_const_zero {α : Type} (xs : List α) : (xs.map (fun _ => (0 : Nat))).sum = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [ih]

theorem backerTake_unanswered (k o : Nat) (p : Proof) (r : Bool) (E : Nat)
    (h : backersAnswer p r = false) : backerTake k o p r E = fun _ => 0 := by
  funext b; simp [backerTake, h]

theorem takes_within_cap (k o : Nat) (es : List Nat) :
    (es.map (take k o es.sum)).sum ≤ k * o := by
  unfold take
  by_cases h : es.sum ≤ k * o
  · simp only [h, ite_true, List.map_id_fun', id_eq]
  · simp only [h, ite_false]
    have hE : 0 < es.sum := by omega
    have e : es.map (fun e => e * (k * o) / es.sum) =
        (es.map (· * (k * o))).map (· / es.sum) := by
      simp [List.map_map, Function.comp_def]
    rw [e]
    refine Nat.le_trans (UnbPool.sum_div_le _ _) ?_
    rw [UnbPool.sum_mul_right, Nat.mul_comm]
    exact Nat.le_of_eq (Nat.mul_div_cancel _ hE)

/-- **Backers lose at most `k` times the fraudster's own forfeited bond in all**
(R6.31, `fraud.backing_cap`): whatever the backers staked, and however many. -/
theorem backing_within_cap (k o : Nat) (p : Proof) (r : Bool) (bs : List Backer) :
    (takes k o p r bs).sum ≤ k * o := by
  unfold takes backerTake
  cases h : backersAnswer p r
  · simp [sum_const_zero]
  · simp only [ite_true]
    have e : bs.map (fun b => take k o (bs.map exposure).sum (exposure b)) =
        (bs.map exposure).map (take k o (bs.map exposure).sum) := by
      simp [List.map_map, Function.comp_def]
    rw [e]
    exact takes_within_cap k o _

/-- **A fraudster with no own bond burns no backer's stake**: a fresh wallet that
equivocates and reports itself takes nothing from anyone else. -/
theorem zero_bond_burns_no_backer (k : Nat) (p : Proof) (r : Bool) (bs : List Backer) :
    (takes k 0 p r bs).sum = 0 := by
  have := backing_within_cap k 0 p r bs
  rw [Nat.mul_zero] at this
  omega

/-- **A backer that never checked through the fraudulent entry loses nothing.** -/
theorem unreviewed_loses_nothing (k o : Nat) (p : Proof) (r : Bool) (E : Nat) (b : Backer)
    (h : b.reviewed = false) : backerTake k o p r E b = 0 := by
  simp [backerTake, exposure, h, take]

/-- **A credential leak takes nothing from backers**: only the leaker's bond is forfeited. -/
theorem credential_takes_nothing (k o : Nat) (r : Bool) (bs : List Backer) :
    (takes k o .credential r bs).sum = 0 := by
  unfold takes; rw [backerTake_unanswered _ _ _ _ _ rfl]; exact sum_const_zero bs

/-- **A contributor's own retraction spares backers**: an equivocation on a version
the contributor marked broken before any proof was committed takes nothing from them. -/
theorem retraction_spares_backers (k o : Nat) (bs : List Backer) :
    (takes k o .equivocation true bs).sum = 0 := by
  unfold takes; rw [backerTake_unanswered _ _ _ _ _ rfl]; exact sum_const_zero bs

/-- **A backer loses at most what it had on the route at the fraud's epoch**, and
at most what is still on the route or cooling from it. -/
theorem backing_loss_bounded (k o : Nat) (p : Proof) (r : Bool) (E : Nat) (b : Backer) :
    backerTake k o p r E b ≤ b.atFraud ∧ backerTake k o p r E b ≤ b.onRoute + b.cooling := by
  have hx : backerTake k o p r E b ≤ exposure b := by
    unfold backerTake; split
    · exact take_le k o E _
    · exact Nat.zero_le _
  have h1 : exposure b ≤ min b.atFraud (b.onRoute + b.cooling) := by
    unfold exposure; split
    · exact Nat.le_refl _
    · exact Nat.zero_le _
  have h2 := Nat.min_le_left b.atFraud (b.onRoute + b.cooling)
  have h3 := Nat.min_le_right b.atFraud (b.onRoute + b.cooling)
  omega

/-- Applying a take `t` to a backer: from its cooling stake first, then its stake on the route. -/
def applyTake (t : Nat) (b : Backer) : Backer :=
  { b with cooling := b.cooling - t, onRoute := b.onRoute - (t - b.cooling) }

/-- **A backing forfeit never touches the backer's unassigned bond or its other routes.** -/
theorem backing_spares_rest (t : Nat) (b : Backer) :
    (applyTake t b).unassigned = b.unassigned ∧ (applyTake t b).others = b.others :=
  ⟨rfl, rfl⟩

/-- What is burned plus what the backer keeps is what it had. -/
theorem backing_forfeit_conserves (t : Nat) (b : Backer) (h : t ≤ b.onRoute + b.cooling) :
    t + (applyTake t b).total = b.total := by
  simp only [applyTake, Backer.total]; omega

/-- **No wallet is slashed whole**: a backer keeps all its bond outside the route. -/
theorem no_wallet_slashed_whole (t : Nat) (b : Backer) :
    b.unassigned + b.others.sum ≤ (applyTake t b).total := by
  simp only [applyTake, Backer.total]; omega

/-- The backers a proof marks (R6.33): those whose stake it takes. -/
def marks (k o : Nat) (p : Proof) (r : Bool) (bs : List Backer) : List Nat :=
  (bs.filter (fun b => decide (0 < backerTake k o p r (bs.map exposure).sum b))).map Backer.id

/-- **Only backers whose stake is taken are marked.** -/
theorem only_taken_marked (k o : Nat) (p : Proof) (r : Bool) (bs : List Backer) (i : Nat)
    (h : i ∈ marks k o p r bs) :
    ∃ b ∈ bs, b.id = i ∧ 0 < backerTake k o p r (bs.map exposure).sum b := by
  unfold marks at h
  rcases List.mem_map.1 h with ⟨b, hb, rfl⟩
  rcases List.mem_filter.1 hb with ⟨hm, hp⟩
  exact ⟨b, hm, rfl, of_decide_eq_true hp⟩

/-- **A credential leak marks nobody.** -/
theorem credential_marks_nobody (k o : Nat) (r : Bool) (bs : List Backer) :
    marks k o .credential r bs = [] := by
  unfold marks; rw [backerTake_unanswered _ _ _ _ _ rfl]; simp

/-- The accident vote (R6.34): revealed votes and, of them, those finding the
equivocation accidental. -/
structure Verdict where
  revealed : Nat
  accidental : Nat

/-- The frozen stake is released only with a quorum `q` and a majority finding it accidental. -/
def releases (q : Nat) (v : Verdict) : Bool := decide (q ≤ v.revealed ∧ v.revealed < 2 * v.accidental)

/-- After the vote: (backers' stake burned, wallets marked). -/
def afterVote (q : Nat) (v : Verdict) (burn : Nat) (ms : List Nat) : Nat × List Nat :=
  if releases q v then (0, []) else (burn, ms)

/-- **A vote never convicts**: whatever the jurors reveal, the backers' stake burned
after the vote is at most what the proof froze, and everyone marked after it was
marked by the proof. -/
theorem vote_never_convicts (q : Nat) (v : Verdict) (burn : Nat) (ms : List Nat) :
    (afterVote q v burn ms).1 ≤ burn ∧ ∀ i ∈ (afterVote q v burn ms).2, i ∈ ms := by
  unfold afterVote
  split
  · exact ⟨Nat.zero_le _, fun i hi => by simp at hi⟩
  · exact ⟨Nat.le_refl _, fun i hi => hi⟩

/-- Without a quorum of revealed votes, the burn and the marks stand. -/
theorem no_quorum_no_release (q : Nat) (v : Verdict) (burn : Nat) (ms : List Nat)
    (h : v.revealed < q) : afterVote q v burn ms = (burn, ms) := by
  have : releases q v = false := by
    unfold releases; simp only [decide_eq_false_iff_not]; omega
  simp [afterVote, this]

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

/-! ## 6. Leaked credentials (R6.15(b), R6.36, R7.20) -/

/-- A whole fraud proof: what the winning commitment is paid and what is burned.
Backers answer only as R6.31 says; the share goes to the first valid
commitment, or is burned when there is none (R6.16). -/
def proofOutcome (p : Proof) (k ρ o d v : Nat) (retracted : Bool) (bs : List Backer)
    (cs : List Commit) : Nat × Nat :=
  fraudOutcome ρ o d v (takes k o p retracted bs).sum (winner cs).isSome

/-- **A leak proof takes only the leaker's own bond**: what it pays and burns is
exactly the leaker's bond, the UNB delegated to it and its vesting claims, and it
marks nobody. -/
theorem leak_takes_only_leaker (k ρ o d v : Nat) (r : Bool) (bs : List Backer)
    (cs : List Commit) (h : ρ ≤ 10000) :
    (proofOutcome .credential k ρ o d v r bs cs).1 +
        (proofOutcome .credential k ρ o d v r bs cs).2 = o + d + v ∧
      marks k o .credential r bs = [] := by
  refine ⟨?_, credential_marks_nobody k o r bs⟩
  unfold proofOutcome
  rw [fraud_burn_conserves _ _ _ _ _ _ h, credential_takes_nothing]
  rfl

/-- **A leak's reporter share follows the same commit rule**: it is the share of the
leaker's own bond when a valid commitment won, nothing otherwise, and the same as
for an equivocation proof against the same wallet. -/
theorem leak_share_same_commit_rule (k ρ o d v : Nat) (r r' : Bool) (bs bs' : List Backer)
    (cs : List Commit) :
    (proofOutcome .credential k ρ o d v r bs cs).1 =
        (if (winner cs).isSome then reporterPay ρ o else 0) ∧
      (proofOutcome .credential k ρ o d v r bs cs).1 =
        (proofOutcome .equivocation k ρ o d v r' bs' cs).1 :=
  ⟨rfl, rfl⟩

/-- What a claimed line of price `p`, made in epoch `e`, pays on an entry taken
down at epoch `t` (or never, `none`). -/
def linePaid (takenDown : Option Nat) (e p : Nat) : Nat :=
  match takenDown with
  | some t => if t ≤ e then 0 else p
  | none => p

/-- **After a takedown, no later line on the entry is paid.** -/
theorem takedown_pays_no_later_line (t : Nat) (ls : List (Nat × Nat))
    (h : ∀ l ∈ ls, t ≤ l.1) : (ls.map (fun l => linePaid (some t) l.1 l.2)).sum = 0 := by
  induction ls with
  | nil => rfl
  | cons l ls ih =>
    have hl : t ≤ l.1 := h l (List.mem_cons_self ..)
    have hr := ih (fun x hx => h x (List.mem_cons_of_mem _ hx))
    simp only [List.map_cons, List.sum_cons, linePaid, hl, ite_true] at hr ⊢
    omega

end UnbVerify

/-! ## Axioms used: Lean's standard ones only, never sorryAx -/
#print axioms UnbVerify.lapsed_earns_nothing
#print axioms UnbVerify.unchecked_earns_nothing
#print axioms UnbVerify.checked_counts_after_warmup
#print axioms UnbVerify.warmup_earns_nothing
#print axioms UnbVerify.check_renews
#print axioms UnbVerify.serving_counts_as_check
#print axioms UnbVerify.lapsed_stake_frozen
#print axioms UnbVerify.self_paid_never_counts
#print axioms UnbVerify.underpriced_check_never_counts
#print axioms UnbVerify.other_paid_serve_counts
#print axioms UnbVerify.verifiers_within_pool
#print axioms UnbVerify.check_never_free
#print axioms UnbVerify.deleg_split_conserves
#print axioms UnbVerify.delegators_within_part
#print axioms UnbVerify.delegators_no_entry_share
#print axioms UnbVerify.deleg_loss_le
#print axioms UnbVerify.backing_within_cap
#print axioms UnbVerify.zero_bond_burns_no_backer
#print axioms UnbVerify.unreviewed_loses_nothing
#print axioms UnbVerify.credential_takes_nothing
#print axioms UnbVerify.retraction_spares_backers
#print axioms UnbVerify.backing_loss_bounded
#print axioms UnbVerify.backing_spares_rest
#print axioms UnbVerify.backing_forfeit_conserves
#print axioms UnbVerify.no_wallet_slashed_whole
#print axioms UnbVerify.only_taken_marked
#print axioms UnbVerify.credential_marks_nobody
#print axioms UnbVerify.vote_never_convicts
#print axioms UnbVerify.no_quorum_no_release
#print axioms UnbVerify.first_commit_wins
#print axioms UnbVerify.uncommitted_share_burned
#print axioms UnbVerify.reporter_from_own_bond
#print axioms UnbVerify.fraud_burn_conserves
#print axioms UnbVerify.self_report_loses
#print axioms UnbVerify.share_on_delegated_pays
#print axioms UnbVerify.marked_collects_nothing
#print axioms UnbVerify.collect_conserves
#print axioms UnbVerify.mark_expires
#print axioms UnbVerify.leak_takes_only_leaker
#print axioms UnbVerify.leak_share_same_commit_rule
#print axioms UnbVerify.takedown_pays_no_later_line

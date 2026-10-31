/-
  UNB at launch (spec §47.1 and §48, 27 October 2026): the supply ledger with
  a founder account and a rewards reserve (20% here; 10% since spec §68, and
  every bound holds for any reserve share), distribution schedules, the
  entry bond priced in UNB by the join-rate rule, the pool's buy cost, reserve
  bounty rewards, and the C16 rating and refund rules that are exact
  statements. Proved for every input.

  Sections 7-9 (proposed 27 October 2026, nothing adopted): the seat bond tied
  to the UNB its route's fees burned, starter bonds lent from the reserve, and
  the split between UNB earmarked for indexers and an own, time-vested part.
  Since spec §68 (29 October 2026) the earmarked part is the indexer-seeding
  part of the 10% minting and rewards line, and the own lines are the team
  (8%, locked 3 months) and the treasury (5% locked 3 months, 10% locked 6
  months), nothing at the token launch (section 12).

  Values are not set yet (the launch simulation, `sim/launch-2026-10-27/`,
  proposes them), so every value is a parameter with the hypotheses it needs:
  the allocation shares, schedule lengths, the reserve's daily budget, the bond
  floor, α and the daily fall limit, the pool fee, τ, δ.

  Amounts are natural numbers in a token's smallest unit (UNB's for the
  ledger, schedules, bond and rewards; USDC's for the pool's USDC side and the
  refund gate's fees). Shares are basis points and round down.

  What this file proves is the arithmetic and logic of the rules. It does not
  prove that raters behave, that estimates (the Dawid–Skene false-fail rate,
  the switch test's confidence bound, payment-graph links) are accurate, that
  the founder approves only good routes, or anything about the token's price
  (section 7 takes the pool's reserves at each burn as inputs).

  Check:  sh formal/run_mc.sh   (imports UnbEconomy; Lean 4 core only)
-/
import UnbEconomy

namespace UnbLaunch
open Unb

/-! ## Helpers -/

/-- Rounding down twice never gives more than rounding the sum once. -/
theorem div_add_div_le (a b d : Nat) : a / d + b / d ≤ (a + b) / d := by
  rcases Nat.eq_zero_or_pos d with hd | hd
  · subst hd; simp
  · rw [Nat.le_div_iff_mul_le hd, Nat.add_mul]
    have := Nat.div_mul_le_self a d
    have := Nat.div_mul_le_self b d
    omega

theorem mono_of_step (s : Nat → Nat) (h : ∀ i, s i ≤ s (i + 1)) :
    ∀ {i j : Nat}, i ≤ j → s i ≤ s j := by
  intro i j hij
  induction j with
  | zero => have : i = 0 := by omega
            subst this; exact Nat.le_refl _
  | succ j ih =>
    by_cases hj : i ≤ j
    · exact Nat.le_trans (ih hj) (h j)
    · have : i = j + 1 := by omega
      subst this; exact Nat.le_refl _

theorem nodup_filter {α : Type} (p : α → Bool) :
    ∀ l : List α, l.Nodup → (l.filter p).Nodup
  | [], _ => List.nodup_nil
  | a :: l, h => by
    rw [List.nodup_cons] at h
    rw [List.filter_cons]
    split
    · rw [List.nodup_cons]
      refine ⟨?_, nodup_filter p l h.2⟩
      intro hm; exact h.1 (List.mem_filter.mp hm).1
    · exact nodup_filter p l h.2

/-! ## 1. The supply ledger at launch (spec §48.1)

Accounts: the founder's free UNB and its bonded seats, the rewards
reserve (20% when written; 10% since spec §68), the treasury, the public pool's UNB, every other wallet (indexers,
builders and buyers, `indexers`), their bonds, and the burned. Operations:
the founder distributes to an indexer, the reserve pays a bounty reward, a
swap with the pool in either direction (a buy takes UNB out of the pool; a
sell, such as an indexer selling, puts it in), the burn (the fees' burn share
buys UNB from the pool and burns it; a fraud proof burns a bond), and bonds
locked and unlocked. Each moves UNB from one account to another, and only if
the source holds it; otherwise nothing happens. The USDC side of a swap is not
in this ledger (section 4 prices it). No operation releases the treasury: a
treasury release would be a third source of circulating UNB. -/

structure Supply where
  founder : Nat
  founderBonded : Nat
  reserve : Nat
  treasury : Nat
  pool : Nat
  indexers : Nat
  bonded : Nat
  burned : Nat
deriving Repr, DecidableEq

def Supply.total (s : Supply) : Nat :=
  s.founder + s.founderBonded + s.reserve + s.treasury + s.pool + s.indexers + s.bonded + s.burned

/-- Circulating: the pool's float, every other wallet's UNB and their bonds.
Not the founder's, the reserve's, the treasury's or the burned. -/
def Supply.circulating (s : Supply) : Nat := s.pool + s.indexers + s.bonded

/-- What the founder holds: free plus bonded in its own seats. -/
def Supply.founderHolds (s : Supply) : Nat := s.founder + s.founderBonded

inductive LOp
  | distribute (x : Nat)      -- founder → an indexer (§48.1)
  | reward (x : Nat)          -- reserve → a builder: a bounty reward (§48.1)
  | buy (x : Nat)             -- pool → a wallet
  | sell (x : Nat)            -- a wallet (an indexer selling) → pool
  | burnFee (x : Nat)         -- pool → burned: the burn share buys UNB and burns it
  | lock (x : Nat)            -- a wallet's bond
  | unlock (x : Nat)
  | forfeit (x : Nat)         -- a fraud proof burns a bond
  | founderLock (x : Nat)     -- the founder's own bonded seats
  | founderUnlock (x : Nat)
  | founderForfeit (x : Nat)
deriving Repr

def lstep (s : Supply) : LOp → Supply
  | .distribute x => if x ≤ s.founder then { s with founder := s.founder - x, indexers := s.indexers + x } else s
  | .reward x => if x ≤ s.reserve then { s with reserve := s.reserve - x, indexers := s.indexers + x } else s
  | .buy x => if x ≤ s.pool then { s with pool := s.pool - x, indexers := s.indexers + x } else s
  | .sell x => if x ≤ s.indexers then { s with indexers := s.indexers - x, pool := s.pool + x } else s
  | .burnFee x => if x ≤ s.pool then { s with pool := s.pool - x, burned := s.burned + x } else s
  | .lock x => if x ≤ s.indexers then { s with indexers := s.indexers - x, bonded := s.bonded + x } else s
  | .unlock x => if x ≤ s.bonded then { s with bonded := s.bonded - x, indexers := s.indexers + x } else s
  | .forfeit x => if x ≤ s.bonded then { s with bonded := s.bonded - x, burned := s.burned + x } else s
  | .founderLock x => if x ≤ s.founder then { s with founder := s.founder - x, founderBonded := s.founderBonded + x } else s
  | .founderUnlock x => if x ≤ s.founderBonded then { s with founderBonded := s.founderBonded - x, founder := s.founder + x } else s
  | .founderForfeit x => if x ≤ s.founderBonded then { s with founderBonded := s.founderBonded - x, burned := s.burned + x } else s

def lrun (s : Supply) (ops : List LOp) : Supply := ops.foldl lstep s

/-- What a step distributes into circulation: from the founder or the reserve. -/
def distributedBy (s : Supply) : LOp → Nat
  | .distribute x => if x ≤ s.founder then x else 0
  | .reward x => if x ≤ s.reserve then x else 0
  | _ => 0

/-- What a step pays out of the reserve. -/
def rewardBy (s : Supply) : LOp → Nat
  | .reward x => if x ≤ s.reserve then x else 0
  | _ => 0

def distributedTotal : Supply → List LOp → Nat
  | _, [] => 0
  | s, op :: ops => distributedBy s op + distributedTotal (lstep s op) ops

def rewardsPaid : Supply → List LOp → Nat
  | _, [] => 0
  | s, op :: ops => rewardBy s op + rewardsPaid (lstep s op) ops

/-- **No operation mints**: every step keeps total supply, burned included. -/
theorem lstep_total (s : Supply) (op : LOp) : (lstep s op).total = s.total := by
  cases op <;> simp only [lstep] <;> split <;> simp only [Supply.total] <;> omega

/-- Over any sequence of operations, total supply is constant. -/
theorem lrun_total (ops : List LOp) : ∀ s : Supply, (lrun s ops).total = s.total := by
  induction ops with
  | nil => intro s; rfl
  | cons op ops ih => intro s; simp only [lrun, List.foldl_cons] at *; rw [ih, lstep_total]

theorem lstep_burned (s : Supply) (op : LOp) : s.burned ≤ (lstep s op).burned := by
  cases op <;> simp only [lstep] <;> split <;> (try dsimp only) <;> omega

/-- **Burned only grows.** -/
theorem lrun_burned (ops : List LOp) : ∀ s : Supply, s.burned ≤ (lrun s ops).burned := by
  induction ops with
  | nil => intro s; exact Nat.le_refl _
  | cons op ops ih =>
    intro s; simp only [lrun, List.foldl_cons] at *
    exact Nat.le_trans (lstep_burned s op) (ih _)

theorem lstep_circulating (s : Supply) (op : LOp) :
    (lstep s op).circulating ≤ s.circulating + distributedBy s op := by
  cases op <;> simp only [lstep, distributedBy] <;> split <;>
    simp only [Supply.circulating] <;> omega

/-- **Circulating supply grows only by distribution from the founder or the
reserve**: after any sequence, it is at most what it was plus what the founder
and the reserve distributed. -/
theorem circulating_grows_only_by_distribution (ops : List LOp) :
    ∀ s : Supply, (lrun s ops).circulating ≤ s.circulating + distributedTotal s ops := by
  induction ops with
  | nil => intro s; simp [lrun, distributedTotal]
  | cons op ops ih =>
    intro s
    have h1 := lstep_circulating s op
    have h2 := ih (lstep s op)
    simp only [lrun, List.foldl_cons, distributedTotal] at *
    omega

/-- A sequence with no distribution and no reward never grows circulating
supply (swaps, bonds and burns only move or remove it). -/
theorem circulating_never_grows_without_distribution (ops : List LOp) (s : Supply)
    (h : distributedTotal s ops = 0) : (lrun s ops).circulating ≤ s.circulating := by
  have := circulating_grows_only_by_distribution ops s; omega

theorem lstep_reserve (s : Supply) (op : LOp) :
    (lstep s op).reserve + rewardBy s op = s.reserve := by
  cases op <;> simp only [lstep, rewardBy] <;> split <;> (try dsimp only) <;> omega

/-- Everything the reserve ever paid, plus what it still holds, is what it
started with: the reserve never receives. -/
theorem reserve_conserves (ops : List LOp) :
    ∀ s : Supply, rewardsPaid s ops + (lrun s ops).reserve = s.reserve := by
  induction ops with
  | nil => intro s; simp [rewardsPaid, lrun]
  | cons op ops ih =>
    intro s
    have h1 := lstep_reserve s op
    have h2 := ih (lstep s op)
    simp only [lrun, List.foldl_cons, rewardsPaid] at *
    omega

/-- **The reserve's cumulative outflow never exceeds its allocation**, for any
sequence of operations (and so for any schedule or daily budget run on it). -/
theorem reserve_outflow_le_initial (ops : List LOp) (s : Supply) :
    rewardsPaid s ops ≤ s.reserve := by
  have := reserve_conserves ops s; omega

theorem lstep_founder (s : Supply) (op : LOp) :
    (lstep s op).founderHolds ≤ s.founderHolds := by
  cases op <;> simp only [lstep] <;> split <;> simp only [Supply.founderHolds] <;> omega

/-- **The founder's holdings never grow**, under any sequence: no operation
pays the founder. -/
theorem founder_never_grows (ops : List LOp) :
    ∀ s : Supply, (lrun s ops).founderHolds ≤ s.founderHolds := by
  induction ops with
  | nil => intro s; exact Nat.le_refl _
  | cons op ops ih =>
    intro s; simp only [lrun, List.foldl_cons] at *
    exact Nat.le_trans (ih _) (lstep_founder s op)

/-- The founder's share of total supply, in basis points (rounded down). -/
def founderShareBps (s : Supply) : Nat := s.founderHolds * 10000 / s.total

/-- **The founder's share of supply never rises**, under any sequence (and so
under distribution-only sequences): total supply is constant and the
founder's holdings never grow. -/
theorem founder_share_nonincreasing (ops : List LOp) (s : Supply) :
    founderShareBps (lrun s ops) ≤ founderShareBps s := by
  unfold founderShareBps
  rw [lrun_total]
  exact Nat.div_le_div_right (Nat.mul_le_mul_right _ (founder_never_grows ops s))

/-- Distribution-only sequences: the founder's share of the *unburned* supply
never rises either (they burn nothing). -/
def distributionOnly : List LOp → Prop
  | [] => True
  | .distribute _ :: ops => distributionOnly ops
  | _ :: _ => False

theorem distribution_only_burns_nothing (ops : List LOp) (h : distributionOnly ops) :
    ∀ s : Supply, (lrun s ops).burned = s.burned := by
  induction ops with
  | nil => intro s; rfl
  | cons op ops ih =>
    intro s
    cases op with
    | distribute x =>
      simp only [lrun, List.foldl_cons] at *
      rw [ih h]; simp only [lstep]; split <;> rfl
    | _ => exact absurd h id

theorem founder_live_share_nonincreasing (ops : List LOp) (h : distributionOnly ops)
    (s : Supply) :
    (lrun s ops).founderHolds * 10000 / ((lrun s ops).total - (lrun s ops).burned)
      ≤ s.founderHolds * 10000 / (s.total - s.burned) := by
  rw [lrun_total, distribution_only_burns_nothing ops h]
  exact Nat.div_le_div_right (Nat.mul_le_mul_right _ (founder_never_grows ops s))

/-- But burns raise the founder's share of the unburned supply: here from
50.00% to 55.55% by burning 100 of 1,000 UNB from the pool. -/
theorem burn_raises_founder_live_share :
    let s : Supply := ⟨500, 0, 0, 0, 500, 0, 0, 0⟩
    let s' := lstep s (.burnFee 100)
    s.founderHolds * 10000 / (s.total - s.burned) = 5000 ∧
    s'.founderHolds * 10000 / (s'.total - s'.burned) = 5555 := by decide

/-- Distributing x > 0 lowers the founder's holdings by exactly x. -/
theorem distribute_lowers_founder (s : Supply) (x : Nat) (h : x ≤ s.founder) :
    (lstep s (.distribute x)).founderHolds + x = s.founderHolds := by
  simp only [lstep, h, ↓reduceIte, Supply.founderHolds]; omega

/-- The genesis allocation: founder, reserve and treasury shares in basis
points of the supply `S`, rounded down; the public pool takes the rest. -/
def genesis (S founderBps reserveBps treasuryBps : Nat) : Supply :=
  { founder := S * founderBps / 10000, founderBonded := 0,
    reserve := S * reserveBps / 10000, treasury := S * treasuryBps / 10000,
    pool := S - S * founderBps / 10000 - S * reserveBps / 10000 - S * treasuryBps / 10000,
    indexers := 0, bonded := 0, burned := 0 }

/-- With shares adding to at most 100%, genesis holds exactly the supply. -/
theorem genesis_total (S fb rb tb : Nat) (h : fb + rb + tb ≤ 10000) :
    (genesis S fb rb tb).total = S := by
  have h1 := div_add_div_le (S * fb) (S * rb) 10000
  have h2 := div_add_div_le (S * fb + S * rb) (S * tb) 10000
  have h3 : (S * fb + S * rb + S * tb) / 10000 ≤ S := by
    rw [← Nat.mul_add, ← Nat.mul_add]
    have : S * (fb + rb + tb) ≤ S * 10000 := Nat.mul_le_mul_left _ h
    have := Nat.div_le_div_right (c := 10000) this
    simpa using this
  simp only [genesis, Supply.total]; omega

/-- **The reserve pays at most its allocation**: from genesis, over any
sequence, rewards paid ≤ S · reserveBps / 10000; at 20%, at most S/5. -/
theorem reserve_outflow_le_allocation (S fb rb tb : Nat) (ops : List LOp) :
    rewardsPaid (genesis S fb rb tb) ops ≤ S * rb / 10000 :=
  reserve_outflow_le_initial ops _

theorem reserve_outflow_le_fifth (S fb tb : Nat) (ops : List LOp) :
    rewardsPaid (genesis S fb 2000 tb) ops ≤ S / 5 := by
  have := reserve_outflow_le_allocation S fb 2000 tb ops; omega

/-! ## 2. Distribution schedules (spec §48.1: the founder distributes to
indexers over time; the schedule comes from the launch simulation)

`released t` is how much of an allocation `A` has been released by month `t`.
Three parametric shapes: linear over `T` months; front-loaded (a share `s` of
`A` over the first `T1` months, the rest by `T`); and demand-matched, each
period releasing the period's demand, capped by a per-period budget and by
what is left. -/

/-- Linear over `T` months (all at once if `T = 0`). -/
def linearRelease (A T t : Nat) : Nat := if T ≤ t then A else A * t / T

theorem linear_le_alloc (A T t : Nat) : linearRelease A T t ≤ A := by
  unfold linearRelease; split
  · exact Nat.le_refl _
  · rename_i h
    have : A * t ≤ A * T := Nat.mul_le_mul_left _ (by omega)
    have := Nat.div_le_div_right (c := T) this
    rw [Nat.mul_div_cancel _ (by omega)] at this; exact this

theorem linear_mono (A T t t' : Nat) (h : t ≤ t') :
    linearRelease A T t ≤ linearRelease A T t' := by
  by_cases h1 : T ≤ t
  · have : T ≤ t' := by omega
    simp [linearRelease, h1, this]
  · by_cases h2 : T ≤ t'
    · have := linear_le_alloc A T t
      simp only [linearRelease, h2, ↓reduceIte]; exact this
    · simp only [linearRelease, h1, h2, ↓reduceIte]
      exact Nat.div_le_div_right (Nat.mul_le_mul_left _ h)

theorem linear_full_at_T (A T t : Nat) (h : T ≤ t) : linearRelease A T t = A := by
  simp [linearRelease, h]

theorem linear_zero_at_start (A T : Nat) (hT : 0 < T) : linearRelease A T 0 = 0 := by
  have : ¬ T ≤ 0 := by omega
  simp [linearRelease, this]

/-- Front-loaded: `a` over the first `T1` months, then the rest linearly until
`T`, all of it from `T` on. -/
def frontCore (A a T1 T t : Nat) : Nat :=
  if t < T1 then a * t / T1
  else if t < T then a + (A - a) * (t - T1) / (T - T1)
  else A

/-- The front-loaded schedule with the first phase's share `s` in basis points. -/
def frontRelease (A s T1 T t : Nat) : Nat := frontCore A (A * s / 10000) T1 T t

theorem front_first_le (a T1 t : Nat) (h : t < T1) : a * t / T1 ≤ a := by
  have : a * t ≤ a * T1 := Nat.mul_le_mul_left _ (by omega)
  have := Nat.div_le_div_right (c := T1) this
  rw [Nat.mul_div_cancel _ (by omega)] at this; exact this

theorem front_second_le (A a T1 T t : Nat) (ha : a ≤ A) (h1 : T1 ≤ t) (h : t < T) :
    a + (A - a) * (t - T1) / (T - T1) ≤ A := by
  have : (A - a) * (t - T1) ≤ (A - a) * (T - T1) := Nat.mul_le_mul_left _ (by omega)
  have := Nat.div_le_div_right (c := T - T1) this
  rw [Nat.mul_div_cancel _ (by omega)] at this; omega

theorem share_le (A s : Nat) (hs : s ≤ 10000) : A * s / 10000 ≤ A := by
  have : A * s ≤ A * 10000 := Nat.mul_le_mul_left _ hs
  have := Nat.div_le_div_right (c := 10000) this
  simpa using this

theorem frontCore_le (A a T1 T t : Nat) (ha : a ≤ A) : frontCore A a T1 T t ≤ A := by
  unfold frontCore
  split
  · rename_i h; exact Nat.le_trans (front_first_le _ _ _ h) ha
  · split
    · rename_i h1 h2; exact front_second_le A _ T1 T t ha (by omega) h2
    · exact Nat.le_refl _

theorem frontCore_mono (A a T1 T t t' : Nat) (ha : a ≤ A) (h : t ≤ t') :
    frontCore A a T1 T t ≤ frontCore A a T1 T t' := by
  have hle := frontCore_le A a T1 T t ha
  by_cases c1 : t < T1
  · have hf := front_first_le a T1 t c1
    by_cases c1' : t' < T1
    · simp only [frontCore, c1, c1', ↓reduceIte]
      exact Nat.div_le_div_right (Nat.mul_le_mul_left _ h)
    · simp only [frontCore, c1, c1', ↓reduceIte]
      have := Nat.zero_le ((A - a) * (t' - T1) / (T - T1))
      split <;> omega
  · have c1' : ¬ t' < T1 := by omega
    by_cases c2 : t < T
    · by_cases c2' : t' < T
      · simp only [frontCore, c1, c1', c2, c2', ↓reduceIte]
        have := Nat.div_le_div_right (c := T - T1)
          (Nat.mul_le_mul_left (A - a) (show t - T1 ≤ t' - T1 by omega))
        omega
      · simp only [frontCore, c1', c2', ↓reduceIte]; exact hle
    · have c2' : ¬ t' < T := by omega
      simp [frontCore, c1, c1', c2, c2']

theorem front_le_alloc (A s T1 T t : Nat) (hs : s ≤ 10000) : frontRelease A s T1 T t ≤ A :=
  frontCore_le A _ T1 T t (share_le A s hs)

theorem front_mono (A s T1 T t t' : Nat) (hs : s ≤ 10000) (h : t ≤ t') :
    frontRelease A s T1 T t ≤ frontRelease A s T1 T t' :=
  frontCore_mono A _ T1 T t t' (share_le A s hs) h

theorem front_full_at_T (A s T1 T t : Nat) (hT : T1 ≤ T) (h : T ≤ t) :
    frontRelease A s T1 T t = A := by
  have c1 : ¬ t < T1 := by omega
  have c2 : ¬ t < T := by omega
  simp [frontRelease, frontCore, c1, c2]

/-- At the end of the first phase, the front-loaded share is out. -/
theorem front_at_T1 (A s T1 T : Nat) (h : T1 < T) :
    frontRelease A s T1 T T1 = A * s / 10000 := by
  simp [frontRelease, frontCore, h]

/-- Demand-matched: each period releases min(demand, per-period cap, what is
left of the allocation). -/
def demandRelease (cap : Nat) : Nat → List Nat → List Nat
  | _, [] => []
  | left, d :: ds => min (min d cap) left :: demandRelease cap (left - min (min d cap) left) ds

/-- Released by period `t`: the first `t` periods' releases. -/
def demandReleased (A cap : Nat) (ds : List Nat) (t : Nat) : Nat :=
  ((demandRelease cap A ds).take t).sum

theorem take_sum_mono : ∀ (l : List Nat) (t t' : Nat), t ≤ t' →
    (l.take t).sum ≤ (l.take t').sum
  | [], _, _, _ => by simp
  | _ :: _, 0, _, _ => by simp
  | _ :: _, _ + 1, 0, h => by omega
  | x :: l, t + 1, t' + 1, h => by
    simp only [List.take_succ_cons, List.sum_cons]
    have := take_sum_mono l t t' (by omega); omega

theorem take_sum_le : ∀ (l : List Nat) (t : Nat), (l.take t).sum ≤ l.sum
  | [], _ => by simp
  | _ :: _, 0 => by simp
  | x :: l, t + 1 => by
    simp only [List.take_succ_cons, List.sum_cons]
    have := take_sum_le l t; omega

theorem demand_total_le (cap : Nat) (ds : List Nat) : ∀ A : Nat,
    (demandRelease cap A ds).sum ≤ A := by
  induction ds with
  | nil => intro A; simp [demandRelease]
  | cons d ds ih =>
    intro A
    have := ih (A - min (min d cap) A)
    simp only [demandRelease, List.sum_cons]; omega

theorem demand_mono (A cap : Nat) (ds : List Nat) (t t' : Nat) (h : t ≤ t') :
    demandReleased A cap ds t ≤ demandReleased A cap ds t' :=
  take_sum_mono _ t t' h

theorem demand_le_alloc (A cap : Nat) (ds : List Nat) (t : Nat) :
    demandReleased A cap ds t ≤ A :=
  Nat.le_trans (take_sum_le _ t) (demand_total_le cap ds A)

/-- Each period releases at most its demand and at most the cap. -/
theorem demand_period_le (cap : Nat) (ds : List Nat) : ∀ (A i : Nat) (d : Nat),
    (demandRelease cap A ds)[i]? = some d → d ≤ cap ∧ (∃ di, ds[i]? = some di ∧ d ≤ di) := by
  induction ds with
  | nil => intro A i d h; simp [demandRelease] at h
  | cons x ds ih =>
    intro A i d h
    cases i with
    | zero =>
      simp only [demandRelease, List.getElem?_cons_zero, Option.some.injEq] at h
      subst h; exact ⟨by omega, x, rfl, by omega⟩
    | succ i =>
      simp only [demandRelease, List.getElem?_cons_succ] at h
      have := ih _ i d h
      simpa using this

/-- With demand at least the cap every period, the closed form is
min(A, t · cap): the allocation is out by period ⌈A / cap⌉. -/
theorem demand_closed_form (cap : Nat) (ds : List Nat) (hd : ∀ d ∈ ds, cap ≤ d) :
    ∀ (A t : Nat), t ≤ ds.length → demandReleased A cap ds t = min A (t * cap) := by
  induction ds with
  | nil => intro A t ht; simp at ht; subst ht; simp [demandReleased, demandRelease]
  | cons x ds ih =>
    intro A t ht
    cases t with
    | zero => simp [demandReleased]
    | succ t =>
      have hx : cap ≤ x := hd x (List.mem_cons_self ..)
      have := ih (fun d hm => hd d (List.mem_cons_of_mem _ hm)) (A - min (min x cap) A) t
        (by simp at ht; omega)
      simp only [demandReleased, demandRelease, List.take_succ_cons, List.sum_cons] at this ⊢
      rw [this, Nat.succ_mul]
      omega

/-- The founder's schedule as ledger operations: month `i + 1` distributes
`s (i + 1) - s i`. -/
def scheduleOps (s : Nat → Nat) : Nat → List LOp
  | 0 => []
  | t + 1 => scheduleOps s t ++ [.distribute (s (t + 1) - s t)]

/-- **Running any monotone schedule through the ledger**, while what it has
released stays within the founder's free UNB, leaves the founder with exactly
its UNB less what the schedule released, and puts that much in circulation. -/
theorem schedule_run (s : Nat → Nat) (hm : ∀ i, s i ≤ s (i + 1)) (l : Supply) :
    ∀ t, s t - s 0 ≤ l.founder →
      (lrun l (scheduleOps s t)).founder = l.founder - (s t - s 0) ∧
      (lrun l (scheduleOps s t)).indexers = l.indexers + (s t - s 0) := by
  intro t
  induction t with
  | zero => intro _; simp [scheduleOps, lrun]
  | succ t ih =>
    intro hb
    have h0t := mono_of_step s hm (Nat.zero_le t)
    have hst := hm t
    obtain ⟨hf, hi⟩ := ih (by omega)
    simp only [scheduleOps, lrun, List.foldl_append, List.foldl_cons, List.foldl_nil] at *
    have hg : s (t + 1) - s t ≤ (List.foldl lstep l (scheduleOps s t)).founder := by omega
    simp only [lstep, hg, ↓reduceIte]
    omega

/-- The linear schedule, run from genesis for `T` months, distributes the whole
allocation `A` (when `A` is within the founder's genesis UNB). -/
theorem linear_schedule_distributes (A T : Nat) (l : Supply) (hA : A ≤ l.founder) (hT : 0 < T) :
    (lrun l (scheduleOps (linearRelease A T) T)).founder = l.founder - A := by
  have hm : ∀ i, linearRelease A T i ≤ linearRelease A T (i + 1) :=
    fun i => linear_mono A T i (i + 1) (by omega)
  have := (schedule_run (linearRelease A T) hm l T (by
    rw [linear_full_at_T A T T (Nat.le_refl _), linear_zero_at_start A T hT]; omega)).1
  rw [this, linear_full_at_T A T T (Nat.le_refl _), linear_zero_at_start A T hT]; rfl

/-! ## 3. The entry bond, priced in UNB by the join-rate rule (spec §33.2, §48.1;
whitepaper Annex A, A18; `bondAlphaBps`)

B_next = max(floor, B · (1 + α · (n + 10 f − J̄) / J̄)), with α in basis points
(proposed 1250, 0.125), n the joins and f the proven frauds of the epoch, J̄
the trailing mean (at least 20). Since §48 every amount is UNB, so no price
feed enters. In integers this is `Unb.bondNext floor α B (joinPressure n f) J̄`
(UnbEconomy §4), which rounds the change down.

- A join pays `joinPrice`: the formula at the joins so far, never below the
  epoch's opening price B (spec §33.2: "never less than the epoch's opening
  price").
- The epoch closes at `closePrice`: the formula, but never more than
  `fallBps` (proposed 1250, 12.5%) below B (§33.2: "a quiet epoch lowers the
  price by at most 12.5%"). -/

/-- J̄ is the trailing mean, at least `minJ` (proposed 20). -/
def jbarOf (minJ mean : Nat) : Nat := max minJ mean

def joinPrice (floor α B n f jbar : Nat) : Nat :=
  max B (bondNext floor α B (joinPressure n f) jbar)

def closePrice (floor α fallBps B n f jbar : Nat) : Nat :=
  max (bondNext floor α B (joinPressure n f) jbar) (B - B * fallBps / 10000)

/-- The rule is monotone in join pressure J. -/
theorem bondNext_mono (floor α B m J J' : Nat) (h : J ≤ J') :
    bondNext floor α B J m ≤ bondNext floor α B J' m := by
  unfold bondNext
  apply Nat.max_le.mpr
  refine ⟨Nat.le_max_left _ _, Nat.le_trans ?_ (Nat.le_max_right _ _)⟩
  by_cases c1 : m ≤ J
  · have c2 : m ≤ J' := by omega
    simp only [c1, c2, ↓reduceIte]
    have := Nat.div_le_div_right (c := 10000 * m)
      (Nat.mul_le_mul_left (B * α) (show J - m ≤ J' - m by omega))
    omega
  · simp only [c1, ↓reduceIte]
    by_cases c2 : m ≤ J'
    · simp only [c2, ↓reduceIte]
      have := Nat.zero_le (B * α * (J' - m) / (10000 * m))
      have := Nat.zero_le (B * α * (m - J) / (10000 * m)); omega
    · simp only [c2, ↓reduceIte]
      have := Nat.div_le_div_right (c := 10000 * m)
        (Nat.mul_le_mul_left (B * α) (show m - J' ≤ m - J by omega))
      omega

theorem joinPrice_ge_floor (floor α B n f jbar : Nat) : floor ≤ joinPrice floor α B n f jbar :=
  Nat.le_trans (bond_at_least_floor _ _ _ _ _) (Nat.le_max_right _ _)

theorem joinPrice_ge_open (floor α B n f jbar : Nat) : B ≤ joinPrice floor α B n f jbar :=
  Nat.le_max_left _ _

/-- More joins in the epoch never lower the price a join pays: each join pays
the price the wave has already pushed up. -/
theorem joinPrice_mono_joins (floor α B n n' f jbar : Nat) (h : n ≤ n') :
    joinPrice floor α B n f jbar ≤ joinPrice floor α B n' f jbar := by
  unfold joinPrice
  have := bondNext_mono floor α B jbar (joinPressure n f) (joinPressure n' f)
    (by unfold joinPressure; omega)
  omega

theorem joinPrice_mono_frauds (floor α B n f f' jbar : Nat) (h : f ≤ f') :
    joinPrice floor α B n f jbar ≤ joinPrice floor α B n f' jbar := by
  unfold joinPrice
  have := bondNext_mono floor α B jbar _ _ (fraud_raises_pressure n f f' h)
  omega

theorem closePrice_ge_floor (floor α fall B n f jbar : Nat) :
    floor ≤ closePrice floor α fall B n f jbar :=
  Nat.le_trans (bond_at_least_floor _ _ _ _ _) (Nat.le_max_left _ _)

theorem closePrice_mono_joins (floor α fall B n n' f jbar : Nat) (h : n ≤ n') :
    closePrice floor α fall B n f jbar ≤ closePrice floor α fall B n' f jbar := by
  unfold closePrice
  have := bondNext_mono floor α B jbar (joinPressure n f) (joinPressure n' f)
    (by unfold joinPressure; omega)
  omega

theorem closePrice_mono_frauds (floor α fall B n f f' jbar : Nat) (h : f ≤ f') :
    closePrice floor α fall B n f jbar ≤ closePrice floor α fall B n f' jbar := by
  unfold closePrice
  have := bondNext_mono floor α B jbar _ _ (fraud_raises_pressure n f f' h)
  omega

/-- **The day-to-day fall is at most `fallBps`**: 10000 · close ≥ (10000 −
fallBps) · B. At 1250, the close is at least 87.5% of the opening price. -/
theorem closePrice_fall_le (floor α fall B n f jbar : Nat) (hf : fall ≤ 10000) :
    (10000 - fall) * B ≤ 10000 * closePrice floor α fall B n f jbar := by
  have h1 : B - B * fall / 10000 ≤ closePrice floor α fall B n f jbar := Nat.le_max_right _ _
  have h2 : B * fall / 10000 * 10000 ≤ B * fall := Nat.div_mul_le_self _ _
  have h3 : B * fall / 10000 ≤ B := by
    have := Nat.div_le_div_right (c := 10000) (Nat.mul_le_mul_left B hf)
    simpa using this
  rw [Nat.sub_mul, Nat.mul_comm fall B]
  omega

/-- The formula alone already falls at most α: the drop is
⌊B·α·(J̄ − J)/(10000·J̄)⌋ ≤ ⌊B·α/10000⌋. -/
theorem bondNext_fall_le_alpha (floor α B J m : Nat) :
    B - B * α / 10000 ≤ bondNext floor α B J m := by
  unfold bondNext
  refine Nat.le_trans ?_ (Nat.le_max_right _ _)
  split
  · have := Nat.zero_le (B * α * (J - m) / (10000 * m)); omega
  · rename_i h
    have hm : 0 < m := by omega
    have : B * α * (m - J) / (10000 * m) ≤ B * α / 10000 := by
      have h1 := Nat.div_le_div_right (c := 10000 * m)
        (Nat.mul_le_mul_left (B * α) (show m - J ≤ m by omega))
      rw [Nat.mul_div_mul_right _ _ hm] at h1
      exact h1
    omega

/-- **With α ≤ the fall limit (Annex A: both 12.5%), the clamp never binds**:
the close is exactly the whitepaper's formula. -/
theorem closePrice_eq_formula (floor α fall B n f jbar : Nat) (h : α ≤ fall) :
    closePrice floor α fall B n f jbar = bondNext floor α B (joinPressure n f) jbar := by
  unfold closePrice
  have h1 := bondNext_fall_le_alpha floor α B (joinPressure n f) jbar
  have h2 : B * α / 10000 ≤ B * fall / 10000 :=
    Nat.div_le_div_right (Nat.mul_le_mul_left B h)
  omega

/-- Proposed values, B = 10,000 units at J̄ = 20: a day with no joins closes at
8,750 (−12.5%); 20 joins and 3 proven frauds (J = 50) close at 11,875
(+18.75%, spec §33.3's "$10 to about $11.88"). -/
example : closePrice 2000 1250 1250 10000 0 0 20 = 8750 := by decide
example : closePrice 2000 1250 1250 10000 20 3 20 = 11875 := by decide

/-! ## 4. The pool's buy cost: a thin float keeps attacks expensive (spec §48.2;
Adams 2020)

A constant-product pool holds `x` UNB and `y` USDC (smallest units) and keeps
a fee of `f` basis points of what is paid in. Buying `d < x` UNB for `i` USDC
is accepted when the product check passes (Uniswap v2's form):
(x − d) · (10000 · (y + i) − f · i) ≥ 10000 · x · y. The contract's quote is
`getAmountIn`, rounded down plus one. Before the fee, the exact cost is
y · d / (x − d); it grows faster than d, so buying k bonds at once costs at
least k times one bond, less rounding. These are statements about the pool's
arithmetic; what UNB a pool holds at launch, and whether others sell into it
while an attacker buys, are inputs, not proved. -/

def kCheck (f x y d i : Nat) : Bool :=
  decide (d < x) && decide (10000 * x * y ≤ (x - d) * (10000 * (y + i) - f * i))

/-- The contract's quote: ⌊10000 · y · d / ((x − d) · (10000 − f))⌋ + 1. -/
def buyQuot (f x y d : Nat) : Nat := 10000 * y * d / ((x - d) * (10000 - f))
def buyCost (f x y d : Nat) : Nat := buyQuot f x y d + 1

/-- The product check is the bound itself: with d < x, a payment `i` is accepted
iff 10000 · y · d ≤ (x − d) · (10000 − f) · i. -/
theorem kCheck_iff (f x y d i : Nat) (hf : f ≤ 10000) (hd : d < x) :
    kCheck f x y d i = true ↔ 10000 * y * d ≤ (x - d) * (10000 - f) * i := by
  obtain ⟨u, rfl⟩ : ∃ u, x = u + d := ⟨x - d, by omega⟩
  have hu : u + d - d = u := by omega
  have e1 : 10000 * (y + i) - f * i = 10000 * y + (10000 - f) * i := by
    have : f * i ≤ 10000 * i := Nat.mul_le_mul_right _ hf
    rw [Nat.sub_mul]; omega
  have e2 : u * (10000 * y + (10000 - f) * i) = 10000 * u * y + u * (10000 - f) * i := by
    rw [Nat.mul_add, Nat.mul_assoc u (10000 - f) i]; grind
  have e3 : 10000 * (u + d) * y = 10000 * u * y + 10000 * y * d := by grind
  simp only [kCheck, hd, decide_true, Bool.true_and, decide_eq_true_eq, hu, e1, e2, e3]
  omega

/-- **Any payment the pool accepts covers the bound**, whatever the rounding:
i · (x − d) · (10000 − f) ≥ 10000 · y · d, i.e. i ≥ y·d/(x − d) grossed up by
the fee. -/
theorem accepted_ge_bound (f x y d i : Nat) (hf : f ≤ 10000) (h : kCheck f x y d i = true) :
    10000 * y * d ≤ (x - d) * (10000 - f) * i := by
  have hd : d < x := by simp [kCheck] at h; exact h.1
  exact (kCheck_iff f x y d i hf hd).mp h

theorem buyCost_gt_bound (f x y d : Nat) (hf : f < 10000) (hd : d < x) :
    10000 * y * d < (x - d) * (10000 - f) * buyCost f x y d := by
  have hp : 0 < (x - d) * (10000 - f) := Nat.mul_pos (by omega) (by omega)
  exact Nat.lt_mul_div_succ _ hp

/-- **The contract's quote is accepted** by its own check. -/
theorem buyCost_accepted (f x y d : Nat) (hf : f < 10000) (hd : d < x) :
    kCheck f x y d (buyCost f x y d) = true :=
  (kCheck_iff f x y d _ (by omega) hd).mpr (Nat.le_of_lt (buyCost_gt_bound f x y d hf hd))

/-- **The quote is at least the fee-free bound** y · d / (x − d): y · d < cost · (x − d). -/
theorem buyCost_ge_nofee_bound (f x y d : Nat) (hf : f < 10000) (hd : d < x) :
    y * d < buyCost f x y d * (x - d) := by
  have h1 := buyCost_gt_bound f x y d hf hd
  have h2 : (x - d) * (10000 - f) * buyCost f x y d ≤ (x - d) * 10000 * buyCost f x y d :=
    Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (by omega))
  have e1 : 10000 * y * d = 10000 * (y * d) := by grind
  have e2 : (x - d) * 10000 * buyCost f x y d = 10000 * (buyCost f x y d * (x - d)) := by grind
  rw [e1] at h1; rw [e2] at h2
  exact Nat.lt_of_mul_lt_mul_left (Nat.lt_of_lt_of_le h1 h2)

/-- The quote overpays the least accepted payment by at most one unit. -/
theorem buyCost_tight (f x y d i : Nat) (hf : f < 10000) (hd : d < x)
    (h : kCheck f x y d i = true) : buyCost f x y d ≤ i + 1 := by
  have hb := accepted_ge_bound f x y d i (by omega) h
  have hp : 0 < (x - d) * (10000 - f) := Nat.mul_pos (by omega) (by omega)
  have : buyQuot f x y d ≤ i := by
    unfold buyQuot
    rw [Nat.div_le_iff_le_mul_add_pred hp]
    have : (x - d) * (10000 - f) * i = i * ((x - d) * (10000 - f)) := Nat.mul_comm _ _
    omega
  unfold buyCost; omega

/-- **The cost is superadditive** (the rounded-down part): buying a + b at once
costs at least buying a and b each at the starting price. -/
theorem buyQuot_superadditive (f x y a b : Nat) (hf : f < 10000) (h : a + b < x) :
    buyQuot f x y a + buyQuot f x y b ≤ buyQuot f x y (a + b) := by
  unfold buyQuot
  have hD : 0 < (x - (a + b)) * (10000 - f) := Nat.mul_pos (by omega) (by omega)
  have ha : 10000 * y * a / ((x - a) * (10000 - f)) ≤ 10000 * y * a / ((x - (a + b)) * (10000 - f)) :=
    Nat.div_le_div_left (Nat.mul_le_mul_right _ (by omega)) hD
  have hb : 10000 * y * b / ((x - b) * (10000 - f)) ≤ 10000 * y * b / ((x - (a + b)) * (10000 - f)) :=
    Nat.div_le_div_left (Nat.mul_le_mul_right _ (by omega)) hD
  have hs := div_add_div_le (10000 * y * a) (10000 * y * b) ((x - (a + b)) * (10000 - f))
  rw [← Nat.mul_add] at hs
  omega

/-- **Buying twice as much costs at least twice as much**, less one unit of
rounding (each quote adds one). -/
theorem buyCost_double (f x y d : Nat) (hf : f < 10000) (h : 2 * d < x) :
    2 * buyCost f x y d ≤ buyCost f x y (2 * d) + 1 := by
  have := buyQuot_superadditive f x y d d hf (by omega)
  rw [show d + d = 2 * d by omega] at this
  unfold buyCost; omega

theorem buyQuot_mul (f x y N : Nat) (hf : f < 10000) :
    ∀ k, k * N < x → k * buyQuot f x y N ≤ buyQuot f x y (k * N) := by
  intro k
  induction k with
  | zero => intro _; simp
  | succ k ih =>
    intro h
    have hk : k * N < x := Nat.lt_of_le_of_lt (Nat.mul_le_mul_right _ (by omega)) h
    have := buyQuot_superadditive f x y (k * N) N hf (by rw [Nat.succ_mul] at h; exact h)
    rw [Nat.succ_mul, Nat.succ_mul]
    have := ih hk
    omega

/-- **Sybil bonds bought in one go.** k bonds of N UNB each, bought at once,
cost more than y · kN / (x − kN) before the fee, and at least k times one bond's
quote, less k − 1 units of rounding. -/
theorem sybil_bonds_cost (f x y N k : Nat) (hf : f < 10000) (h : k * N < x) :
    y * (k * N) < buyCost f x y (k * N) * (x - k * N) ∧
    k * buyCost f x y N ≤ buyCost f x y (k * N) + (k - 1) := by
  refine ⟨buyCost_ge_nofee_bound f x y (k * N) hf h, ?_⟩
  have := buyQuot_mul f x y N hf k h
  unfold buyCost
  rw [Nat.mul_add]
  cases k with
  | zero => simp
  | succ k => omega

/-- A pool's reserves. -/
structure Pool where
  x : Nat
  y : Nat
deriving Repr

/-- A sequence of buys (UNB out, USDC in), each passing the product check
against the pool as the previous buys left it. -/
def acceptedSeq (f : Nat) : Pool → List (Nat × Nat) → Prop
  | _, [] => True
  | p, (d, i) :: rest => kCheck f p.x p.y d i = true ∧ acceptedSeq f ⟨p.x - d, p.y + i⟩ rest

def afterBuys : Pool → List (Nat × Nat) → Pool
  | p, [] => p
  | p, (d, i) :: rest => afterBuys ⟨p.x - d, p.y + i⟩ rest

theorem kCheck_product (f x y d i : Nat) (h : kCheck f x y d i = true) :
    x * y ≤ (x - d) * (y + i) := by
  simp only [kCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  have h1 : (x - d) * (10000 * (y + i) - f * i) ≤ (x - d) * (10000 * (y + i)) :=
    Nat.mul_le_mul_left _ (Nat.sub_le _ _)
  have e1 : 10000 * x * y = 10000 * (x * y) := by grind
  have e2 : (x - d) * (10000 * (y + i)) = 10000 * ((x - d) * (y + i)) := by grind
  rw [e1] at h; rw [e2] at h1
  exact Nat.le_of_mul_le_mul_left (Nat.le_trans h.2 h1) (by omega)

theorem afterBuys_spec (f : Nat) : ∀ (buys : List (Nat × Nat)) (p : Pool), acceptedSeq f p buys →
    p.x * p.y ≤ (afterBuys p buys).x * (afterBuys p buys).y ∧
    (buys.map Prod.fst).sum ≤ p.x ∧
    (afterBuys p buys).x = p.x - (buys.map Prod.fst).sum ∧
    (afterBuys p buys).y = p.y + (buys.map Prod.snd).sum := by
  intro buys
  induction buys with
  | nil => intro p _; simp [afterBuys]
  | cons b rest ih =>
    intro p h
    obtain ⟨d, i⟩ := b
    obtain ⟨hk, hr⟩ := h
    have hd : d < p.x := by simp [kCheck] at hk; exact hk.1
    obtain ⟨h1, h2, h3, h4⟩ := ih _ hr
    have hp := kCheck_product f p.x p.y d i hk
    simp only [afterBuys, List.map_cons, List.sum_cons] at *
    refine ⟨Nat.le_trans hp h1, by omega, by omega, by omega⟩

/-- **Splitting a buy doesn't escape the bound.** However an attacker splits
its purchase into accepted buys from the same pool (no one else trading in
between), the total paid P for the total bought D satisfies y · D ≤ (x − D) · P:
the fee-free bound for buying D at once. -/
theorem split_buys_cost (f : Nat) (p : Pool) (buys : List (Nat × Nat)) (h : acceptedSeq f p buys) :
    p.y * (buys.map Prod.fst).sum ≤ (p.x - (buys.map Prod.fst).sum) * (buys.map Prod.snd).sum := by
  obtain ⟨h1, h2, h3, h4⟩ := afterBuys_spec f buys p h
  rw [h3, h4] at h1
  generalize (buys.map Prod.fst).sum = D at *
  generalize (buys.map Prod.snd).sum = P at *
  have hx : p.x = (p.x - D) + D := by omega
  generalize hu : p.x - D = u at h1 hx ⊢
  have e1 : p.x * p.y = u * p.y + p.y * D := by rw [hx]; grind
  have e2 : u * (p.y + P) = u * p.y + u * P := Nat.mul_add _ _ _
  omega

/-- Example: a pool of 100M UNB against $100k; a $10 bond is 10,000 UNB. One
bond costs $10.01 (with the 4% fee, $10.42); 1,000 bonds at once (10M UNB,
10% of the pool) cost $11,111.12 before the fee ($11,574.08 with it), against
$10,010.00 for 1,000 times one bond's price. (Units: UNB in whole tokens, USDC in cents.) -/
example : buyCost 0 100000000 10000000 10000 = 1001 := by decide
example : buyCost 400 100000000 10000000 10000 = 1042 := by decide
example : buyCost 400 100000000 10000000 10000000 = 1157408 := by decide
example : buyCost 0 100000000 10000000 10000000 = 1111112 := by decide

/-! ## 5. Reserve bounty rewards (spec §48.1: the 20% reserve pays bounty rewards)

Buyer-funded bounties with a reserve match are covered by UnbEconomy §11:
measured on the UNB the bounty bought, a match of at most 5% never lets any
self-funder profit (`Unb.bounty_bought_match_never_profits`), and a
self-funding builder loses at least the pool fee
(`Unb.bounty_self_funding_loses`).

Reserve-directed bounties (§48.2: founder-directed, paid on pass with the
founder as trusted evaluator): the reserve is the funder, so no builder pays
itself. Each bounty is posted on-chain with a reward in UNB and, once a route
is accepted, the winner (the earliest listing root, §42.1). A claim names a
bounty id; it is paid, the posted reward to the posted winner, only if the
bounty was accepted, not paid before, its winner is not the funder's wallet,
and the reward fits the day's budget and the reserve. The contract can refuse
only the funder's own wallet; wallets linked to it are not detected here, and
whether accepted routes are any good is the evaluator's judgment (§48.3). -/

structure Posted where
  reward : Nat
  accepted : Bool
  winner : Nat
deriving Repr

structure RState where
  reserve : Nat
  dayLeft : Nat
  spent : List Nat
deriving Repr

def rPay (post : Nat → Posted) (funder : Nat) (st : RState) (id : Nat) : RState :=
  if (post id).accepted = true ∧ id ∉ st.spent ∧ (post id).winner ≠ funder ∧
      (post id).reward ≤ st.dayLeft ∧ (post id).reward ≤ st.reserve then
    { reserve := st.reserve - (post id).reward, dayLeft := st.dayLeft - (post id).reward,
      spent := id :: st.spent }
  else st

/-- One day: the budget resets, then the day's claims, in any order and with
repeats. -/
def rDay (post : Nat → Posted) (funder budget : Nat) (st : RState) (ids : List Nat) : RState :=
  ids.foldl (rPay post funder) { st with dayLeft := budget }

def rRun (post : Nat → Posted) (funder budget : Nat) (st : RState) (days : List (List Nat)) : RState :=
  days.foldl (rDay post funder budget) st

/-- Total paid on a list of bounty ids. -/
def paidOn (post : Nat → Posted) (ids : List Nat) : Nat := (ids.map fun i => (post i).reward).sum

/-- What builder `w` has been paid. -/
def takeOf (post : Nat → Posted) (w : Nat) (ids : List Nat) : Nat :=
  paidOn post (ids.filter fun i => (post i).winner = w)

/-- The invariant: each paid id once, each accepted and won by someone other
than the funder. -/
def RInv (post : Nat → Posted) (funder : Nat) (st : RState) : Prop :=
  st.spent.Nodup ∧ ∀ i ∈ st.spent, (post i).accepted = true ∧ (post i).winner ≠ funder

theorem rPay_spec (post : Nat → Posted) (funder : Nat) (st : RState) (id : Nat) :
    (rPay post funder st id).reserve + paidOn post (rPay post funder st id).spent
        = st.reserve + paidOn post st.spent ∧
    (rPay post funder st id).dayLeft + paidOn post (rPay post funder st id).spent
        = st.dayLeft + paidOn post st.spent ∧
    (RInv post funder st → RInv post funder (rPay post funder st id)) := by
  unfold rPay
  split
  · rename_i h
    obtain ⟨ha, hn, hw, hd, hr⟩ := h
    simp only [paidOn, List.map_cons, List.sum_cons]
    refine ⟨by omega, by omega, ?_⟩
    intro ⟨hnd, hall⟩
    refine ⟨List.nodup_cons.mpr ⟨hn, hnd⟩, ?_⟩
    intro i hi
    rcases List.mem_cons.mp hi with rfl | hi
    · exact ⟨ha, hw⟩
    · exact hall i hi
  · exact ⟨rfl, rfl, fun h => h⟩

theorem rFold_spec (post : Nat → Posted) (funder : Nat) (ids : List Nat) : ∀ st : RState,
    (ids.foldl (rPay post funder) st).reserve + paidOn post (ids.foldl (rPay post funder) st).spent
        = st.reserve + paidOn post st.spent ∧
    (ids.foldl (rPay post funder) st).dayLeft + paidOn post (ids.foldl (rPay post funder) st).spent
        = st.dayLeft + paidOn post st.spent ∧
    (RInv post funder st → RInv post funder (ids.foldl (rPay post funder) st)) := by
  induction ids with
  | nil => intro st; exact ⟨rfl, rfl, id⟩
  | cons i is ih =>
    intro st
    obtain ⟨a1, a2, a3⟩ := rPay_spec post funder st i
    obtain ⟨b1, b2, b3⟩ := ih (rPay post funder st i)
    simp only [List.foldl_cons]
    exact ⟨by omega, by omega, fun h => b3 (a3 h)⟩

/-- **A day's reserve rewards never exceed the daily budget.** -/
theorem reserve_day_le_budget (post : Nat → Posted) (funder budget : Nat) (st : RState)
    (ids : List Nat) :
    paidOn post (rDay post funder budget st ids).spent ≤ paidOn post st.spent + budget := by
  have := (rFold_spec post funder ids { st with dayLeft := budget }).2.1
  simp only [rDay] at *; omega

theorem rRun_spec (post : Nat → Posted) (funder budget : Nat) (days : List (List Nat)) :
    ∀ st : RState,
    (rRun post funder budget st days).reserve + paidOn post (rRun post funder budget st days).spent
        = st.reserve + paidOn post st.spent ∧
    (RInv post funder st → RInv post funder (rRun post funder budget st days)) := by
  induction days with
  | nil => intro st; exact ⟨rfl, id⟩
  | cons d ds ih =>
    intro st
    obtain ⟨a1, -, a3⟩ := rFold_spec post funder d { st with dayLeft := budget }
    obtain ⟨b1, b3⟩ := ih (rDay post funder budget st d)
    simp only [rRun, List.foldl_cons, rDay] at *
    exact ⟨by omega, fun h => b3 (a3 h)⟩

/-- **Reserve rewards never exceed the reserve** (an `issue_le_budget`-style
bound): from a fresh state, everything paid over any days and any claims is at
most the reserve it started with. -/
theorem reserve_rewards_le_reserve (post : Nat → Posted) (funder budget R : Nat)
    (days : List (List Nat)) :
    paidOn post (rRun post funder budget ⟨R, 0, []⟩ days).spent ≤ R := by
  have := (rRun_spec post funder budget days ⟨R, 0, []⟩).1
  simp only [paidOn, List.map_nil, List.sum_nil] at *; omega

/-- **A builder that isn't the funder gets at most the posted reward per
accepted route.** What builder `w` is paid is the posted rewards of a list of
distinct bounty ids, each accepted and won by `w`: one reward per route,
never more. -/
theorem builder_take_once_per_route (post : Nat → Posted) (funder budget R w : Nat)
    (days : List (List Nat)) :
    ∃ ids : List Nat, ids.Nodup ∧ (∀ i ∈ ids, (post i).accepted = true ∧ (post i).winner = w) ∧
      takeOf post w (rRun post funder budget ⟨R, 0, []⟩ days).spent = paidOn post ids := by
  have hinv := (rRun_spec post funder budget days ⟨R, 0, []⟩).2 ⟨List.nodup_nil, by simp⟩
  refine ⟨_, nodup_filter _ _ hinv.1, ?_, rfl⟩
  intro i hi
  rw [List.mem_filter] at hi
  exact ⟨(hinv.2 i hi.1).1, by simpa using hi.2⟩

/-- **The funder's own wallet is never paid** a reserve reward. -/
theorem funder_never_paid (post : Nat → Posted) (funder budget R : Nat) (days : List (List Nat)) :
    takeOf post funder (rRun post funder budget ⟨R, 0, []⟩ days).spent = 0 := by
  have hinv := (rRun_spec post funder budget days ⟨R, 0, []⟩).2 ⟨List.nodup_nil, by simp⟩
  have : ((rRun post funder budget ⟨R, 0, []⟩ days).spent.filter
      fun i => (post i).winner = funder) = [] := by
    rw [List.filter_eq_nil_iff]
    intro i hi
    simpa using (hinv.2 i hi).2
  simp [takeOf, this, paidOn]

/-! ## 6. The C16 rules that are exact statements (spec §47.1)

These prove the rules' arithmetic and logic: what a rule decides given its
inputs. They do not prove that raters report honestly, that the Dawid–Skene
estimate or the switch test's confidence bound is accurate, that payment-graph
links are found, or that canaries go unnoticed. -/

/-! ### 6.1 Commit-reveal (§47.1 item 1)

A payer commits H(report) while the epoch is open and reveals after it closes.
H is abstract; the only property used is that it is injective (no two reports
share a commitment). Whether H hides the report is not modelled. -/

/-- Commit while the epoch is open; a slot already committed keeps its first
commitment. -/
def commitR {α : Type} (H : α → Nat) (isOpen : Bool) (slot : Option Nat) (r : α) : Option Nat :=
  if isOpen then (match slot with | none => some (H r) | some c => some c) else slot

/-- A reveal is accepted only after the epoch closes and only if it matches. -/
def revealOK {α : Type} (H : α → Nat) (closed : Bool) (slot : Option Nat) (r : α) : Bool :=
  closed && slot == some (H r)

/-- **A reveal that doesn't match its commitment is rejected.** -/
theorem reveal_mismatch_rejected {α : Type} (H : α → Nat) (hinj : ∀ a b, H a = H b → a = b)
    (r0 r : α) (hne : r ≠ r0) (closed : Bool) :
    revealOK H closed (some (H r0)) r = false := by
  simp only [revealOK]
  cases closed
  · rfl
  · simp only [Bool.true_and]
    apply beq_false_of_ne
    intro h
    exact hne (hinj _ _ (Option.some.inj h).symm)

/-- Nothing is revealed while the epoch is open, so nobody can copy a visible
consensus. -/
theorem no_reveal_while_open {α : Type} (H : α → Nat) (slot : Option Nat) (r : α) :
    revealOK H false slot r = false := rfl

/-- **A report can't be changed after commit**: whatever is committed later, in
any order, the slot keeps the first commitment, and the only report accepted at
reveal is the first one committed. -/
theorem commit_fixed {α : Type} (H : α → Nat) (opens : List Bool) (rs : List α) (r0 : α) :
    (List.zip opens rs).foldl (fun s p => commitR H p.1 s p.2) (some (H r0)) = some (H r0) := by
  induction (List.zip opens rs) with
  | nil => rfl
  | cons p ps ih =>
    simp only [List.foldl_cons]
    have : commitR H p.1 (some (H r0)) p.2 = some (H r0) := by
      simp only [commitR]; split <;> rfl
    rw [this]; exact ih

theorem only_first_report_revealed {α : Type} (H : α → Nat) (hinj : ∀ a b, H a = H b → a = b)
    (opens : List Bool) (rs : List α) (r0 r : α)
    (h : revealOK H true ((List.zip opens rs).foldl (fun s p => commitR H p.1 s p.2)
      (commitR H true none r0)) r = true) : r = r0 := by
  have : commitR H true none r0 = some (H r0) := rfl
  rw [this, commit_fixed] at h
  by_cases hne : r = r0
  · exact hne
  · rw [reveal_mismatch_rejected H hinj r0 r hne] at h
    exact Bool.noConfusion h

/-! ### 6.2 Ranking: the incumbent prior and the switch rule (§47.1 item 7)

A challenger takes the default pick only if its lower confidence bound on the
pass rate, `lcb passes uses` (in basis points; the one-sided sequential test at
95%, abstract), exceeds the incumbent's rate plus δ (proposed 200, 0.02).
Evidence counts only from uses that `count`: payers not linked to the
challenger's contributor within two hops, or only exploration picks if link
recall is below about 0.5. Which uses count is an input. -/

/-- A use of the challenger: whether its evidence counts, and whether it passed. -/
structure Use where
  counts : Bool
  passed : Bool
deriving Repr, DecidableEq

def countedPasses (us : List Use) : Nat := (us.filter fun u => u.counts && u.passed).length
def countedUses (us : List Use) : Nat := (us.filter fun u => u.counts).length

def switches (lcb : Nat → Nat → Nat) (incRate δ : Nat) (us : List Use) : Bool :=
  decide (incRate + δ < lcb (countedPasses us) (countedUses us))

/-- The default pick between the earlier listing and a later challenger. -/
def defaultPick (lcb : Nat → Nat → Nat) (incRate δ earlier later : Nat) (us : List Use) : Nat :=
  if switches lcb incRate δ us then later else earlier

theorem counted_of_filter (us us' : List Use)
    (h : us.filter (·.counts) = us'.filter (·.counts)) :
    countedPasses us = countedPasses us' ∧ countedUses us = countedUses us' := by
  have e : ∀ l : List Use, l.filter (fun u => u.counts && u.passed)
      = (l.filter (·.counts)).filter (·.passed) := by
    intro l; rw [List.filter_filter]; congr; funext u; exact Bool.and_comm _ _
  unfold countedPasses countedUses
  rw [e us, e us', h]; exact ⟨rfl, rfl⟩

/-- **Uses whose evidence doesn't count never change the decision**: adding
any number of uses from linked payers (passed or not), anywhere in the
record, leaves the switch decision as it was. -/
theorem uncounted_uses_change_nothing (lcb : Nat → Nat → Nat) (incRate δ : Nat)
    (us extra : List Use) (h : ∀ u ∈ extra, u.counts = false) :
    switches lcb incRate δ (us ++ extra) = switches lcb incRate δ us ∧
    switches lcb incRate δ (extra ++ us) = switches lcb incRate δ us := by
  have hn : extra.filter (·.counts) = [] := by
    rw [List.filter_eq_nil_iff]; intro u hu; simp [h u hu]
  have h1 := counted_of_filter (us ++ extra) us (by rw [List.filter_append, hn, List.append_nil])
  have h2 := counted_of_filter (extra ++ us) us (by rw [List.filter_append, hn, List.nil_append])
  unfold switches
  rw [h1.1, h1.2, h2.1, h2.2]; exact ⟨rfl, rfl⟩

theorem countedPasses_le (us : List Use) : countedPasses us ≤ countedUses us := by
  unfold countedPasses countedUses
  induction us with
  | nil => simp
  | cons u us ih =>
    simp only [List.filter_cons]
    cases u.counts <;> cases u.passed <;> simp <;> omega

theorem counted_append_passes (us : List Use) (k : Nat) :
    countedPasses (us ++ List.replicate k ⟨true, true⟩) = countedPasses us + k ∧
    countedUses (us ++ List.replicate k ⟨true, true⟩) = countedUses us + k := by
  unfold countedPasses countedUses
  simp [List.filter_append]

/-- **Adding passes to the challenger never makes it lose the switch**, for any
bound that more passing uses never lower. -/
theorem passes_never_lose_switch (lcb : Nat → Nat → Nat)
    (hmono : ∀ p u k, p ≤ u → lcb p u ≤ lcb (p + k) (u + k))
    (incRate δ : Nat) (us : List Use) (k : Nat)
    (h : switches lcb incRate δ us = true) :
    switches lcb incRate δ (us ++ List.replicate k ⟨true, true⟩) = true := by
  unfold switches at *
  rw [(counted_append_passes us k).1, (counted_append_passes us k).2]
  have := hmono _ _ k (countedPasses_le us)
  simp only [decide_eq_true_eq] at *
  omega

/-- **Ties go to the earlier listing**: unless the challenger's bound is
strictly above the incumbent's rate plus δ, the earlier listing stays. -/
theorem tie_goes_to_earlier (lcb : Nat → Nat → Nat) (incRate δ earlier later : Nat) (us : List Use)
    (h : lcb (countedPasses us) (countedUses us) ≤ incRate + δ) :
    defaultPick lcb incRate δ earlier later us = earlier := by
  have : switches lcb incRate δ us = false := by
    simp only [switches, decide_eq_false_iff_not]; omega
  simp [defaultPick, this]

/-- A better incumbent never makes switching easier. -/
theorem higher_incumbent_harder (lcb : Nat → Nat → Nat) (r r' δ : Nat) (us : List Use)
    (hr : r ≤ r') (h : switches lcb r' δ us = true) : switches lcb r δ us = true := by
  simp only [switches, decide_eq_true_eq] at *; omega

/-- One bound that meets the hypothesis: the pass rate shrunk toward zero by
`c` pseudo-uses, ⌊10000 · p / (u + c)⌋. -/
def shrunkRate (c p u : Nat) : Nat := p * 10000 / (u + c)

theorem shrunkRate_mono (c : Nat) (hc : 0 < c) :
    ∀ p u k, p ≤ u → shrunkRate c p u ≤ shrunkRate c (p + k) (u + k) := by
  intro p u k hpu
  unfold shrunkRate
  have hq : p * 10000 / (u + c) * (u + c) ≤ p * 10000 := Nat.div_mul_le_self _ _
  have hq1 : p * 10000 / (u + c) ≤ 10000 := by
    have := Nat.div_le_div_right (c := u + c) (Nat.mul_le_mul_right 10000 (show p ≤ u + c by omega))
    rw [Nat.mul_comm (u + c) 10000, Nat.mul_div_cancel _ (by omega)] at this; exact this
  rw [Nat.le_div_iff_mul_le (by omega)]
  have : p * 10000 / (u + c) * k ≤ 10000 * k := Nat.mul_le_mul_right _ hq1
  rw [show u + k + c = (u + c) + k by omega, Nat.mul_add, Nat.add_mul]
  omega

/-! ### 6.3 Rebuttal by concurrent passes on the same shape hash (§47.1 items 4, 8)

A failure claim (a bad rating) is void when another payer, not flagged by
canaries, passed the same route version with the same shape hash in the same
window, and the claimant had an earlier pass on that version. Only hashes are
compared. -/

structure Report where
  payer : Nat
  version : Nat
  shape : Nat
  window : Nat
  time : Nat
deriving Repr, DecidableEq

def concurrentPass (flagged : Nat → Bool) (r p : Report) : Bool :=
  p.version == r.version && p.shape == r.shape && p.window == r.window &&
    !flagged p.payer && p.payer != r.payer

def earlierPass (r p : Report) : Bool :=
  p.payer == r.payer && p.version == r.version && decide (p.time < r.time)

def voids (flagged : Nat → Bool) (passes : List Report) (r : Report) : Bool :=
  passes.any (concurrentPass flagged r) && passes.any (earlierPass r)

/-- The rule, exactly: void iff there is a concurrent pass with the same
version, shape hash and window by an unflagged other payer, and an earlier
pass by the claimant on the version. -/
theorem voids_iff (flagged : Nat → Bool) (passes : List Report) (r : Report) :
    voids flagged passes r = true ↔
      (∃ p ∈ passes, p.version = r.version ∧ p.shape = r.shape ∧ p.window = r.window ∧
          flagged p.payer = false ∧ p.payer ≠ r.payer) ∧
      (∃ p ∈ passes, p.payer = r.payer ∧ p.version = r.version ∧ p.time < r.time) := by
  simp [voids, concurrentPass, earlierPass, Bool.and_eq_true, beq_iff_eq, and_assoc]

/-- **Never voids without a concurrent pass**: with no unflagged other payer's
pass on the same version, shape hash and window, the bad rating stands. -/
theorem no_void_without_pass (flagged : Nat → Bool) (passes : List Report) (r : Report)
    (h : ∀ p ∈ passes, p.version = r.version → p.shape = r.shape → p.window = r.window →
      flagged p.payer = false → p.payer = r.payer) :
    voids flagged passes r = false := by
  cases hv : voids flagged passes r
  · rfl
  · obtain ⟨⟨p, hp, h1, h2, h3, h4, h5⟩, -⟩ := (voids_iff flagged passes r).mp hv
    exact absurd (h p hp h1 h2 h3 h4) h5

/-- **Never voids a failure whose shape hash differs from every concurrent
pass** (same version and window): a response whose shape changed keeps its
bad rating. -/
theorem no_void_if_shape_differs (flagged : Nat → Bool) (passes : List Report) (r : Report)
    (h : ∀ p ∈ passes, p.version = r.version → p.window = r.window → p.shape ≠ r.shape) :
    voids flagged passes r = false :=
  no_void_without_pass flagged passes r
    (fun p hp hv hs hw _ => absurd hs (h p hp hv hw))

/-- Passes by flagged payers never void anything. -/
theorem flagged_passes_never_void (flagged : Nat → Bool) (passes extra : List Report) (r : Report)
    (h : ∀ p ∈ extra, flagged p.payer = true) :
    (extra ++ passes).any (concurrentPass flagged r) = passes.any (concurrentPass flagged r) := by
  have : extra.any (concurrentPass flagged r) = false := by
    rw [List.any_eq_false]
    intro p hp
    simp [concurrentPass, h p hp]
  simp [List.any_append, this]

/-- A bad rating on a paid line counts in shared reputation only from a
verified person, and not if it is void (§47.1 item 8). -/
def badCounts (verified voided : Bool) : Bool := verified && !voided

theorem bad_needs_verified (v : Bool) : badCounts false v = false := rfl
theorem void_bad_never_counts (verified : Bool) : badCounts verified true = false := by
  simp [badCounts]

/-! ### 6.4 The refund gate on the estimated false-fail rate (§47.1 item 3)

A payer keeps the refund right only if the contract's backstop holds
(`Unb.refundRight`: at least `minLines` paid lines and a failure rate at most
`capBps`, 2500) and its estimated false-fail rate `est` (Dawid–Skene, in basis
points; abstract) is at most τ (proposed 1000). The contract keeps only the cap;
holders and contributors apply τ. -/

def gateRight (minLines capBps tauBps lines failed est : Nat) : Bool :=
  refundRight minLines capBps lines failed && decide (est ≤ tauBps)

/-- **The backstop is enforced whatever the estimate says**: over the cap,
the payer pays on fetch for every estimate, even an estimate of zero. -/
theorem backstop_whatever_estimate (minLines capBps tauBps lines failed est p : Nat)
    (h : capBps * lines < failed * 10000) :
    failedLinePays (gateRight minLines capBps tauBps lines failed est) p = p := by
  have : refundRight minLines capBps lines failed = false := by
    simp [refundRight]; omega
  simp [gateRight, this, failedLinePays]

/-- The gate never grants a right the contract would not. -/
theorem gate_within_contract (minLines capBps tauBps lines failed est : Nat)
    (h : gateRight minLines capBps tauBps lines failed est = true) :
    refundRight minLines capBps lines failed = true := by
  simp only [gateRight, Bool.and_eq_true] at h; exact h.1

/-- Above τ, the payer pays on fetch. -/
theorem over_tau_pays_on_fetch (minLines capBps tauBps lines failed est p : Nat)
    (h : tauBps < est) :
    failedLinePays (gateRight minLines capBps tauBps lines failed est) p = p := by
  have : decide (est ≤ tauBps) = false := by simp; omega
  simp [gateRight, this, failedLinePays]

/-- **More passed lines never take the right away** under the cap, for a given
estimate (reusing `Unb.passed_lines_keep_right`). Whether more passes lower the
estimate is a property of the estimator, not proved here. -/
theorem gate_passed_lines_keep_right (minLines capBps tauBps lines failed est k : Nat)
    (h : gateRight minLines capBps tauBps lines failed est = true) :
    gateRight minLines capBps tauBps (lines + k) failed est = true := by
  simp only [gateRight, Bool.and_eq_true] at *
  exact ⟨passed_lines_keep_right minLines capBps lines failed k h.1, h.2⟩

/-- **Failed lines pay the serving holders their 5% under the gate too**
(`Unb.failed_line_pays_holders`, spec §47.2): exactly ⌊p/20⌋ with the right,
the whole fee without it. -/
theorem gate_failed_line_pays_holders (minLines capBps tauBps lines failed est p : Nat) :
    holderShare p ≤ failedLinePays (gateRight minLines capBps tauBps lines failed est) p ∧
    (gateRight minLines capBps tauBps lines failed est = true →
      failedLinePays true p = p / 20) := by
  refine ⟨(failed_line_pays_holders _ p).1, fun _ => ?_⟩
  simp only [failedLinePays, ↓reduceIte]
  exact (failed_line_pays_holders true p).2

/-! ### 6.5 Escalation re-runs (§47.1 item 6)

Each counter-challenge doubles the bond; once it reaches the cost of re-running
the call, the dispute is settled by re-running it. -/

def escalationBond (b0 k : Nat) : Nat := b0 * 2 ^ k

/-- From any bond of at least one unit, `cost` rounds always suffice: the
dispute reaches a re-run. -/
theorem escalation_reaches_rerun (b0 cost : Nat) (hb : 0 < b0) :
    cost ≤ escalationBond b0 cost := by
  unfold escalationBond
  have : cost < 2 ^ cost := Nat.lt_two_pow_self
  have : 2 ^ cost ≤ b0 * 2 ^ cost := Nat.le_mul_of_pos_left _ hb
  omega

/-! ## 7. The seat bond tied to the UNB its route burned (proposed 27 Oct 2026)

Each seat's bond requirement is req = max(floor, m · burned30), with m in basis
points (rounded down): burned30 is the UNB that the route's fees bought and
burned over the window (30 days). Each USDC fee's burn share (`Unb.burnShare`,
the 5% remainder of §47.2) is swapped through the pool, USDC in and UNB out,
and the UNB burned. The swap is the pool of section 4: `unbOut` is the most
UNB its product check `kCheck` lets `i` USDC take out (Uniswap v2's
`getAmountOut`). Which fees fall in the window, and the pool's reserves at each
burn (the price path), are inputs. -/

/-- UNB out of a pool holding `x` UNB and `y` USDC, for `i` USDC in at a fee of
`f` basis points: ⌊x · (10000 − f) · i / (10000 · y + (10000 − f) · i)⌋. -/
def unbOut (f x y i : Nat) : Nat := x * ((10000 - f) * i) / (10000 * y + (10000 - f) * i)

theorem unbOut_le_pool (f x y i : Nat) : unbOut f x y i ≤ x := by
  unfold unbOut
  generalize (10000 - f) * i = g
  rcases Nat.eq_zero_or_pos (10000 * y + g) with h | h
  · rw [h]; simp
  · apply Nat.div_le_of_le_mul
    rw [Nat.mul_comm]
    exact Nat.mul_le_mul_right _ (Nat.le_add_left g (10000 * y))

/-- **`unbOut` is the pool's own answer**: for d < x, the product check accepts
taking d UNB for i USDC iff d ≤ unbOut. -/
theorem unbOut_iff (f x y d i : Nat) (hf : f ≤ 10000) (hy : 0 < y) (hd : d < x) :
    kCheck f x y d i = true ↔ d ≤ unbOut f x y i := by
  rw [kCheck_iff f x y d i hf hd]
  unfold unbOut
  rw [Nat.mul_assoc (x - d)]
  generalize hg : (10000 - f) * i = g
  have hD : 0 < 10000 * y + g := by omega
  rw [Nat.le_div_iff_mul_le hD]
  obtain ⟨u, rfl⟩ : ∃ u, x = u + d := ⟨x - d, by omega⟩
  have hu : u + d - d = u := by omega
  rw [hu]
  have e1 : d * (10000 * y + g) = 10000 * y * d + d * g := by grind
  have e2 : (u + d) * g = u * g + d * g := Nat.add_mul _ _ _
  rw [e1, e2]
  omega

/-- The burn's swap is always accepted by the pool's check. -/
theorem unbOut_accepted (f x y i : Nat) (hf : f ≤ 10000) (hx : 0 < x) (hy : 0 < y) :
    kCheck f x y (unbOut f x y i) i = true := by
  have hlt : unbOut f x y i < x := by
    unfold unbOut
    generalize (10000 - f) * i = g
    have hD : 0 < 10000 * y + g := by omega
    rw [Nat.div_lt_iff_lt_mul hD]
    have : x * g < x * (10000 * y + g) := Nat.mul_lt_mul_of_pos_left (by omega) hx
    exact this
  exact (unbOut_iff f x y _ i hf hy hlt).mpr (Nat.le_refl _)

/-- **Countercyclical**: for the same USDC in, a pool with at least as much
UNB and at most as much USDC (a lower price, as sells into the pool leave it)
returns at least as much UNB. -/
theorem unbOut_antitone_price (f x y x' y' i : Nat) (hx : x ≤ x') (hy : y' ≤ y) :
    unbOut f x y i ≤ unbOut f x' y' i := by
  unfold unbOut
  generalize (10000 - f) * i = g
  rcases Nat.eq_zero_or_pos g with h | h
  · subst h; simp
  · have h1 : x * g / (10000 * y + g) ≤ x' * g / (10000 * y + g) :=
      Nat.div_le_div_right (Nat.mul_le_mul_right _ hx)
    have h2 : x' * g / (10000 * y + g) ≤ x' * g / (10000 * y' + g) :=
      Nat.div_le_div_left (by omega) (by omega)
    exact Nat.le_trans h1 h2

/-- Price alone does not decide it: a lower price in a much shallower pool can
return less (UNB per USDC 1.0 in a pool of 10⁶ UNB returns 500,000; 0.1 in a
pool of 10 UNB returns 9). The comparison above holds along the pool's own
path, where a fall in price means more UNB and less USDC in the pool. -/
theorem shallower_pool_can_return_less :
    unbOut 0 1000000 1000000 1000000 = 500000 ∧ unbOut 0 10 1 1000000 = 9 := by decide

/-- A burn: the USDC fee paid on the route on day `t`, and the pool's reserves
when its burn share was swapped. -/
structure Burn where
  t : Nat
  fee : Nat
  x : Nat
  y : Nat
deriving Repr

/-- UNB bought and burned by one fee's burn share. -/
def Burn.unb (f : Nat) (b : Burn) : Nat := unbOut f b.x b.y (burnShare b.fee)

/-- In the window: paid on a day t with t ≤ now < t + win (win = 30). -/
def inWin (now win : Nat) (b : Burn) : Bool := decide (b.t ≤ now ∧ now < b.t + win)

/-- burned30: the UNB the route's fees burned over the window. -/
def burnedIn (f now win : Nat) (hs : List Burn) : Nat :=
  ((hs.filter (inWin now win)).map (Burn.unb f)).sum

/-- The seat's bond requirement: max(floor, m · burned30), m in basis points. -/
def seatReq (floor m b30 : Nat) : Nat := max floor (b30 * m / 10000)

theorem seatReq_ge_floor (floor m b : Nat) : floor ≤ seatReq floor m b := Nat.le_max_left _ _

theorem seatReq_mono_burned (floor m b b' : Nat) (h : b ≤ b') :
    seatReq floor m b ≤ seatReq floor m b' := by
  unfold seatReq
  have := Nat.div_le_div_right (c := 10000) (Nat.mul_le_mul_right m h)
  omega

theorem seatReq_mono_m (floor m m' b : Nat) (h : m ≤ m') :
    seatReq floor m b ≤ seatReq floor m' b := by
  unfold seatReq
  have := Nat.div_le_div_right (c := 10000) (Nat.mul_le_mul_left b h)
  omega

/-- The same fees, burned at other reserves. -/
def repriced (g : Burn → Nat × Nat) (hs : List Burn) : List Burn :=
  hs.map fun b => { b with x := (g b).1, y := (g b).2 }

theorem burnedIn_repriced (f now win : Nat) (g : Burn → Nat × Nat) :
    ∀ hs : List Burn, (∀ b ∈ hs, b.x ≤ (g b).1 ∧ (g b).2 ≤ b.y) →
      burnedIn f now win hs ≤ burnedIn f now win (repriced g hs) := by
  intro hs
  induction hs with
  | nil => intro _; simp [burnedIn, repriced]
  | cons b hs ih =>
    intro h
    have hb := h b (List.mem_cons_self ..)
    have ihs := ih (fun c hc => h c (List.mem_cons_of_mem _ hc))
    have hu : Burn.unb f b ≤ Burn.unb f { b with x := (g b).1, y := (g b).2 } :=
      unbOut_antitone_price f b.x b.y _ _ _ hb.1 hb.2
    simp only [burnedIn, repriced, List.map_cons, List.filter_cons] at *
    have ew : inWin now win { b with x := (g b).1, y := (g b).2 } = inWin now win b := rfl
    rw [ew]
    split
    · simp only [List.map_cons, List.sum_cons]; omega
    · exact ihs

/-- **For the same fees, the requirement after a price fall is at least the
requirement before**: the burn buys at least as much UNB at the lower price. -/
theorem req_after_price_fall (floor m f now win : Nat) (g : Burn → Nat × Nat) (hs : List Burn)
    (h : ∀ b ∈ hs, b.x ≤ (g b).1 ∧ (g b).2 ≤ b.y) :
    seatReq floor m (burnedIn f now win hs) ≤ seatReq floor m (burnedIn f now win (repriced g hs)) :=
  seatReq_mono_burned _ _ _ _ (burnedIn_repriced f now win g hs h)

/-- A wallet's requirement: the sum over the seats it holds (each seat's
burned30). -/
def walletReq (floor m : Nat) (seats : List Nat) : Nat := (seats.map (seatReq floor m)).sum

theorem walletReq_append (floor m : Nat) (a b : List Nat) :
    walletReq floor m (a ++ b) = walletReq floor m a + walletReq floor m b := by
  simp [walletReq, List.map_append, List.sum_append]

theorem walletReq_ge_floor (floor m : Nat) (seats : List Nat) :
    floor * seats.length ≤ walletReq floor m seats := by
  induction seats with
  | nil => simp [walletReq]
  | cons s ss ih =>
    have := seatReq_ge_floor floor m s
    simp only [walletReq, List.map_cons, List.sum_cons, List.length_cons] at *
    rw [Nat.mul_succ]; omega

/-- **Holding more seats never lowers the requirement**: any wallet holding a
superset (as a sublist) of another's seats owes at least as much. -/
theorem walletReq_mono_seats (floor m : Nat) {a b : List Nat} (h : a.Sublist b) :
    walletReq floor m a ≤ walletReq floor m b := by
  induction h with
  | slnil => exact Nat.le_refl _
  | cons x _ ih => simp only [walletReq, List.map_cons, List.sum_cons] at *; omega
  | cons_cons x _ ih => simp only [walletReq, List.map_cons, List.sum_cons] at *; omega

/-! ### The seat's state machine: grace, then reassignment with the bond returned

At each epoch the seat's requirement is checked against the holder's bond.
The holder keeps the seat iff its bond meets the requirement or it has been
short for at most `grace` epochs since it first fell short; otherwise the seat
goes to the next holder and the old holder's bond is returned in full
(reassignment is not a slash: only a fraud proof burns a bond). -/

structure SeatSt where
  holder : Nat
  bond : Nat
  short : Option Nat     -- the epoch the holder first fell short, if it is short
  gen : Nat              -- how many times the seat has changed hands
deriving Repr, DecidableEq

/-- Reassigned at epoch t with requirement req. -/
def reassigned (grace t req : Nat) (s : SeatSt) : Bool :=
  decide (s.bond < req) && decide (grace < t - s.short.getD t)

/-- One epoch: the new state and the UNB returned to the old holder. -/
def seatEpoch (grace t req next nextBond : Nat) (s : SeatSt) : SeatSt × Nat :=
  if req ≤ s.bond then ({ s with short := none }, 0)
  else if t - s.short.getD t ≤ grace then ({ s with short := some (s.short.getD t) }, 0)
  else (⟨next, nextBond, none, s.gen + 1⟩, s.bond)

inductive SeatEv
  | topUp (x : Nat)
  | epoch (t req next nextBond : Nat)
deriving Repr

def seatStep (grace : Nat) (s : SeatSt) : SeatEv → SeatSt × Nat
  | .topUp x => ({ s with bond := s.bond + x }, 0)
  | .epoch t req next nb => seatEpoch grace t req next nb s

/-- **Keeps the seat iff bond ≥ req or within grace.** -/
theorem seat_keeps_iff (grace t req : Nat) (s : SeatSt) :
    reassigned grace t req s = false ↔ req ≤ s.bond ∨ t - s.short.getD t ≤ grace := by
  simp only [reassigned, Bool.and_eq_false_iff, decide_eq_false_iff_not]; omega

theorem seat_kept (grace t req next nb : Nat) (s : SeatSt)
    (h : reassigned grace t req s = false) :
    (seatEpoch grace t req next nb s).1.holder = s.holder ∧
    (seatEpoch grace t req next nb s).1.bond = s.bond ∧
    (seatEpoch grace t req next nb s).1.gen = s.gen ∧
    (seatEpoch grace t req next nb s).2 = 0 := by
  rw [seat_keeps_iff] at h
  unfold seatEpoch
  split
  · exact ⟨rfl, rfl, rfl, rfl⟩
  · split
    · exact ⟨rfl, rfl, rfl, rfl⟩
    · omega

/-- **Reassignment never forfeits the bond**: the old holder gets all of it back. -/
theorem seat_reassign_returns_bond (grace t req next nb : Nat) (s : SeatSt)
    (h : reassigned grace t req s = true) :
    seatEpoch grace t req next nb s = (⟨next, nb, none, s.gen + 1⟩, s.bond) := by
  simp only [reassigned, Bool.and_eq_true, decide_eq_true_eq] at h
  have h1 : ¬ req ≤ s.bond := by omega
  have h2 : ¬ t - s.short.getD t ≤ grace := by omega
  simp [seatEpoch, h1, h2]

/-- **Short for longer than grace means reassigned.** -/
theorem seat_short_reassigned (grace t req t0 : Nat) (s : SeatSt) (hs : s.short = some t0)
    (hb : s.bond < req) (hg : grace < t - t0) : reassigned grace t req s = true := by
  simp [reassigned, hs, hb, hg]

/-- While short and kept, the seat remembers when the holder first fell short. -/
theorem seat_short_persists (grace t req next nb : Nat) (s : SeatSt) (hb : s.bond < req)
    (h : reassigned grace t req s = false) :
    (seatEpoch grace t req next nb s).1.short = some (s.short.getD t) := by
  rw [seat_keeps_iff] at h
  have h1 : ¬ req ≤ s.bond := by omega
  have h2 : t - s.short.getD t ≤ grace := by omega
  simp [seatEpoch, h1, h2]

theorem seatEpoch_gen (grace t req next nb : Nat) (s : SeatSt) :
    s.gen ≤ (seatEpoch grace t req next nb s).1.gen := by
  unfold seatEpoch; split
  · exact Nat.le_refl _
  · split
    · exact Nat.le_refl _
    · exact Nat.le_succ _

def epochRun (grace : Nat) (s : SeatSt) (es : List (Nat × Nat × Nat × Nat)) : SeatSt :=
  es.foldl (fun s e => (seatEpoch grace e.1 e.2.1 e.2.2.1 e.2.2.2 s).1) s

theorem epochRun_gen (grace : Nat) : ∀ (es : List (Nat × Nat × Nat × Nat)) (s : SeatSt),
    s.gen ≤ (epochRun grace s es).gen := by
  intro es; induction es with
  | nil => intro s; exact Nat.le_refl _
  | cons e es ih =>
    intro s; simp only [epochRun, List.foldl_cons] at *
    exact Nat.le_trans (seatEpoch_gen ..) (ih _)

/-- **A holder short at every epoch, for longer than grace since it first fell
short, loses the seat**: over any epochs (any requirements above its bond, any
times), if the last epoch is more than `grace` after the epoch it first fell
short, the seat has changed hands by then. -/
theorem seat_short_too_long_reassigned (grace t0 : Nat) :
    ∀ (es : List (Nat × Nat × Nat × Nat)) (s : SeatSt) (e : Nat × Nat × Nat × Nat),
      s.short = some t0 → (∀ e' ∈ es ++ [e], s.bond < e'.2.1) → grace < e.1 - t0 →
      s.gen < (epochRun grace s (es ++ [e])).gen := by
  intro es
  induction es with
  | nil =>
    intro s e hs hb hg
    have hr := seat_short_reassigned grace e.1 e.2.1 t0 s hs (hb e (by simp)) hg
    simp only [epochRun, List.nil_append, List.foldl_cons, List.foldl_nil]
    rw [seat_reassign_returns_bond _ _ _ _ _ _ hr]
    exact Nat.lt_succ_self _
  | cons e1 es ih =>
    intro s e hs hb hg
    simp only [epochRun, List.cons_append, List.foldl_cons]
    cases hr : reassigned grace e1.1 e1.2.1 s with
    | true =>
      rw [seat_reassign_returns_bond _ _ _ _ _ _ hr]
      dsimp only
      have := epochRun_gen grace (es ++ [e]) ⟨e1.2.2.1, e1.2.2.2, none, s.gen + 1⟩
      simp only [epochRun] at this
      omega
    | false =>
      obtain ⟨_, hbond, hgen, _⟩ := seat_kept grace e1.1 e1.2.1 e1.2.2.1 e1.2.2.2 s hr
      have hb1 := hb e1 (by simp)
      have hsh := seat_short_persists grace e1.1 e1.2.1 e1.2.2.1 e1.2.2.2 s hb1 hr
      rw [hs] at hsh
      have := ih (seatEpoch grace e1.1 e1.2.1 e1.2.2.1 e1.2.2.2 s).1 e hsh
        (fun e' he' => by rw [hbond]; exact hb e' (by rw [List.cons_append]; exact List.mem_cons_of_mem _ he')) hg
      simp only [epochRun] at this
      omega

/-- UNB returned to old holders over a run. -/
def seatRun (grace : Nat) : SeatSt → List SeatEv → SeatSt × Nat
  | s, [] => (s, 0)
  | s, ev :: evs =>
    let r := seatStep grace s ev
    let rest := seatRun grace r.1 evs
    (rest.1, r.2 + rest.2)

/-- UNB that entered the seat's bond: top-ups and new holders' bonds. -/
def seatIn (grace : Nat) : SeatSt → List SeatEv → Nat
  | _, [] => 0
  | s, ev :: evs =>
    (match ev with
     | .topUp x => x
     | .epoch t req _ nb => if reassigned grace t req s then nb else 0) +
    seatIn grace (seatStep grace s ev).1 evs

theorem seatStep_conserves (grace : Nat) (s : SeatSt) (ev : SeatEv) :
    (seatStep grace s ev).1.bond + (seatStep grace s ev).2 =
      s.bond + (match ev with
        | .topUp x => x
        | .epoch t req _ nb => if reassigned grace t req s then nb else 0) := by
  cases ev with
  | topUp x => simp [seatStep]
  | epoch t req next nb =>
    simp only [seatStep]
    cases hr : reassigned grace t req s with
    | true => rw [seat_reassign_returns_bond _ _ _ _ _ _ hr]; simp; omega
    | false =>
      obtain ⟨_, h2, _, h4⟩ := seat_kept grace t req next nb s hr
      simp; omega

/-- **The seat's bonds are conserved**: over any events, what the seat holds
plus everything returned to old holders = what it started with plus every
top-up and every new holder's bond. Nothing is burned by reassignment. -/
theorem seatRun_conserves (grace : Nat) : ∀ (evs : List SeatEv) (s : SeatSt),
    (seatRun grace s evs).1.bond + (seatRun grace s evs).2 = s.bond + seatIn grace s evs := by
  intro evs; induction evs with
  | nil => intro s; simp [seatRun, seatIn]
  | cons ev evs ih =>
    intro s
    have h1 := seatStep_conserves grace s ev
    have h2 := ih (seatStep grace s ev).1
    simp only [seatRun, seatIn] at *
    omega

/-! ## 8. Starter bonds lent from the reserve (proposed 27 Oct 2026)

A wallet with at least `minAcc` accepted bounties (proposed 3) may borrow a
starter bond from the 20% reserve. Loans are capped in total at `capBps`
(proposed 3000, 30%) of what the reserve still holds, and issuance per day at
`budget`. A borrower's later bounty rewards repay the loan first; a loan idle
for `idle` days (proposed 14) is recalled to the reserve; fraud burns it.

Two levels. **The ledger** (8.1) adds the lent UNB as an account beside
section 1's: the existing `Supply` and `lstep` are unchanged, and a run of
section 1's operations is a run of this ledger with no loans
(`llrun_base`), so every theorem of section 1 still holds. **The loan book**
(8.2) is the contract's per-wallet state, where the eligibility, cap, budget,
repayment and recall rules live. -/

/-! ### 8.1 The ledger with loans -/

structure LSupply where
  s : Supply
  lent : Nat          -- the reserve's UNB out as starter bonds, locked in borrowers' names
  loanBurned : Nat    -- lent UNB burned on fraud (also counted in s.burned)
deriving Repr, DecidableEq

def LSupply.total (l : LSupply) : Nat := l.s.total + l.lent

inductive LLOp
  | base (op : LOp)     -- any operation of section 1
  | lend (x : Nat)      -- reserve → lent: a starter bond
  | repay (x : Nat)     -- a borrower pays x of its UNB to the reserve; x of its lent bond becomes its own
  | recallLoan (x : Nat) -- lent → reserve: an idle loan recalled
  | burnLoan (x : Nat)  -- lent → burned: fraud
deriving Repr

def llstep (l : LSupply) : LLOp → LSupply
  | .base op => { l with s := lstep l.s op }
  | .lend x => if x ≤ l.s.reserve then
      { l with s := { l.s with reserve := l.s.reserve - x }, lent := l.lent + x } else l
  | .repay x => if x ≤ l.lent ∧ x ≤ l.s.indexers then
      { l with s := { l.s with indexers := l.s.indexers - x, reserve := l.s.reserve + x,
                               bonded := l.s.bonded + x }, lent := l.lent - x } else l
  | .recallLoan x => if x ≤ l.lent then
      { l with s := { l.s with reserve := l.s.reserve + x }, lent := l.lent - x } else l
  | .burnLoan x => if x ≤ l.lent then
      { s := { l.s with burned := l.s.burned + x }, lent := l.lent - x,
        loanBurned := l.loanBurned + x } else l

def llrun (l : LSupply) (ops : List LLOp) : LSupply := ops.foldl llstep l

def rewardByL (l : LSupply) : LLOp → Nat
  | .base op => rewardBy l.s op
  | _ => 0

def rewardsPaidL : LSupply → List LLOp → Nat
  | _, [] => 0
  | l, op :: ops => rewardByL l op + rewardsPaidL (llstep l op) ops

def distributedByL (l : LSupply) : LLOp → Nat
  | .base op => distributedBy l.s op
  | _ => 0

def distributedTotalL : LSupply → List LLOp → Nat
  | _, [] => 0
  | l, op :: ops => distributedByL l op + distributedTotalL (llstep l op) ops

/-- Section 1's operations alone are this ledger with nothing lent. -/
theorem llrun_base (ops : List LOp) : ∀ (s : Supply) (a b : Nat),
    llrun ⟨s, a, b⟩ (ops.map LLOp.base) = ⟨lrun s ops, a, b⟩ := by
  induction ops with
  | nil => intro s a b; rfl
  | cons op ops ih =>
    intro s a b
    simp only [llrun, List.map_cons, List.foldl_cons, lrun] at *
    exact ih _ a b

theorem rewardsPaidL_base (ops : List LOp) : ∀ (s : Supply) (a b : Nat),
    rewardsPaidL ⟨s, a, b⟩ (ops.map LLOp.base) = rewardsPaid s ops := by
  induction ops with
  | nil => intro s a b; rfl
  | cons op ops ih =>
    intro s a b
    simp only [List.map_cons, rewardsPaidL, rewardsPaid, rewardByL]
    rw [← ih (lstep s op) a b]; rfl

/-- **Loans never mint**: every step keeps total supply, lent UNB included. -/
theorem llstep_total (l : LSupply) (op : LLOp) : (llstep l op).total = l.total := by
  cases op with
  | base op => have := lstep_total l.s op; simp only [llstep, LSupply.total] at *; omega
  | _ x => simp only [llstep]; split <;> simp only [LSupply.total, Supply.total] <;> omega

theorem llrun_total (ops : List LLOp) : ∀ l : LSupply, (llrun l ops).total = l.total := by
  induction ops with
  | nil => intro l; rfl
  | cons op ops ih => intro l; simp only [llrun, List.foldl_cons] at *; rw [ih, llstep_total]

theorem llstep_reserve (l : LSupply) (op : LLOp) :
    rewardByL l op + (llstep l op).s.reserve + (llstep l op).lent + (llstep l op).loanBurned
      = l.s.reserve + l.lent + l.loanBurned := by
  cases op with
  | base op => have := lstep_reserve l.s op; simp only [llstep, rewardByL] at *; omega
  | _ x => simp only [llstep, rewardByL]; split <;> (try dsimp only) <;> omega

/-- **Reserve conservation with loans**: rewards paid + what the reserve holds
+ what is out on loan + lent UNB burned = what the reserve, its loans and its
burned loans started at. From genesis: reserve + outstanding + burned from
loans = the reserve's allocation − rewards paid. -/
theorem reserve_conserves_loans (ops : List LLOp) : ∀ l : LSupply,
    rewardsPaidL l ops + (llrun l ops).s.reserve + (llrun l ops).lent + (llrun l ops).loanBurned
      = l.s.reserve + l.lent + l.loanBurned := by
  induction ops with
  | nil => intro l; simp [rewardsPaidL, llrun]
  | cons op ops ih =>
    intro l
    have h1 := llstep_reserve l op
    have h2 := ih (llstep l op)
    simp only [llrun, List.foldl_cons, rewardsPaidL] at *
    omega

/-- **The reserve still pays at most its allocation with loans** (section 1's
`reserve_outflow_le_allocation`, loans added). -/
theorem reserve_outflow_le_allocation_loans (S fb rb tb : Nat) (ops : List LLOp) :
    rewardsPaidL ⟨genesis S fb rb tb, 0, 0⟩ ops ≤ S * rb / 10000 := by
  have := reserve_conserves_loans ops ⟨genesis S fb rb tb, 0, 0⟩
  simp only [genesis] at this ⊢; omega

theorem reserve_with_loans_from_genesis (S fb rb tb : Nat) (ops : List LLOp) :
    let l := llrun ⟨genesis S fb rb tb, 0, 0⟩ ops
    l.s.reserve + l.lent + l.loanBurned = S * rb / 10000 - rewardsPaidL ⟨genesis S fb rb tb, 0, 0⟩ ops := by
  have := reserve_conserves_loans ops ⟨genesis S fb rb tb, 0, 0⟩
  simp only [genesis] at this ⊢; omega

theorem llstep_burned (l : LSupply) (op : LLOp) :
    l.s.burned ≤ (llstep l op).s.burned ∧
    (l.loanBurned ≤ l.s.burned → (llstep l op).loanBurned ≤ (llstep l op).s.burned) := by
  cases op with
  | base op => have := lstep_burned l.s op; simp only [llstep]; omega
  | _ x => simp only [llstep]; split <;> (try dsimp only) <;> omega

/-- Burned only grows, and the lent UNB burned is part of it. -/
theorem llrun_burned (ops : List LLOp) : ∀ l : LSupply, l.loanBurned ≤ l.s.burned →
    l.s.burned ≤ (llrun l ops).s.burned ∧ (llrun l ops).loanBurned ≤ (llrun l ops).s.burned := by
  induction ops with
  | nil => intro l h; exact ⟨Nat.le_refl _, h⟩
  | cons op ops ih =>
    intro l h
    have h1 := llstep_burned l op
    have h2 := ih (llstep l op) (h1.2 h)
    simp only [llrun, List.foldl_cons] at *
    exact ⟨Nat.le_trans h1.1 h2.1, h2.2⟩

/-- Circulating supply still grows only by distribution: lending, repaying,
recalling and burning loans never add to it. -/
theorem circulating_grows_only_by_distribution_loans (ops : List LLOp) :
    ∀ l : LSupply, (llrun l ops).s.circulating ≤ l.s.circulating + distributedTotalL l ops := by
  induction ops with
  | nil => intro l; simp [llrun, distributedTotalL]
  | cons op ops ih =>
    intro l
    have h1 : (llstep l op).s.circulating ≤ l.s.circulating + distributedByL l op := by
      cases op with
      | base op => exact lstep_circulating l.s op
      | _ x => simp only [llstep, distributedByL]; split <;> simp only [Supply.circulating] <;> omega
    have h2 := ih (llstep l op)
    simp only [llrun, List.foldl_cons, distributedTotalL] at *
    omega

theorem founder_never_grows_loans (ops : List LLOp) :
    ∀ l : LSupply, (llrun l ops).s.founderHolds ≤ l.s.founderHolds := by
  induction ops with
  | nil => intro l; exact Nat.le_refl _
  | cons op ops ih =>
    intro l
    have h1 : (llstep l op).s.founderHolds ≤ l.s.founderHolds := by
      cases op with
      | base op => exact lstep_founder l.s op
      | _ x => simp only [llstep]; split <;> simp only [Supply.founderHolds] <;> omega
    simp only [llrun, List.foldl_cons] at *
    exact Nat.le_trans (ih _) h1

/-! ### 8.2 The loan book -/

/-- `f` with wallet `w`'s entry set to `v`. -/
def upd (f : Nat → Nat) (w v : Nat) : Nat → Nat := fun i => if i = w then v else f i

theorem upd_self (f : Nat → Nat) (w v : Nat) : upd f w v w = v := by simp [upd]
theorem upd_other (f : Nat → Nat) (w v i : Nat) (h : i ≠ w) : upd f w v i = f i := by simp [upd, h]

theorem sum_upd_not_mem (f : Nat → Nat) (w v : Nat) :
    ∀ ws : List Nat, w ∉ ws → (ws.map (upd f w v)).sum = (ws.map f).sum := by
  intro ws; induction ws with
  | nil => intro _; rfl
  | cons a ws ih =>
    intro h
    simp only [List.mem_cons, not_or] at h
    simp only [List.map_cons, List.sum_cons, ih h.2, upd_other f w v a (Ne.symm h.1)]

theorem sum_upd_mem (f : Nat → Nat) (w v : Nat) :
    ∀ ws : List Nat, ws.Nodup → w ∈ ws → (ws.map (upd f w v)).sum + f w = (ws.map f).sum + v := by
  intro ws; induction ws with
  | nil => intro _ h; simp at h
  | cons a ws ih =>
    intro hn hm
    rw [List.nodup_cons] at hn
    simp only [List.map_cons, List.sum_cons]
    by_cases ha : a = w
    · subst ha
      rw [sum_upd_not_mem f a v ws hn.1, upd_self]; omega
    · have hm' : w ∈ ws := by
        rcases List.mem_cons.mp hm with h | h
        · exact absurd h.symm ha
        · exact h
      have := ih hn.2 hm'
      rw [upd_other f w v a ha]; omega

theorem le_sum_of_mem (f : Nat → Nat) (w : Nat) : ∀ ws : List Nat, w ∈ ws → f w ≤ (ws.map f).sum := by
  intro ws; induction ws with
  | nil => intro h; simp at h
  | cons a ws ih =>
    intro h
    simp only [List.map_cons, List.sum_cons]
    rcases List.mem_cons.mp h with h | h
    · subst h; omega
    · have := ih h; omega

structure LoanRules where
  minAcc : Nat     -- accepted bounties needed (proposed 3)
  capBps : Nat     -- outstanding cap, bps of the reserve's remaining balance (proposed 3000)
  budget : Nat     -- issuance per day
  idle : Nat       -- idle days before recall (proposed 14)
deriving Repr

structure Book where
  reserve : Nat
  out : Nat                  -- outstanding loans, in total
  owed : Nat → Nat           -- each wallet's debt
  accepted : Nat → Nat       -- each wallet's accepted (paid) bounties
  lastActive : Nat → Nat
  now : Nat                  -- day
  dayIssued : Nat
  rewards : Nat              -- bounty rewards paid, gross
  loanBurned : Nat

/-- A fresh book on a reserve of `R`. -/
def Book.init (R : Nat) : Book := ⟨R, 0, fun _ => 0, fun _ => 0, fun _ => 0, 0, 0, 0, 0⟩

/-- The cap on outstanding loans: capBps of the reserve's remaining balance,
rounded down. -/
def capOf (capBps reserve : Nat) : Nat := reserve * capBps / 10000

theorem capOf_mono (c r r' : Nat) (h : r ≤ r') : capOf c r ≤ capOf c r' :=
  Nat.div_le_div_right (Nat.mul_le_mul_right _ h)

inductive BEv
  | bounty (w r : Nat)   -- an accepted bounty pays w a reward of r from the reserve
  | issue (w x : Nat)    -- a starter bond of x lent to w
  | recallIdle (w : Nat) -- w's loan recalled (idle)
  | fraud (w : Nat)      -- w's loan burned (fraud proof)
  | active (w : Nat)     -- w did work today
  | day
deriving Repr

/-- The part of a reward that repays the debt first. -/
def repayPart (b : Book) (w r : Nat) : Nat := min r (b.owed w)

def bountyOK (R : LoanRules) (b : Book) (w r : Nat) : Prop :=
  r ≤ b.reserve ∧ b.owed w ≤ b.out ∧
    b.out - repayPart b w r ≤ capOf R.capBps (b.reserve - r + repayPart b w r)

def issueOK (R : LoanRules) (b : Book) (w x : Nat) : Prop :=
  R.minAcc ≤ b.accepted w ∧ b.owed w = 0 ∧ x ≤ b.reserve ∧ b.dayIssued + x ≤ R.budget ∧
    b.out + x ≤ capOf R.capBps (b.reserve - x)

def recallOK (R : LoanRules) (b : Book) (w : Nat) : Prop :=
  R.idle ≤ b.now - b.lastActive w ∧ b.owed w ≤ b.out

instance (R : LoanRules) (b : Book) (w r : Nat) : Decidable (bountyOK R b w r) := by
  unfold bountyOK; exact inferInstance
instance (R : LoanRules) (b : Book) (w x : Nat) : Decidable (issueOK R b w x) := by
  unfold issueOK; exact inferInstance
instance (R : LoanRules) (b : Book) (w : Nat) : Decidable (recallOK R b w) := by
  unfold recallOK; exact inferInstance

def bstep (R : LoanRules) (b : Book) : BEv → Book
  | .bounty w r =>
    if bountyOK R b w r then
      { b with reserve := b.reserve - r + repayPart b w r, out := b.out - repayPart b w r,
               owed := upd b.owed w (b.owed w - repayPart b w r),
               accepted := upd b.accepted w (b.accepted w + 1),
               lastActive := upd b.lastActive w b.now, rewards := b.rewards + r }
    else b
  | .issue w x =>
    if issueOK R b w x then
      { b with reserve := b.reserve - x, out := b.out + x, owed := upd b.owed w x,
               dayIssued := b.dayIssued + x, lastActive := upd b.lastActive w b.now }
    else b
  | .recallIdle w =>
    if recallOK R b w then
      { b with reserve := b.reserve + b.owed w, out := b.out - b.owed w, owed := upd b.owed w 0 }
    else b
  | .fraud w =>
    if b.owed w ≤ b.out then
      { b with out := b.out - b.owed w, loanBurned := b.loanBurned + b.owed w, owed := upd b.owed w 0 }
    else b
  | .active w => { b with lastActive := upd b.lastActive w b.now }
  | .day => { b with now := b.now + 1, dayIssued := 0 }

def brun (R : LoanRules) (b : Book) (evs : List BEv) : Book := evs.foldl (bstep R) b

/-- **Loans never mint, and the reserve is conserved**: each event keeps
reserve + outstanding + burned from loans + rewards paid. -/
theorem bstep_conserves (R : LoanRules) (b : Book) (ev : BEv) :
    (bstep R b ev).reserve + (bstep R b ev).out + (bstep R b ev).loanBurned + (bstep R b ev).rewards
      = b.reserve + b.out + b.loanBurned + b.rewards := by
  cases ev with
  | bounty w r =>
    simp only [bstep]; split
    · rename_i h
      obtain ⟨h1, h2, -⟩ := h
      have : repayPart b w r ≤ b.owed w := Nat.min_le_right _ _
      dsimp only; omega
    · rfl
  | issue w x =>
    simp only [bstep]; split
    · rename_i h; obtain ⟨-, -, h3, -⟩ := h; dsimp only; omega
    · rfl
  | recallIdle w =>
    simp only [bstep]; split
    · rename_i h; obtain ⟨-, h2⟩ := h; dsimp only; omega
    · rfl
  | fraud w =>
    simp only [bstep]; split
    · dsimp only; omega
    · rfl
  | active w => rfl
  | day => rfl

theorem brun_conserves (R : LoanRules) (evs : List BEv) : ∀ b : Book,
    (brun R b evs).reserve + (brun R b evs).out + (brun R b evs).loanBurned + (brun R b evs).rewards
      = b.reserve + b.out + b.loanBurned + b.rewards := by
  induction evs with
  | nil => intro b; rfl
  | cons ev evs ih =>
    intro b; simp only [brun, List.foldl_cons] at *; rw [ih, bstep_conserves]

/-- From a fresh reserve R: reserve + outstanding + burned from loans = R −
rewards paid, and rewards paid never exceed R. -/
theorem book_from_reserve (R : LoanRules) (R0 : Nat) (evs : List BEv) :
    (brun R (Book.init R0) evs).reserve + (brun R (Book.init R0) evs).out
        + (brun R (Book.init R0) evs).loanBurned = R0 - (brun R (Book.init R0) evs).rewards ∧
    (brun R (Book.init R0) evs).rewards ≤ R0 := by
  have := brun_conserves R evs (Book.init R0)
  have e1 : (Book.init R0).reserve = R0 := rfl
  have e2 : (Book.init R0).out = 0 := rfl
  have e3 : (Book.init R0).loanBurned = 0 := rfl
  have e4 : (Book.init R0).rewards = 0 := rfl
  omega

/-- The book's invariant: loans within the cap, a day's issuance within the
budget, and only wallets with enough accepted bounties in debt. -/
def BInv (R : LoanRules) (b : Book) : Prop :=
  b.out ≤ capOf R.capBps b.reserve ∧ b.dayIssued ≤ R.budget ∧
    ∀ w, 0 < b.owed w → R.minAcc ≤ b.accepted w

theorem bstep_inv (R : LoanRules) (b : Book) (ev : BEv) (h : BInv R b) : BInv R (bstep R b ev) := by
  obtain ⟨hc, hd, ha⟩ := h
  cases ev with
  | bounty w r =>
    simp only [bstep]; split
    · rename_i hok
      obtain ⟨-, -, h3⟩ := hok
      refine ⟨h3, hd, ?_⟩
      intro v hv
      dsimp only at hv ⊢
      by_cases hvw : v = w
      · subst hvw; rw [upd_self] at hv ⊢; have := ha v (by omega); omega
      · rw [upd_other _ _ _ _ hvw] at hv ⊢; exact ha v hv
    · exact ⟨hc, hd, ha⟩
  | issue w x =>
    simp only [bstep]; split
    · rename_i hok
      obtain ⟨h1, -, -, h4, h5⟩ := hok
      refine ⟨h5, h4, ?_⟩
      intro v hv
      dsimp only at hv ⊢
      by_cases hvw : v = w
      · subst hvw; exact h1
      · rw [upd_other _ _ _ _ hvw] at hv; exact ha v hv
    · exact ⟨hc, hd, ha⟩
  | recallIdle w =>
    simp only [bstep]; split
    · refine ⟨?_, hd, ?_⟩
      · have := capOf_mono R.capBps b.reserve (b.reserve + b.owed w) (by omega)
        dsimp only; omega
      · intro v hv
        dsimp only at hv ⊢
        by_cases hvw : v = w
        · subst hvw; rw [upd_self] at hv; omega
        · rw [upd_other _ _ _ _ hvw] at hv; exact ha v hv
    · exact ⟨hc, hd, ha⟩
  | fraud w =>
    simp only [bstep]; split
    · refine ⟨by dsimp only; omega, hd, ?_⟩
      intro v hv
      dsimp only at hv ⊢
      by_cases hvw : v = w
      · subst hvw; rw [upd_self] at hv; omega
      · rw [upd_other _ _ _ _ hvw] at hv; exact ha v hv
    · exact ⟨hc, hd, ha⟩
  | active w => exact ⟨hc, hd, ha⟩
  | day => exact ⟨hc, Nat.zero_le _, ha⟩

theorem brun_inv (R : LoanRules) (evs : List BEv) : ∀ b : Book, BInv R b → BInv R (brun R b evs) := by
  induction evs with
  | nil => intro b h; exact h
  | cons ev evs ih => intro b h; exact ih _ (bstep_inv R b ev h)

theorem init_inv (R : LoanRules) (R0 : Nat) : BInv R (Book.init R0) :=
  ⟨Nat.zero_le _, Nat.zero_le _, fun w h => by simp [Book.init] at h⟩

/-- **Outstanding loans never exceed the cap**: over any events, from a fresh
reserve, outstanding ≤ capBps of what the reserve holds. -/
theorem loans_within_cap (R : LoanRules) (R0 : Nat) (evs : List BEv) :
    (brun R (Book.init R0) evs).out ≤ capOf R.capBps (brun R (Book.init R0) evs).reserve :=
  (brun_inv R evs _ (init_inv R R0)).1

/-- **A wallet with fewer than `minAcc` accepted bounties never holds a loan.** -/
theorem loan_needs_accepted (R : LoanRules) (R0 : Nat) (evs : List BEv) (w : Nat)
    (h : (brun R (Book.init R0) evs).accepted w < R.minAcc) :
    (brun R (Book.init R0) evs).owed w = 0 := by
  have := (brun_inv R evs _ (init_inv R R0)).2.2 w
  omega

/-- What an event lends. -/
def issuedBy (R : LoanRules) (b : Book) : BEv → Nat
  | .issue w x => if issueOK R b w x then x else 0
  | _ => 0

def issuedTotal (R : LoanRules) : Book → List BEv → Nat
  | _, [] => 0
  | b, ev :: evs => issuedBy R b ev + issuedTotal R (bstep R b ev) evs

def noDay : List BEv → Prop
  | [] => True
  | .day :: _ => False
  | _ :: evs => noDay evs

theorem bstep_dayIssued (R : LoanRules) (b : Book) (ev : BEv) (h : ∀ x, ev = .day → x = 0) :
    (bstep R b ev).dayIssued = b.dayIssued + issuedBy R b ev := by
  cases ev with
  | day => exact absurd (h 1 rfl) (by decide)
  | issue w x => simp only [bstep, issuedBy]; split <;> rfl
  | bounty w r => simp only [bstep, issuedBy]; split <;> rfl
  | recallIdle w => simp only [bstep, issuedBy]; split <;> rfl
  | fraud w => simp only [bstep, issuedBy]; split <;> rfl
  | active w => rfl

/-- **Issuance per day never exceeds the budget**: whatever is lent between
two day boundaries adds up to at most `budget`. -/
theorem day_issue_le_budget (R : LoanRules) (evs : List BEv) (hn : noDay evs) :
    ∀ b : Book, BInv R b → issuedTotal R b evs + b.dayIssued ≤ R.budget := by
  induction evs with
  | nil => intro b h; simp only [issuedTotal]; exact Nat.le_trans (by omega) h.2.1
  | cons ev evs ih =>
    intro b h
    have hnd : ∀ x, ev = .day → x = 0 := by
      intro x he; subst he; exact absurd hn id
    have hn' : noDay evs := by cases ev <;> simp_all [noDay]
    have h1 := bstep_dayIssued R b ev hnd
    have h2 := ih hn' (bstep R b ev) (bstep_inv R b ev h)
    simp only [issuedTotal]; omega

/-- **Repayment comes first and never takes more than is owed**: of a reward
r, min(r, debt) repays the loan and the rest reaches the wallet; if anything
reaches the wallet, the debt is cleared. -/
theorem bounty_repays_first (R : LoanRules) (b : Book) (w r : Nat) (h : bountyOK R b w r) :
    repayPart b w r ≤ b.owed w ∧
    (bstep R b (.bounty w r)).owed w + repayPart b w r = b.owed w ∧
    repayPart b w r + (r - repayPart b w r) = r ∧
    (0 < r - repayPart b w r → (bstep R b (.bounty w r)).owed w = 0) := by
  simp only [bstep, h, ↓reduceIte, upd_self, repayPart]
  refine ⟨Nat.min_le_right _ _, ?_, ?_, ?_⟩ <;> omega

/-- **A recalled loan leaves no debt** and returns all of it to the reserve. -/
theorem recall_clears (R : LoanRules) (b : Book) (w : Nat) (h : recallOK R b w) :
    (bstep R b (.recallIdle w)).owed w = 0 ∧
    (bstep R b (.recallIdle w)).reserve = b.reserve + b.owed w := by
  simp [bstep, h, upd_self]

/-- A loan burned on fraud leaves no debt; what was owed is burned, never
returned to the wallet. -/
theorem fraud_clears (R : LoanRules) (b : Book) (w : Nat) (h : b.owed w ≤ b.out) :
    (bstep R b (.fraud w)).owed w = 0 ∧
    (bstep R b (.fraud w)).loanBurned = b.loanBurned + b.owed w := by
  simp [bstep, h, upd_self]

/-- Nobody else's debt changes when one wallet's loan moves. -/
theorem bstep_owed_other (R : LoanRules) (b : Book) (ev : BEv) (v : Nat)
    (h : ∀ w, (ev = .recallIdle w ∨ ev = .fraud w ∨ (∃ x, ev = .issue w x) ∨ (∃ r, ev = .bounty w r)) → v ≠ w) :
    (bstep R b ev).owed v = b.owed v := by
  cases ev with
  | bounty w r =>
    simp only [bstep]; split
    · exact upd_other _ _ _ _ (h w (Or.inr (Or.inr (Or.inr ⟨r, rfl⟩))))
    · rfl
  | issue w x =>
    simp only [bstep]; split
    · exact upd_other _ _ _ _ (h w (Or.inr (Or.inr (Or.inl ⟨x, rfl⟩))))
    · rfl
  | recallIdle w =>
    simp only [bstep]; split
    · exact upd_other _ _ _ _ (h w (Or.inl rfl))
    · rfl
  | fraud w =>
    simp only [bstep]; split
    · exact upd_other _ _ _ _ (h w (Or.inr (Or.inl rfl)))
    · rfl
  | active w => rfl
  | day => rfl

/-! The outstanding total is the sum of the wallets' debts: for a wallet set
`ws` (no repeats) that every event names a wallet from. -/

def BEv.wallet : BEv → Option Nat
  | .bounty w _ | .issue w _ | .recallIdle w | .fraud w | .active w => some w
  | .day => none

theorem sum_map_zero : ∀ ws : List Nat, (ws.map fun _ => (0 : Nat)).sum = 0
  | [] => rfl
  | _ :: ws => by simp only [List.map_cons, List.sum_cons, sum_map_zero ws]

def SumInv (ws : List Nat) (b : Book) : Prop :=
  ws.Nodup ∧ (∀ w, w ∉ ws → b.owed w = 0) ∧ b.out = (ws.map b.owed).sum

theorem bstep_sumInv (R : LoanRules) (ws : List Nat) (b : Book) (ev : BEv)
    (hw : ∀ w, ev.wallet = some w → w ∈ ws) (h : SumInv ws b) : SumInv ws (bstep R b ev) := by
  obtain ⟨hn, hz, hs⟩ := h
  have keep : ∀ (w v : Nat), w ∈ ws → ∀ v', v' ∉ ws → upd b.owed w v v' = b.owed v' := by
    intro w v hw' v' hv'
    exact upd_other _ _ _ _ (fun e => hv' (e ▸ hw'))
  cases ev with
  | bounty w r =>
    have hm := hw w rfl
    simp only [bstep]; split
    · rename_i hok
      have := sum_upd_mem b.owed w (b.owed w - repayPart b w r) ws hn hm
      have : repayPart b w r ≤ b.owed w := Nat.min_le_right _ _
      exact ⟨hn, fun v hv => by dsimp only; rw [keep w _ hm v hv]; exact hz v hv, by dsimp only; omega⟩
    · exact ⟨hn, hz, hs⟩
  | issue w x =>
    have hm := hw w rfl
    simp only [bstep]; split
    · rename_i hok
      have := sum_upd_mem b.owed w x ws hn hm
      have h0 := hok.2.1
      exact ⟨hn, fun v hv => by dsimp only; rw [keep w _ hm v hv]; exact hz v hv, by dsimp only; omega⟩
    · exact ⟨hn, hz, hs⟩
  | recallIdle w =>
    have hm := hw w rfl
    simp only [bstep]; split
    · have := sum_upd_mem b.owed w 0 ws hn hm
      exact ⟨hn, fun v hv => by dsimp only; rw [keep w _ hm v hv]; exact hz v hv, by dsimp only; omega⟩
    · exact ⟨hn, hz, hs⟩
  | fraud w =>
    have hm := hw w rfl
    simp only [bstep]; split
    · have := sum_upd_mem b.owed w 0 ws hn hm
      exact ⟨hn, fun v hv => by dsimp only; rw [keep w _ hm v hv]; exact hz v hv, by dsimp only; omega⟩
    · exact ⟨hn, hz, hs⟩
  | active w => exact ⟨hn, hz, hs⟩
  | day => exact ⟨hn, hz, hs⟩

/-- **The outstanding total is exactly the sum of the debts**, over any events
naming wallets of `ws`; so each debt is at most the total, and the book's
subtraction guards (debt ≤ outstanding) never refuse an event. -/
theorem out_eq_sum_owed (R : LoanRules) (R0 : Nat) (ws : List Nat) (hn : ws.Nodup) (evs : List BEv)
    (hw : ∀ ev ∈ evs, ∀ w, ev.wallet = some w → w ∈ ws) :
    (brun R (Book.init R0) evs).out = (ws.map (brun R (Book.init R0) evs).owed).sum ∧
    ∀ w, (brun R (Book.init R0) evs).owed w ≤ (brun R (Book.init R0) evs).out := by
  have : ∀ (evs : List BEv) (b : Book), (∀ ev ∈ evs, ∀ w, ev.wallet = some w → w ∈ ws) →
      SumInv ws b → SumInv ws (brun R b evs) := by
    intro evs
    induction evs with
    | nil => intro b _ h; exact h
    | cons ev evs ih =>
      intro b hw h
      exact ih _ (fun e he => hw e (List.mem_cons_of_mem _ he))
        (bstep_sumInv R ws b ev (hw ev (List.mem_cons_self ..)) h)
  have hi := this evs (Book.init R0) hw ⟨hn, fun _ _ => rfl, (sum_map_zero ws).symm⟩
  refine ⟨hi.2.2, fun w => ?_⟩
  by_cases hm : w ∈ ws
  · rw [hi.2.2]; exact le_sum_of_mem _ w ws hm
  · rw [hi.2.1 w hm]; exact Nat.zero_le _

/-- An unguarded reward would break the cap: with 300 out against a reserve
of 1,000 (exactly 30%), paying a 500 reward leaves 300 against 500 (60%). So
the book pays a reward only if the cap still holds after it; while loans sit
at the cap, rewards wait for repayments or recalls. -/
theorem unguarded_reward_breaks_cap :
    300 ≤ capOf 3000 1000 ∧ ¬ 300 ≤ capOf 3000 (1000 - 500) := by decide

/-! ### 8.3 The book on the ledger

Each book event is a short sequence of ledger operations: a bounty is the
reserve's reward and then the repayment; issuing is a loan; recall and fraud
return or burn what was owed. Run through the ledger they move the reserve,
the lent UNB and the burned exactly as the book records. -/

def BEv.toOps (R : LoanRules) (b : Book) : BEv → List LLOp
  | .bounty w r => if bountyOK R b w r then [.base (.reward r), .repay (repayPart b w r)] else []
  | .issue w x => if issueOK R b w x then [.lend x] else []
  | .recallIdle w => if recallOK R b w then [.recallLoan (b.owed w)] else []
  | .fraud w => if b.owed w ≤ b.out then [.burnLoan (b.owed w)] else []
  | _ => []

theorem book_on_ledger (R : LoanRules) (b : Book) (l : LSupply) (ev : BEv)
    (hr : l.s.reserve = b.reserve) (hl : l.lent = b.out) (hb : l.loanBurned = b.loanBurned) :
    (llrun l (ev.toOps R b)).s.reserve = (bstep R b ev).reserve ∧
    (llrun l (ev.toOps R b)).lent = (bstep R b ev).out ∧
    (llrun l (ev.toOps R b)).loanBurned = (bstep R b ev).loanBurned ∧
    rewardsPaidL l (ev.toOps R b) + b.rewards = (bstep R b ev).rewards := by
  cases ev with
  | bounty w r =>
    simp only [BEv.toOps, bstep]; split
    · rename_i hok
      obtain ⟨h1, h2, -⟩ := hok
      have hp : repayPart b w r ≤ b.owed w := Nat.min_le_right _ _
      have hpr : repayPart b w r ≤ r := Nat.min_le_left _ _
      have g1 : r ≤ l.s.reserve := by omega
      simp only [llrun, rewardsPaidL, List.foldl_cons, List.foldl_nil, llstep, lstep, rewardByL,
        rewardBy, g1, ↓reduceIte]
      have g2 : repayPart b w r ≤ l.lent ∧ repayPart b w r ≤ l.s.indexers + r := ⟨by omega, by omega⟩
      simp only [g2, and_self, ↓reduceIte]
      refine ⟨by omega, by omega, hb, by omega⟩
    · simp [llrun, rewardsPaidL, hr, hl, hb]
  | issue w x =>
    simp only [BEv.toOps, bstep]; split
    · rename_i hok
      have g : x ≤ l.s.reserve := by have := hok.2.2.1; omega
      simp only [llrun, rewardsPaidL, List.foldl_cons, List.foldl_nil, llstep, g, ↓reduceIte,
        rewardByL]
      refine ⟨by omega, by omega, hb, by omega⟩
    · simp [llrun, rewardsPaidL, hr, hl, hb]
  | recallIdle w =>
    simp only [BEv.toOps, bstep]; split
    · rename_i hok
      have g : b.owed w ≤ l.lent := by have := hok.2; omega
      simp only [llrun, rewardsPaidL, List.foldl_cons, List.foldl_nil, llstep, g, ↓reduceIte,
        rewardByL]
      refine ⟨by omega, by omega, hb, by omega⟩
    · simp [llrun, rewardsPaidL, hr, hl, hb]
  | fraud w =>
    simp only [BEv.toOps, bstep]; split
    · rename_i hok
      have g : b.owed w ≤ l.lent := by omega
      simp only [llrun, rewardsPaidL, List.foldl_cons, List.foldl_nil, llstep, g, ↓reduceIte,
        rewardByL]
      refine ⟨by omega, by omega, by omega, by omega⟩
    · simp [llrun, rewardsPaidL, hr, hl, hb]
  | active w => simp [BEv.toOps, bstep, llrun, rewardsPaidL, hr, hl, hb]
  | day => simp [BEv.toOps, bstep, llrun, rewardsPaidL, hr, hl, hb]

/-! ## 9. Builders UNB and Unbrowse's own UNB (proposed 27 Oct 2026; re-read by spec §65, 29 Oct 2026)

Two accounts. The **earmarked** part is, since spec §65, the **builders
allocation** (30% of supply, proposed): nobody owns it, and it exists to reach
indexers. It leaves only as a bounty reward to an indexer or by handing a
bonded seat over to one (the bond becomes the new holder's); a fraud proof
against such a seat burns its bond, as for any seat. The **own** part is
**Unbrowse's allocation** (40% of supply): a part `tge` unlocked at the token
launch, the rest vesting like the old treasury (`Unb.treasuryVested`: a cliff,
then linear); it may be released, to the pool or to anyone, only as it
unlocks (`unlockSched`). Other wallets trade, bond and burn as in section 1.
No operation moves UNB into the earmarked part. The names `em`, `own`,
`earmarked` are kept from the 27 Oct proposal. -/

structure ESupply where
  em : Nat          -- earmarked, free
  emBonded : Nat    -- earmarked, bonded in the founder's seats
  own : Nat         -- the founder's own, not yet released
  released : Nat    -- released from own so far (a counter, not an account)
  pool : Nat
  indexers : Nat    -- every other wallet
  bonded : Nat      -- their bonds
  burned : Nat
  now : Nat         -- month
deriving Repr, DecidableEq

def ESupply.earmarked (e : ESupply) : Nat := e.em + e.emBonded
def ESupply.total (e : ESupply) : Nat :=
  e.em + e.emBonded + e.own + e.pool + e.indexers + e.bonded + e.burned

/-- The own part's unlock: `tge` at the token launch, then `total` vesting
over `cliff` and `dur` months (spec §65: 10% and 30% of supply, 12 and 36). -/
structure Vest where
  tge : Nat
  total : Nat
  cliff : Nat
  dur : Nat
deriving Repr

/-- What the own part may have released by month `t`: the TGE part plus what
has vested (`Unb.treasuryVested`). -/
def unlockSched (V : Vest) (t : Nat) : Nat := V.tge + treasuryVested V.total V.cliff V.dur t

inductive EOp
  | emReward (x : Nat)     -- earmarked → an indexer: a bounty reward
  | emLock (x : Nat)       -- earmarked → a founder seat (still earmarked)
  | emUnlock (x : Nat)     -- a founder seat → earmarked free
  | emHandover (x : Nat)   -- a founder seat handed to an indexer: its bond becomes theirs
  | emForfeit (x : Nat)    -- fraud proof against a founder seat: its bond burns
  | ownSell (x : Nat)      -- own → pool, as vested
  | ownGive (x : Nat)      -- own → an indexer, as vested
  | buy (x : Nat) | sell (x : Nat) | burnFee (x : Nat)
  | lock (x : Nat) | unlock (x : Nat) | forfeit (x : Nat)
  | tick                   -- a month passes
deriving Repr

def ownOK (V : Vest) (e : ESupply) (x : Nat) : Prop :=
  x ≤ e.own ∧ e.released + x ≤ unlockSched V e.now

instance (V : Vest) (e : ESupply) (x : Nat) : Decidable (ownOK V e x) := by
  unfold ownOK; exact inferInstance

def estep (V : Vest) (e : ESupply) : EOp → ESupply
  | .emReward x => if x ≤ e.em then { e with em := e.em - x, indexers := e.indexers + x } else e
  | .emLock x => if x ≤ e.em then { e with em := e.em - x, emBonded := e.emBonded + x } else e
  | .emUnlock x => if x ≤ e.emBonded then { e with emBonded := e.emBonded - x, em := e.em + x } else e
  | .emHandover x => if x ≤ e.emBonded then { e with emBonded := e.emBonded - x, bonded := e.bonded + x } else e
  | .emForfeit x => if x ≤ e.emBonded then { e with emBonded := e.emBonded - x, burned := e.burned + x } else e
  | .ownSell x => if ownOK V e x then
      { e with own := e.own - x, released := e.released + x, pool := e.pool + x } else e
  | .ownGive x => if ownOK V e x then
      { e with own := e.own - x, released := e.released + x, indexers := e.indexers + x } else e
  | .buy x => if x ≤ e.pool then { e with pool := e.pool - x, indexers := e.indexers + x } else e
  | .sell x => if x ≤ e.indexers then { e with indexers := e.indexers - x, pool := e.pool + x } else e
  | .burnFee x => if x ≤ e.pool then { e with pool := e.pool - x, burned := e.burned + x } else e
  | .lock x => if x ≤ e.indexers then { e with indexers := e.indexers - x, bonded := e.bonded + x } else e
  | .unlock x => if x ≤ e.bonded then { e with bonded := e.bonded - x, indexers := e.indexers + x } else e
  | .forfeit x => if x ≤ e.bonded then { e with bonded := e.bonded - x, burned := e.burned + x } else e
  | .tick => { e with now := e.now + 1 }

def erun (V : Vest) (e : ESupply) (ops : List EOp) : ESupply := ops.foldl (estep V) e

/-- Earmarked UNB that a step hands to indexers (rewards and seat handovers). -/
def emToIndexers (e : ESupply) : EOp → Nat
  | .emReward x => if x ≤ e.em then x else 0
  | .emHandover x => if x ≤ e.emBonded then x else 0
  | _ => 0

/-- Earmarked UNB that a step burns (fraud proof against a founder seat). -/
def emBurnedBy (e : ESupply) : EOp → Nat
  | .emForfeit x => if x ≤ e.emBonded then x else 0
  | _ => 0

/-- What a step puts in the pool, by source: other wallets' sells, and the
founder's own vested UNB. -/
def poolFromWallets (e : ESupply) : EOp → Nat
  | .sell x => if x ≤ e.indexers then x else 0
  | _ => 0

def poolFromOwn (V : Vest) (e : ESupply) : EOp → Nat
  | .ownSell x => if ownOK V e x then x else 0
  | _ => 0

def poolOutBy (e : ESupply) : EOp → Nat
  | .buy x | .burnFee x => if x ≤ e.pool then x else 0
  | _ => 0

theorem estep_total (V : Vest) (e : ESupply) (op : EOp) : (estep V e op).total = e.total := by
  cases op <;> simp only [estep] <;> (try split) <;> (try simp only [ownOK] at *) <;> simp only [ESupply.total] <;> omega

theorem erun_total (V : Vest) (ops : List EOp) : ∀ e : ESupply, (erun V e ops).total = e.total := by
  induction ops with
  | nil => intro e; rfl
  | cons op ops ih => intro e; simp only [erun, List.foldl_cons] at *; rw [ih, estep_total]

/-- Each step: earmarked after + what went to indexers + what burned =
earmarked before. -/
theorem estep_earmarked (V : Vest) (e : ESupply) (op : EOp) :
    (estep V e op).earmarked + emToIndexers e op + emBurnedBy e op = e.earmarked := by
  cases op <;> simp only [estep, emToIndexers, emBurnedBy] <;> (try split) <;>
    simp only [ESupply.earmarked] <;> omega

/-- Each step: pool after + what left it = pool before + what wallets sold +
what the founder's own part sold. -/
theorem estep_pool (V : Vest) (e : ESupply) (op : EOp) :
    (estep V e op).pool + poolOutBy e op = e.pool + poolFromWallets e op + poolFromOwn V e op := by
  cases op <;> simp only [estep, poolOutBy, poolFromWallets, poolFromOwn] <;> (try split) <;>
    (try simp only [ownOK] at *) <;> (try dsimp only) <;> omega

/-- **No step moves earmarked UNB and fills the pool**: a step that lowers
the earmarked part leaves the pool as it was, and a step that adds to the pool
leaves the earmarked part as it was. -/
theorem earmark_never_to_pool (V : Vest) (e : ESupply) (op : EOp) :
    ((estep V e op).earmarked < e.earmarked → (estep V e op).pool = e.pool) ∧
    (e.pool < (estep V e op).pool → (estep V e op).earmarked = e.earmarked) := by
  have h1 := estep_earmarked V e op
  have h2 := estep_pool V e op
  have hd : emToIndexers e op + emBurnedBy e op = 0 ∨
      poolFromWallets e op + poolFromOwn V e op + poolOutBy e op = 0 := by
    cases op <;> simp [emToIndexers, emBurnedBy, poolFromWallets, poolFromOwn, poolOutBy]
  omega

def emToIndexersTotal (V : Vest) : ESupply → List EOp → Nat
  | _, [] => 0
  | e, op :: ops => emToIndexers e op + emToIndexersTotal V (estep V e op) ops

def emBurnedTotal (V : Vest) : ESupply → List EOp → Nat
  | _, [] => 0
  | e, op :: ops => emBurnedBy e op + emBurnedTotal V (estep V e op) ops

def poolInTotal (V : Vest) : ESupply → List EOp → Nat × Nat
  | _, [] => (0, 0)
  | e, op :: ops =>
    let r := poolInTotal V (estep V e op) ops
    (poolFromWallets e op + r.1, poolFromOwn V e op + r.2)

def poolOutTotal (V : Vest) : ESupply → List EOp → Nat
  | _, [] => 0
  | e, op :: ops => poolOutBy e op + poolOutTotal V (estep V e op) ops

/-- **The earmarked part only decreases, and only to indexers** (or burned
on a fraud proof against a founder seat): over any sequence, earmarked at
the end + everything handed to indexers + everything burned = earmarked at
the start. -/
theorem earmarked_only_to_indexers (V : Vest) (ops : List EOp) : ∀ e : ESupply,
    (erun V e ops).earmarked + emToIndexersTotal V e ops + emBurnedTotal V e ops = e.earmarked := by
  induction ops with
  | nil => intro e; simp [erun, emToIndexersTotal, emBurnedTotal]
  | cons op ops ih =>
    intro e
    have h1 := estep_earmarked V e op
    have h2 := ih (estep V e op)
    simp only [erun, List.foldl_cons, emToIndexersTotal, emBurnedTotal] at *
    omega

theorem earmarked_never_grows (V : Vest) (ops : List EOp) (e : ESupply) :
    (erun V e ops).earmarked ≤ e.earmarked := by
  have := earmarked_only_to_indexers V ops e; omega

/-- **The pool never receives earmarked UNB**: over any sequence, everything
the pool received came from other wallets' sells or the founder's own vested
UNB: pool at the end + what left it = pool at the start + wallets' sells +
own sells. -/
theorem pool_never_from_earmarked (V : Vest) (ops : List EOp) : ∀ e : ESupply,
    (erun V e ops).pool + poolOutTotal V e ops
      = e.pool + (poolInTotal V e ops).1 + (poolInTotal V e ops).2 := by
  induction ops with
  | nil => intro e; simp [erun, poolOutTotal, poolInTotal]
  | cons op ops ih =>
    intro e
    have h1 := estep_pool V e op
    have h2 := ih (estep V e op)
    simp only [erun, List.foldl_cons, poolOutTotal, poolInTotal] at *
    omega

/-- The own part's invariant: own + released = its allocation (TGE part plus
vesting part), and released ≤ what has unlocked. -/
def OwnInv (V : Vest) (e : ESupply) : Prop :=
  e.own + e.released = V.tge + V.total ∧ e.released ≤ unlockSched V e.now

theorem estep_own (V : Vest) (e : ESupply) (op : EOp) (h : OwnInv V e) : OwnInv V (estep V e op) := by
  obtain ⟨h1, h2⟩ := h
  cases op with
  | ownSell x =>
    simp only [estep]; split
    · rename_i hok
      have := hok.1
      exact ⟨by dsimp only; omega, hok.2⟩
    · exact ⟨h1, h2⟩
  | ownGive x =>
    simp only [estep]; split
    · rename_i hok
      have := hok.1
      exact ⟨by dsimp only; omega, hok.2⟩
    · exact ⟨h1, h2⟩
  | tick =>
    refine ⟨h1, ?_⟩
    simp only [unlockSched, estep] at h2 ⊢
    have := vest_monotone V.total V.cliff V.dur e.now (e.now + 1) (Nat.le_succ _)
    omega
  | _ x => simp only [estep]; split <;> exact ⟨h1, h2⟩

theorem erun_own (V : Vest) (ops : List EOp) : ∀ e : ESupply, OwnInv V e → OwnInv V (erun V e ops) := by
  induction ops with
  | nil => intro e h; exact h
  | cons op ops ih => intro e h; exact ih _ (estep_own V e op h)

/-- **Unbrowse's own part follows its unlock schedule**: starting with
nothing released, over any sequence, what has been released is at most what
has unlocked (`unlockSched`: the TGE part plus `Unb.treasuryVested`), never
more than its allocation, and before the cliff never more than the TGE part
(`vest_zero_before_cliff`). -/
theorem own_released_le_vested (V : Vest) (ops : List EOp) (e : ESupply)
    (h0 : e.own = V.tge + V.total) (hr : e.released = 0) :
    (erun V e ops).released ≤ unlockSched V (erun V e ops).now ∧
    (erun V e ops).released ≤ V.tge + V.total ∧
    ((erun V e ops).now < V.cliff → (erun V e ops).released ≤ V.tge) := by
  have h := erun_own V ops e ⟨by omega, by rw [hr]; exact Nat.zero_le _⟩
  refine ⟨h.2, by have := h.1; omega, fun hc => ?_⟩
  have := vest_zero_before_cliff V.total V.cliff V.dur _ hc
  have := h.2; simp only [unlockSched] at this; omega

/-- Nothing moves UNB into the earmarked part, and the founder's own part
never receives either. -/
theorem founder_parts_never_receive (V : Vest) (e : ESupply) (op : EOp) :
    (estep V e op).earmarked ≤ e.earmarked ∧ (estep V e op).own ≤ e.own := by
  cases op <;> simp only [estep] <;> (try split) <;> simp only [ESupply.earmarked] <;> omega

/-- Burned only grows here too. -/
theorem estep_burned (V : Vest) (e : ESupply) (op : EOp) : e.burned ≤ (estep V e op).burned := by
  cases op <;> simp only [estep] <;> (try split) <;> (try dsimp only) <;> omega

/-- A launch allocation split: `earmarkBps` of it earmarked, the rest own.
Generic; since spec §65 no insider line is split this way (under spec §68 the
indexer-seeding part sits inside the minting and rewards line). -/
def splitFounder (F earmarkBps : Nat) : Nat × Nat := (F * earmarkBps / 10000, F - F * earmarkBps / 10000)

theorem splitFounder_total (F b : Nat) (h : b ≤ 10000) :
    (splitFounder F b).1 + (splitFounder F b).2 = F := by
  have := share_le F b h; simp only [splitFounder]; omega

/-! ## 10. Adopted 28 Oct 2026 (spec §50)

Four rules.
(a) A wallet takes a holder seat only with its full bond posted; listing needs
none, so the zero-stake start (§38.3) stays for listing.
(b) Retired by spec §65 (29 Oct 2026): the founder's remaining 41% was all
earmarked, with an own part of zero. Unbrowse now owns 40% outright, unlocked
on a schedule (section 12); the builders allocation is a separate line.
(c) Onboarding spends at most a daily budget, and at most a lifetime cap, of
the reserve.
(d) Withholding holders leave the ring for 1, 2, 4, 8, 16, then 32 epochs per
offence (§38.4). A set that withholds a route is replaced at the next epoch
boundary, so the route is down only while each offence is detected (`L`
epochs) and the set is back on the ring. -/

/-! ### 10.1 Seats need the full bond -/

def sumN : List Nat → Nat
  | [] => 0
  | b :: l => b + sumN l

/-- A seat needs the full bond (`floor ≤ bond`), and the join price is never
below the floor (`joinPrice_ge_floor`). -/
def seatOK (floor bond : Nat) : Prop := floor ≤ bond

/-- **Every seat holder has at least the floor at stake**: m seat holders hold
at least m × floor between them, all of it forfeitable for provable fraud.
This is what the attack costs price (`sybil_bonds_cost`). -/
theorem seats_stake_ge (floor : Nat) :
    ∀ bonds : List Nat, (∀ b ∈ bonds, seatOK floor b) → bonds.length * floor ≤ sumN bonds
  | [], _ => by simp [sumN]
  | b :: l, h => by
    have hb : floor ≤ b := h b List.mem_cons_self
    have ih := seats_stake_ge floor l (fun c hc => h c (List.mem_cons_of_mem b hc))
    simp only [List.length_cons, Nat.succ_mul, sumN]
    omega

/-! ### 10.2 Retired by spec §65 (29 Oct 2026): `full_earmark_own_zero` and `full_earmark_releases_nothing` -/

/-! ### 10.3 Onboarding budgets -/

/-- One day's onboarding spend: what is wanted, at most the daily budget, what
the lifetime cap leaves, and what the reserve holds. -/
def onboardDay (budget cap spent reserve want : Nat) : Nat :=
  min want (min budget (min (cap - spent) reserve))

/-- Days of onboarding: returns (spent, reserve left). -/
def onboardRun (budget cap : Nat) : Nat × Nat → List Nat → Nat × Nat
  | sr, [] => sr
  | (s, r), w :: ws =>
    onboardRun budget cap (s + onboardDay budget cap s r w, r - onboardDay budget cap s r w) ws

theorem onboard_day_le_budget (budget cap spent reserve want : Nat) :
    onboardDay budget cap spent reserve want ≤ budget := by
  simp only [onboardDay]; omega

/-- **Onboarding never spends more than its lifetime cap, and never more than
the reserve held**: spent + left is conserved and spent stays under the cap. -/
theorem onboard_within_cap (budget cap : Nat) :
    ∀ (ws : List Nat) (s r : Nat), s ≤ cap →
      (onboardRun budget cap (s, r) ws).1 ≤ cap ∧
      (onboardRun budget cap (s, r) ws).1 + (onboardRun budget cap (s, r) ws).2 = s + r
  | [], s, r, h => by simp [onboardRun]; exact h
  | w :: ws, s, r, h => by
    simp only [onboardRun]
    have hd : onboardDay budget cap s r w ≤ cap - s ∧ onboardDay budget cap s r w ≤ r := by
      simp only [onboardDay]; omega
    have := onboard_within_cap budget cap ws (s + onboardDay budget cap s r w)
      (r - onboardDay budget cap s r w) (by omega)
    omega

/-! ### 10.4 Removing withholding holders -/

/-- Epochs off the ring for the k-th offence (counting from 0): 1, 2, 4, 8,
16, then 32. -/
def penalty (k : Nat) : Nat := min (2 ^ k) 32

theorem penalty_pos (k : Nat) : 1 ≤ penalty k := by
  have := Nat.one_le_two_pow (n := k); simp only [penalty]; omega

theorem penalty_le (k : Nat) : penalty k ≤ 32 := by simp only [penalty]; omega

/-- Epochs a withholding set keeps a route down within `n` epochs, from its
k-th offence, when each offence takes `L` epochs to detect (`f` is fuel; `n`
is enough). -/
def downF : Nat → Nat → Nat → Nat → Nat
  | 0, _, _, _ => 0
  | f + 1, k, L, n => if n ≤ L then n else L + downF f (k + 1) L (n - L - penalty k)

def downEpochs (L n : Nat) : Nat := downF n 0 L n

theorem downF_le : ∀ (f k L n : Nat), downF f k L n ≤ n
  | 0, _, _, _ => by simp [downF]
  | f + 1, k, L, n => by
    simp only [downF]
    split
    · omega
    · have := downF_le f (k + 1) L (n - L - penalty k)
      have := penalty_pos k
      omega

/-- A route is never down longer than the window. -/
theorem downEpochs_le (L n : Nat) : downEpochs L n ≤ n := downF_le n 0 L n

/-- **A withholding set keeps a route down 5 of 30 epochs** when detection
takes one epoch, 10 when it takes two, 15 at three, 23 at seven. Over a year
(365 epochs): 15, 30, 45 and 91. -/
theorem down_month : downEpochs 1 30 = 5 ∧ downEpochs 2 30 = 10 ∧ downEpochs 3 30 = 15 ∧
    downEpochs 7 30 = 23 := by decide

theorem down_year : downEpochs 1 365 = 15 ∧ downEpochs 2 365 = 30 ∧ downEpochs 3 365 = 45 ∧
    downEpochs 7 365 = 91 := by decide

/-! ## 11. Serving is a market (spec §51, 28 October 2026)

No assigned holder sets and no key shares. Each entry is served by its
contributor or the hosts it chooses; the 5% serving share goes to the node
that served a passed line. A failed line under the refund right pays only that
5%, and it is burned: nobody is paid for a failure, and claiming one still
costs the payer. An entry that serves nothing is off the ranking for 1, 2, 4
… 32 epochs (the schedule of section 10.4, `downEpochs`), and a dark default
entry loses the default once its failures pull its rate below a challenger's
bound by δ. -/

/-- What a payer pays on a failed line: with the refund right, the serving
share only; without it, the whole price. -/
def failedLineCost (right : Bool) (p : Nat) : Nat := if right then Unb.holderShare p else p

/-- What the serving node is paid on a failed line under the refund right:
nothing; the serving share is burned. -/
def failedLineServer (right : Bool) (p : Nat) : Nat := if right then 0 else Unb.holderShare p

/-- **Failing is never free and never pays the server**: under the refund
right a failed line costs the payer exactly the 5% serving share (rounded
down), and the server gets nothing from it. -/
theorem failed_line_pays_nobody (p : Nat) :
    failedLineCost true p = p / 20 ∧ failedLineServer true p = 0 := by
  simp [failedLineCost, failedLineServer, Unb.holderShare]; omega

/-- **Paying yourself when you serve your own route**: since §51 the
contributor usually serves its own entry, so a self-payer owning the route
gets the serving share back too (`ownsHolders` in `Unb.selfPayGain` is now
"owns the server"). It still loses at least 40% of every fake fee on a site it
doesn't own, and at least 10% owning the site as well (`Unb.wash_own_site_holders`). -/
theorem wash_route_and_server (p : Nat) :
    5 * Unb.selfPayGain p false false true ≤ -(2 * p : Int) := by
  have := Unb.split_conserves p
  have : 20 * (Unb.contribShare p + Unb.holderShare p) ≤ 12 * p := by
    unfold Unb.contribShare Unb.holderShare; omega
  simp [Unb.selfPayGain]; omega

/-- Failures never raise an entry's shrunk rate (with at least one use or
pseudo-use; at zero, `n / 0 = 0` in Lean). -/
theorem failures_lower_rate (c p u f : Nat) (h : 0 < u + c) :
    shrunkRate c p (u + f) ≤ shrunkRate c p u := by
  unfold shrunkRate
  exact Nat.div_le_div_left (by omega) h

/-- **A dark default entry loses the default**: if its passes `p` over
`u + f` uses (f of them failures while it served nothing) give a shrunk rate
whose gap to the challenger's bound exceeds δ, the challenger switches in.
Concretely: once `p · 10000 < (L − δ) · (u + f + c)`, where `L` is the
challenger's bound, which every further failure of the incumbent only helps
(`failures_lower_rate`). -/
theorem dark_incumbent_loses (lcb : Nat → Nat → Nat) (c p u f δ : Nat) (us : List Use)
    (h : p * 10000 < (lcb (countedPasses us) (countedUses us) - δ) * (u + f + c)) :
    switches lcb (shrunkRate c p (u + f)) δ us = true := by
  have hpos : 0 < u + f + c := by
    rcases Nat.eq_zero_or_pos (u + f + c) with h0 | h0
    · rw [h0, Nat.mul_zero] at h; omega
    · exact h0
  have hlt : shrunkRate c p (u + f) < lcb (countedPasses us) (countedUses us) - δ := by
    unfold shrunkRate
    rw [show u + f + c = u + f + c from rfl] at h
    exact (Nat.div_lt_iff_lt_mul hpos).2 h
  simp only [switches, decide_eq_true_eq]
  omega

/-- With a fixed challenger bound above δ, enough failures always suffice:
for every incumbent record there is a number of failures after which the
challenger switches in. -/
theorem dark_incumbent_eventually_loses (lcb : Nat → Nat → Nat) (c p u δ : Nat) (us : List Use)
    (hL : δ < lcb (countedPasses us) (countedUses us)) :
    ∃ f, switches lcb (shrunkRate c p (u + f)) δ us = true := by
  refine ⟨p * 10000 + 1, dark_incumbent_loses lcb c p u _ δ us ?_⟩
  have : 1 ≤ lcb (countedPasses us) (countedUses us) - δ := by omega
  have h2 : p * 10000 + 1 ≤ (lcb (countedPasses us) (countedUses us) - δ) * (p * 10000 + 1) :=
    Nat.le_mul_of_pos_left _ (by omega)
  have h3 : (lcb (countedPasses us) (countedUses us) - δ) * (p * 10000 + 1)
      ≤ (lcb (countedPasses us) (countedUses us) - δ) * (u + (p * 10000 + 1) + c) :=
    Nat.mul_le_mul_left _ (by omega)
  omega

/-! ## 12. The launch allocation (spec §68, 29 Oct 2026; replaces the §65 and §66 numbers)

Spec §68 replaces Unbrowse's 40% (10% at TGE, 30% vesting from a 12-month
cliff), the 20% rewards reserve, the 30% builders allocation and the 10%
liquidity line with the split agreed with the launch partner: minting
and rewards 10% (locked in the utility contract; it also pays indexer seeding,
and holds what section 9 calls the earmarked part and what sections 3 to 5 call
the reserve), treasury 5% (locked 3 months) and 10% (locked 6 months), team 8%
(locked 3 months), and the other 67% the public launch pool (proposed). There
is no airdrop and nothing unlocks at TGE. Shares are basis points. Unbrowse's
own lines are team and treasury, 23% in all. A lock of `L` months is a `Vest`
with TGE part 0, cliff `L - 1` and duration 1: nothing before month `L`, all of
it at month `L`. -/

/-- **Unbrowse's unlocked amount never exceeds its schedule**: over any
sequence of operations, what a line has released is at most its TGE part
plus what has vested by the current month. Holds for each of the team and
treasury lines. -/
theorem unbrowse_released_le_schedule (V : Vest) (ops : List EOp) (e : ESupply)
    (h0 : e.own = V.tge + V.total) (hr : e.released = 0) :
    (erun V e ops).released ≤ unlockSched V (erun V e ops).now :=
  (own_released_le_vested V ops e h0 hr).1

/-- **A line never releases more than its allocation** of `bps` basis points. -/
theorem unbrowse_le_allocation (S bps : Nat) (V : Vest) (ops : List EOp) (e : ESupply)
    (hV : V.tge + V.total = S * bps / 10000)
    (h0 : e.own = V.tge + V.total) (hr : e.released = 0) :
    (erun V e ops).released ≤ S * bps / 10000 := by
  have := (own_released_le_vested V ops e h0 hr).2.1; omega

/-- **At most 10% of supply is liquid from a line at TGE, and until its
cliff**: with the TGE part at `tgeBps ≤ 1000` basis points of supply `S`,
whatever the line has released at any month before the cliff, the TGE month
included, is at most ⌊S · 1000 / 10000⌋. Under §68 every insider line has a
TGE part of 0 (`locked_releases_nothing`). -/
theorem tge_liquid_le_tenth (S tgeBps : Nat) (V : Vest) (ops : List EOp) (e : ESupply)
    (hb : tgeBps ≤ 1000) (ht : V.tge = S * tgeBps / 10000)
    (h0 : e.own = V.tge + V.total) (hr : e.released = 0)
    (hc : (erun V e ops).now < V.cliff) :
    (erun V e ops).released ≤ S * 1000 / 10000 := by
  have h := (own_released_le_vested V ops e h0 hr).2.2 hc
  have : S * tgeBps / 10000 ≤ S * 1000 / 10000 :=
    Nat.div_le_div_right (Nat.mul_le_mul_left _ hb)
  omega

/-- A lock has vested nothing through its cliff month. -/
theorem lock_sched_zero (V : Vest) (ht : V.tge = 0) (hd : V.dur = 1) (t : Nat)
    (hc : t ≤ V.cliff) : unlockSched V t = 0 := by
  simp only [unlockSched, treasuryVested, ht, hd]
  by_cases h : t < V.cliff
  · simp [h]
  · have : t - V.cliff = 0 := by omega
    simp [h, this]

/-- **A locked line releases nothing before its lock ends**: a line with no
TGE part, cliff `L - 1` and duration 1 has released 0 UNB at every month up to
`L - 1`, under any sequence of operations. -/
theorem locked_releases_nothing (V : Vest) (ops : List EOp) (e : ESupply)
    (ht : V.tge = 0) (hd : V.dur = 1)
    (h0 : e.own = V.tge + V.total) (hr : e.released = 0)
    (hc : (erun V e ops).now ≤ V.cliff) :
    (erun V e ops).released = 0 := by
  have h := (own_released_le_vested V ops e h0 hr).1
  rw [lock_sched_zero V ht hd _ hc] at h
  omega

/-- The team: 80M (8%) locked 3 months. -/
def teamVest : Vest := { tge := 0, total := 80000000, cliff := 2, dur := 1 }
/-- Treasury tranche 1: 50M (5%) locked 3 months. -/
def treasury1Vest : Vest := { tge := 0, total := 50000000, cliff := 2, dur := 1 }
/-- Treasury tranche 2: 100M (10%) locked 6 months. -/
def treasury2Vest : Vest := { tge := 0, total := 100000000, cliff := 5, dur := 1 }

/-- **The adopted schedules' values**: the team has nothing through month 2
and 80M from month 3; treasury tranche 1 nothing through month 2 and 50M from
month 3; tranche 2 nothing through month 5 and 100M from month 6. -/
theorem launch_schedule_values :
    unlockSched teamVest 0 = 0 ∧ unlockSched teamVest 2 = 0 ∧
    unlockSched teamVest 3 = 80000000 ∧ unlockSched teamVest 48 = 80000000 ∧
    unlockSched treasury1Vest 2 = 0 ∧ unlockSched treasury1Vest 3 = 50000000 ∧
    unlockSched treasury2Vest 5 = 0 ∧ unlockSched treasury2Vest 6 = 100000000 ∧
    unlockSched treasury2Vest 48 = 100000000 := by decide

/-- **Unbrowse's unlocked UNB by month** (team plus both treasury tranches):
nothing at TGE and through month 2, 130M (13% of supply) from month 3, all
230M (23%) from month 6. -/
theorem insiders_unlocked_values :
    unlockSched teamVest 0 + unlockSched treasury1Vest 0 + unlockSched treasury2Vest 0 = 0 ∧
    unlockSched teamVest 2 + unlockSched treasury1Vest 2 + unlockSched treasury2Vest 2 = 0 ∧
    unlockSched teamVest 3 + unlockSched treasury1Vest 3 + unlockSched treasury2Vest 3 = 130000000 ∧
    unlockSched teamVest 5 + unlockSched treasury1Vest 5 + unlockSched treasury2Vest 5 = 130000000 ∧
    unlockSched teamVest 6 + unlockSched treasury1Vest 6 + unlockSched treasury2Vest 6 = 230000000 ∧
    unlockSched teamVest 48 + unlockSched treasury1Vest 48 + unlockSched treasury2Vest 48 = 230000000 := by decide

/-- **The team releases nothing before month 3** and never more than its 8%. -/
theorem team_release_bounds (ops : List EOp) (e : ESupply)
    (h0 : e.own = 80000000) (hr : e.released = 0) :
    ((erun teamVest e ops).now ≤ 2 → (erun teamVest e ops).released = 0) ∧
    (erun teamVest e ops).released ≤ 1000000000 * 800 / 10000 :=
  ⟨fun hc => locked_releases_nothing teamVest ops e rfl rfl h0 hr hc,
   unbrowse_le_allocation 1000000000 800 teamVest ops e (by decide) h0 hr⟩

/-- **Treasury tranche 1 releases nothing before month 3** and never more than its 5%. -/
theorem treasury1_release_bounds (ops : List EOp) (e : ESupply)
    (h0 : e.own = 50000000) (hr : e.released = 0) :
    ((erun treasury1Vest e ops).now ≤ 2 → (erun treasury1Vest e ops).released = 0) ∧
    (erun treasury1Vest e ops).released ≤ 1000000000 * 500 / 10000 :=
  ⟨fun hc => locked_releases_nothing treasury1Vest ops e rfl rfl h0 hr hc,
   unbrowse_le_allocation 1000000000 500 treasury1Vest ops e (by decide) h0 hr⟩

/-- **Treasury tranche 2 releases nothing before month 6** and never more than its 10%. -/
theorem treasury2_release_bounds (ops : List EOp) (e : ESupply)
    (h0 : e.own = 100000000) (hr : e.released = 0) :
    ((erun treasury2Vest e ops).now ≤ 5 → (erun treasury2Vest e ops).released = 0) ∧
    (erun treasury2Vest e ops).released ≤ 1000000000 * 1000 / 10000 :=
  ⟨fun hc => locked_releases_nothing treasury2Vest ops e rfl rfl h0 hr hc,
   unbrowse_le_allocation 1000000000 1000 treasury2Vest ops e (by decide) h0 hr⟩

/-- **The four lines sum to the supply**: minting and rewards 1000, treasury
500 + 1000, team 800, public launch pool 6700 basis points; at
S = 1,000,000,000 the genesis amounts add up to S exactly. -/
theorem allocation_sums :
    1000 + 500 + 1000 + 800 + 6700 = 10000 ∧
    1000000000 * 1000 / 10000 + 1000000000 * 500 / 10000 + 1000000000 * 1000 / 10000 +
      1000000000 * 800 / 10000 + 1000000000 * 6700 / 10000 = 1000000000 := by decide

/-- **Rewards UNB released to indexers reaches only indexers**: section 9's
earmarked part, now the indexer part of the 10% rewards line, ends + what went
to indexers + what a fraud proof burned = what it started with (`earmarked_only_to_indexers`). -/
theorem builders_only_to_indexers (V : Vest) (ops : List EOp) (e : ESupply) :
    (erun V e ops).earmarked + emToIndexersTotal V e ops + emBurnedTotal V e ops = e.earmarked :=
  earmarked_only_to_indexers V ops e

/-- **Rewards UNB never fills the pool**: everything the pool receives is
other wallets' sells or Unbrowse's unlocked UNB (`pool_never_from_earmarked`),
and no single step both lowers the rewards line's indexer part and fills the pool
(`earmark_never_to_pool`). -/
theorem builders_never_to_pool (V : Vest) (ops : List EOp) (e : ESupply) :
    (erun V e ops).pool + poolOutTotal V e ops
      = e.pool + (poolInTotal V e ops).1 + (poolInTotal V e ops).2 ∧
    ∀ (e' : ESupply) (op : EOp),
      ((estep V e' op).earmarked < e'.earmarked → (estep V e' op).pool = e'.pool) :=
  ⟨pool_never_from_earmarked V ops e, fun e' op => (earmark_never_to_pool V e' op).1⟩

/-! ## 13. Failed calls are free, within a cap (spec §70, 31 October 2026)

A failed line pays nobody and costs its payer nothing while the payer's failed
lines over the window stay within `ρ·max(n, N)`: `ρ` is `rhoBps` basis points,
`n` its paid lines over the window and `N` = `minLines`. A failed line beyond
that pays as a passed line. No record is needed to fail for free; the floor `N`
bounds what a fresh identity can take. Replaces the earned refund right
(`Unb.refundRight`, spec §38 and §47.2) and the burned serving share of §51. -/

/-- Whether a payer with `lines` paid lines over the window, `failed` of them
marked failed (this one included), still fails for free. -/
def failFree (rhoBps minLines lines failed : Nat) : Bool :=
  decide (failed * 10000 ≤ rhoBps * max lines minLines)

/-- What a failed line of price `p` costs its payer. -/
def failCharge (rhoBps minLines lines failed p : Nat) : Nat :=
  if failFree rhoBps minLines lines failed then 0 else p

/-- Within the cap a failed line costs its payer nothing, so it pays nobody. -/
theorem free_failure_costs_nothing (rhoBps minLines lines failed p : Nat)
    (h : failFree rhoBps minLines lines failed = true) :
    failCharge rhoBps minLines lines failed p = 0 := by
  simp [failCharge, h]

/-- Over the cap a failed line pays in full, as a passed line: still served,
never banned. -/
theorem over_cap_failure_pays_in_full (rhoBps minLines lines failed p : Nat)
    (h : rhoBps * max lines minLines < failed * 10000) :
    failCharge rhoBps minLines lines failed p = p := by
  have hf : failFree rhoBps minLines lines failed = false := by
    simp [failFree]; omega
  simp [failCharge, hf]

/-- What a payer avoids by marking lines failed is at most `ρ` of
`max(n, N)` lines at full price. -/
theorem free_failures_bounded (rhoBps minLines lines failed p : Nat)
    (h : failFree rhoBps minLines lines failed = true) :
    failed * p * 10000 ≤ rhoBps * max lines minLines * p := by
  simp [failFree] at h
  have h3 : failed * p * 10000 = failed * 10000 * p := by
    rw [Nat.mul_assoc, Nat.mul_comm p 10000, ← Nat.mul_assoc]
  rw [h3]
  exact Nat.mul_le_mul_right _ h

/-- At the adopted numbers (25%, 20 lines) a fresh payer fails for free at
most 5 times before it has 20 paid lines, and never a 6th. -/
theorem fresh_payer_free_failures :
    (∀ lines, lines ≤ 20 → failFree 2500 20 lines 5 = true) ∧
    (∀ lines, lines ≤ 20 → failFree 2500 20 lines 6 = false) := by
  constructor
  · intro lines h
    have hm : max lines 20 = 20 := Nat.max_eq_right h
    simp [failFree, hm]
  · intro lines h
    have hm : max lines 20 = 20 := Nat.max_eq_right h
    simp [failFree, hm]

/-- Paying for more lines never takes free failures away. -/
theorem passed_lines_keep_free (rhoBps minLines lines failed k : Nat)
    (h : failFree rhoBps minLines lines failed = true) :
    failFree rhoBps minLines (lines + k) failed = true := by
  simp [failFree] at h ⊢
  have hm : max lines minLines ≤ max (lines + k) minLines := by
    simp only [Nat.max_def]; split <;> split <;> omega
  have := Nat.mul_le_mul_left rhoBps hm
  omega


/-! The false-fail gate on the free-failure cap (§70.1 item 2, R4.27, R4.29):
a server or contributor applying the gate grants a free failure only when the
contract's cap does and the payer's estimated false-fail rate `est` (basis
points; abstract) is at most τ. Replaces the gate on the refund right
(`gateRight`, §6.4), which is history. -/

def failGate (rhoBps minLines tauBps lines failed est : Nat) : Bool :=
  failFree rhoBps minLines lines failed && decide (est ≤ tauBps)

/-- What a failed line of price `p` costs a payer under the gate. -/
def gateCharge (rhoBps minLines tauBps lines failed est p : Nat) : Nat :=
  if failGate rhoBps minLines tauBps lines failed est then 0 else p

/-- **The gate never grants a free failure the contract's cap would not.** -/
theorem fail_gate_within_cap (rhoBps minLines tauBps lines failed est : Nat)
    (h : failGate rhoBps minLines tauBps lines failed est = true) :
    failFree rhoBps minLines lines failed = true := by
  simp only [failGate, Bool.and_eq_true] at h; exact h.1

/-- **The cap holds whatever the estimate says**: over the cap, a failed line
pays in full for every estimate, even an estimate of zero. -/
theorem fail_backstop_whatever_estimate (rhoBps minLines tauBps lines failed est p : Nat)
    (h : rhoBps * max lines minLines < failed * 10000) :
    gateCharge rhoBps minLines tauBps lines failed est p = p := by
  have : failFree rhoBps minLines lines failed = false := by
    simp [failFree]; omega
  simp [gateCharge, failGate, this]

/-- Above τ, a failed line pays in full. -/
theorem fail_over_tau_pays (rhoBps minLines tauBps lines failed est p : Nat)
    (h : tauBps < est) :
    gateCharge rhoBps minLines tauBps lines failed est p = p := by
  have : decide (est ≤ tauBps) = false := by simp; omega
  simp [gateCharge, failGate, this]
end UnbLaunch

/-! ## Axioms used by the main results: Lean's standard ones only, never sorryAx -/
#print axioms UnbLaunch.free_failures_bounded
#print axioms UnbLaunch.passed_lines_keep_free
#print axioms UnbLaunch.fail_gate_within_cap
#print axioms UnbLaunch.fail_backstop_whatever_estimate
#print axioms UnbLaunch.fail_over_tau_pays
#print axioms UnbLaunch.lrun_total
#print axioms UnbLaunch.lrun_burned
#print axioms UnbLaunch.circulating_grows_only_by_distribution
#print axioms UnbLaunch.reserve_outflow_le_allocation
#print axioms UnbLaunch.founder_share_nonincreasing
#print axioms UnbLaunch.genesis_total
#print axioms UnbLaunch.linear_mono
#print axioms UnbLaunch.front_mono
#print axioms UnbLaunch.demand_closed_form
#print axioms UnbLaunch.schedule_run
#print axioms UnbLaunch.closePrice_fall_le
#print axioms UnbLaunch.closePrice_eq_formula
#print axioms UnbLaunch.joinPrice_mono_joins
#print axioms UnbLaunch.closePrice_mono_frauds
#print axioms UnbLaunch.accepted_ge_bound
#print axioms UnbLaunch.buyCost_ge_nofee_bound
#print axioms UnbLaunch.buyCost_double
#print axioms UnbLaunch.sybil_bonds_cost
#print axioms UnbLaunch.split_buys_cost
#print axioms UnbLaunch.reserve_rewards_le_reserve
#print axioms UnbLaunch.reserve_day_le_budget
#print axioms UnbLaunch.builder_take_once_per_route
#print axioms UnbLaunch.only_first_report_revealed
#print axioms UnbLaunch.uncounted_uses_change_nothing
#print axioms UnbLaunch.passes_never_lose_switch
#print axioms UnbLaunch.shrunkRate_mono
#print axioms UnbLaunch.no_void_if_shape_differs
#print axioms UnbLaunch.backstop_whatever_estimate
#print axioms UnbLaunch.gate_failed_line_pays_holders
#print axioms UnbLaunch.unbOut_iff
#print axioms UnbLaunch.unbOut_antitone_price
#print axioms UnbLaunch.req_after_price_fall
#print axioms UnbLaunch.walletReq_mono_seats
#print axioms UnbLaunch.seat_short_too_long_reassigned
#print axioms UnbLaunch.seatRun_conserves
#print axioms UnbLaunch.llrun_total
#print axioms UnbLaunch.reserve_conserves_loans
#print axioms UnbLaunch.reserve_outflow_le_allocation_loans
#print axioms UnbLaunch.loans_within_cap
#print axioms UnbLaunch.loan_needs_accepted
#print axioms UnbLaunch.day_issue_le_budget
#print axioms UnbLaunch.out_eq_sum_owed
#print axioms UnbLaunch.book_on_ledger
#print axioms UnbLaunch.earmarked_only_to_indexers
#print axioms UnbLaunch.pool_never_from_earmarked
#print axioms UnbLaunch.earmark_never_to_pool
#print axioms UnbLaunch.own_released_le_vested
#print axioms UnbLaunch.seats_stake_ge
#print axioms UnbLaunch.onboard_within_cap
#print axioms UnbLaunch.downF_le
#print axioms UnbLaunch.down_month
#print axioms UnbLaunch.down_year
#print axioms UnbLaunch.failed_line_pays_nobody
#print axioms UnbLaunch.failures_lower_rate
#print axioms UnbLaunch.dark_incumbent_loses
#print axioms UnbLaunch.dark_incumbent_eventually_loses
#print axioms UnbLaunch.wash_route_and_server
#print axioms UnbLaunch.unbrowse_released_le_schedule
#print axioms UnbLaunch.unbrowse_le_allocation
#print axioms UnbLaunch.tge_liquid_le_tenth
#print axioms UnbLaunch.launch_schedule_values
#print axioms UnbLaunch.insiders_unlocked_values
#print axioms UnbLaunch.lock_sched_zero
#print axioms UnbLaunch.locked_releases_nothing
#print axioms UnbLaunch.team_release_bounds
#print axioms UnbLaunch.treasury1_release_bounds
#print axioms UnbLaunch.treasury2_release_bounds
#print axioms UnbLaunch.allocation_sums
#print axioms UnbLaunch.builders_only_to_indexers
#print axioms UnbLaunch.builders_never_to_pool

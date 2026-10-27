/-
  UNB at launch (spec §47.1 and §48, 27 October 2026): the supply ledger with
  a founder majority and a 20% rewards reserve, distribution schedules, the
  entry bond priced in UNB by the join-rate rule, the pool's buy cost, reserve
  bounty rewards, and the C16 rating and refund rules that are exact
  statements. Proved for every input.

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
  the founder approves only good routes, or anything about the token's price.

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

Accounts: the founder's free UNB and its bonded seats, the 20% rewards
reserve, the treasury, the public pool's UNB, every other wallet (indexers,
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

end UnbLaunch

/-! ## Axioms used by the main results: Lean's standard ones only, never sorryAx -/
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

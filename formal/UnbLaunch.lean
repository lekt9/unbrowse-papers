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

theorem share_le (A s : Nat) (hs : s ≤ 10000) : A * s / 10000 ≤ A := by
  have : A * s ≤ A * 10000 := Nat.mul_le_mul_left _ hs
  have := Nat.div_le_div_right (c := 10000) this
  simpa using this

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

/-! ## 6. The C16 rules that are exact statements (spec §47.1)

These prove the rules' arithmetic and logic: what a rule decides given its
inputs. They do not prove that raters report honestly, that the Dawid–Skene
estimate or the switch test's confidence bound is accurate, that payment-graph
links are found, or that canaries go unnoticed. -/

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

end UnbLaunch

/-! ## Axioms used by the main results: Lean's standard ones only, never sorryAx -/
#print axioms UnbLaunch.lrun_total
#print axioms UnbLaunch.lrun_burned
#print axioms UnbLaunch.circulating_grows_only_by_distribution
#print axioms UnbLaunch.reserve_outflow_le_allocation
#print axioms UnbLaunch.founder_share_nonincreasing
#print axioms UnbLaunch.genesis_total
#print axioms UnbLaunch.accepted_ge_bound
#print axioms UnbLaunch.buyCost_ge_nofee_bound
#print axioms UnbLaunch.buyCost_double
#print axioms UnbLaunch.sybil_bonds_cost
#print axioms UnbLaunch.split_buys_cost
#print axioms UnbLaunch.uncounted_uses_change_nothing
#print axioms UnbLaunch.passes_never_lose_switch
#print axioms UnbLaunch.shrunkRate_mono
#print axioms UnbLaunch.earmarked_only_to_indexers
#print axioms UnbLaunch.pool_never_from_earmarked
#print axioms UnbLaunch.earmark_never_to_pool
#print axioms UnbLaunch.own_released_le_vested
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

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

/-! ## 1. The least fee per seat, and why it is tight

An attacker reading a route pays for at least `t` seats (`UnbSeats.attack_cost_ge_three_fees`
for t = 3; the counting argument is the same for any t). To make that cost reach `target`
(the margin times the rebuild cost, in money units), the least fee per seat is ⌈target / t⌉. -/

def minFee (target t : Nat) : Nat := (target + t - 1) / t

/-- The least fee meets the bound: t seats at `minFee` cost at least `target`. -/
theorem minFee_meets (target t : Nat) (ht : 0 < t) : target ≤ t * minFee target t := by
  unfold minFee
  have h1 := Nat.div_add_mod (target + t - 1) t
  have h2 := Nat.mod_lt (target + t - 1) ht
  generalize (target + t - 1) / t = q at *
  generalize (target + t - 1) % t = r at *
  omega

/-- **Tight.** Any smaller fee misses the bound: t seats cost less than `target`. -/
theorem minFee_least (target t f : Nat) (ht : 0 < t) (hf : f < minFee target t) :
    t * f < target := by
  unfold minFee at hf
  have h := (Nat.le_div_iff_mul_le ht).mp (Nat.succ_le_of_lt hf)
  rw [Nat.succ_mul] at h
  rw [Nat.mul_comm]
  omega

/-- If gas the attacker must burn per seat already reaches the bound, no fee is needed.
(Measured: scripted rebuild $0.00017, so target = 1.5 × 170 = 255 micro-dollars, against 3 seats
× a $0.006 write = 18,000.) -/
theorem gas_alone_secures (target t w : Nat) (h : target ≤ t * w) : target ≤ t * (0 + w) := by
  simpa using h

example : 255 ≤ 3 * 6000 := by decide

/-! ## 2. The threshold: honest cost falls with t, availability falls with t -/

/-- A higher threshold never needs a higher fee. -/
theorem minFee_antitone (target t t' : Nat) (ht : 0 < t) (htt : t ≤ t') :
    minFee target t' ≤ minFee target t := by
  have ht' : 0 < t' := Nat.lt_of_lt_of_le ht htt
  have hm := minFee_meets target t ht
  have hle : t * minFee target t ≤ t' * minFee target t := Nat.mul_le_mul_right _ htt
  apply Nat.le_of_not_lt
  intro hlt
  have := minFee_least target t' (minFee target t) ht' hlt
  omega

/-- Every seat pays, so the honest holders of a route pay n × fee: also falls with t. -/
theorem honest_cost_antitone (n target t t' : Nat) (ht : 0 < t) (htt : t ≤ t') :
    n * minFee target t' ≤ n * minFee target t :=
  Nat.mul_le_mul_left n (minFee_antitone target t t' ht htt)

/-- Holder up/down patterns for n holders; `true` = the holder answers. -/
def outcomes : Nat → List (List Bool)
  | 0 => [[]]
  | n + 1 => (outcomes n).map (true :: ·) ++ (outcomes n).map (false :: ·)

/-- Weight of a pattern when a holder answers with odds a : b (uptime q = a/(a+b)). -/
def weight (a b : Nat) : List Bool → Nat
  | [] => 1
  | true :: s => a * weight a b s
  | false :: s => b * weight a b s

/-- Availability numerator: total weight of patterns with at least t holders answering.
Availability = availNum n t a b / (a+b)^n. -/
def availNum (n t a b : Nat) : Nat :=
  (((outcomes n).filter (fun s => decide (t ≤ s.count true))).map (weight a b)).sum

theorem sum_filter_mono (w : List Bool → Nat) (p p' : List Bool → Bool)
    (h : ∀ x, p x = true → p' x = true) :
    ∀ l : List (List Bool), ((l.filter p).map w).sum ≤ ((l.filter p').map w).sum
  | [] => by simp
  | x :: l => by
    have ih := sum_filter_mono w p p' h l
    by_cases hp : p x = true
    · have hp' := h x hp
      simp [hp, hp']
      omega
    · by_cases hp' : p' x = true
      · simp [hp, hp']
        omega
      · simp [hp, hp']
        exact ih

/-- **Availability falls as the threshold rises.** -/
theorem avail_antitone (n t t' a b : Nat) (htt : t ≤ t') :
    availNum n t' a b ≤ availNum n t a b := by
  unfold availNum
  apply sum_filter_mono
  intro x hx
  simp only [decide_eq_true_eq] at hx ⊢
  omega

/-- Meets the availability target α = αNum/αDen. -/
def available (n t a b αNum αDen : Nat) : Prop :=
  αNum * (a + b) ^ n ≤ αDen * availNum n t a b

/-- The thresholds that meet the availability target are a down-set: if t* does, every smaller t does. -/
theorem available_down (n t t' a b αNum αDen : Nat) (htt : t ≤ t')
    (h : available n t' a b αNum αDen) : available n t a b αNum αDen := by
  unfold available at *
  exact Nat.le_trans h (Nat.mul_le_mul_left _ (avail_antitone n t t' a b htt))

/-- **The cheapest safe threshold is the largest available one.** If t* meets the availability
target and no larger threshold does, then among all thresholds that meet it, t* has the least
honest cost. (Which t* that is depends on holder uptime, which is not measured.) -/
theorem best_threshold (n target t t' a b αNum αDen : Nat) (ht : 0 < t)
    (_hstar : available n t' a b αNum αDen)
    (hmax : ∀ s, available n s a b αNum αDen → s ≤ t')
    (hfeas : available n t a b αNum αDen) :
    n * minFee target t' ≤ n * minFee target t :=
  honest_cost_antitone n target t t' ht (hmax t hfeas)

/-- At uptime 0.9, 3 of 5 meets 99% (exact: 0.99144) but 4 of 5 does not (0.91854). -/
example : available 5 3 9 1 99 100 := by unfold available; decide
example : ¬ available 5 4 9 1 99 100 := by unfold available; decide
/-- At uptime 0.9, 3 of 5 misses 99.9%. -/
example : ¬ available 5 3 9 1 999 1000 := by unfold available; decide

/-! ## 3. The majority threshold balances reading and stalling

Reading a route takes t of its n seats; stalling it (withholding) takes n − t + 1. -/

/-- **t = n/2 + 1 maximises the smaller of the two**, the seats an attacker needs for the
cheaper of the two attacks. -/
theorem majority_balances (n t : Nat) (ht : t ≤ n) :
    min t (n + 1 - t) ≤ min (n / 2 + 1) (n + 1 - (n / 2 + 1)) := by
  omega

/-- For odd n = 2k + 1 it is the only best threshold: 3 of 5 is the unique balanced choice for 5. -/
theorem majority_unique_odd (k t : Nat) (ht : t ≤ 2 * k + 1)
    (h : min t (2 * k + 1 + 1 - t) = k + 1) : t = k + 1 := by
  omega

example : 5 / 2 + 1 = 3 := by decide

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

/-- **With no network share, the only safe issuance is zero.** (60/30/10 has b = 0.) -/
theorem no_share_no_issuance (v mNum mDen : Nat) (hm : 0 < mNum) (h : mNum * v ≤ mDen * 0) :
    v = 0 := by
  rw [Nat.mul_zero] at h
  rcases Nat.mul_eq_zero.mp (Nat.le_zero.mp h) with h' | h'
  · omega
  · exact h'

/-- **Lifetime cap per payer.** Issuance counts only on a payer's first u dollars; a fake payer
costs I. If m·u·(v − b) ≤ I, a fake payer never pays (margin m), and the net subsidy per new
payer is at most I/m: it does not grow with the cap u or the rate v. The token can pay
contributors per new customer only what faking a customer costs. -/
theorem net_subsidy_le (u v b I mNum mDen : Nat) (hm : 0 < mNum)
    (h : mNum * (u * v - u * b) ≤ mDen * I) :
    u * v - u * b ≤ mDen * I / mNum := by
  rw [Nat.le_div_iff_mul_le hm, Nat.mul_comm]
  exact h

/-- Measured case: two-hop check, a fake payer costs about $0.20 (a payer record): at m = 1.5 the
net subsidy is at most $0.13 per new payer (in cents: 2·20/3 = 13). -/
example : 2 * 20 / 3 = 13 := by decide

/-! ## 5. Halving period against issued value

Period 0 releases cap/2 over T months, so the budget is cap/(2T) a month. Valued at `band`
times annual paid use D·12 over the cap, a month's budget is worth band·12·D/(2T) = 6·band·D/T.
Requirement (token-economy-design C2 with margin m): m · that ≤ D. -/

/-- **Exact condition.** For D > 0, period-0 issuance stays within paid use / m iff T ≥ 6·m·band. -/
theorem halving_period_iff (band T D mNum mDen : Nat) (hD : 0 < D) :
    mNum * (6 * band * D) ≤ mDen * (T * D) ↔ mNum * (6 * band) ≤ mDen * T := by
  constructor
  · intro h
    have h' : (mNum * (6 * band)) * D ≤ (mDen * T) * D := by
      simpa [Nat.mul_assoc] using h
    exact Nat.le_of_mul_le_mul_right h' hD
  · intro h
    have := Nat.mul_le_mul_right D h
    simpa [Nat.mul_assoc] using this

/-- Later periods halve, so the condition for period 0 covers every period k. -/
theorem halving_all_periods (band T D k mNum mDen : Nat)
    (h : mNum * (6 * band * D) ≤ mDen * (T * D)) :
    mNum * (6 * band * D) ≤ mDen * (T * 2 ^ k * D) := by
  have hk : T * D ≤ T * 2 ^ k * D := by
    rw [Nat.mul_assoc T (2 ^ k) D]
    exact Nat.mul_le_mul_left T (Nat.le_mul_of_pos_left D (Nat.two_pow_pos k))
  exact Nat.le_trans h (Nat.mul_le_mul_left mDen hk)

/-- At band 20 and m = 3/2: 48 months fails, 180 months is the least that holds. -/
example : ¬ (3 * (6 * 20) ≤ 2 * 48) := by decide
example : 3 * (6 * 20) ≤ 2 * 180 := by decide
example : ¬ (3 * (6 * 20) ≤ 2 * 179) := by decide

/-! ## 6. The launch gate and the earned bond -/

/-- Cost to fake the gate: `payers` fake payers at I each, plus the network share b (basis points)
of the faked volume, which is all a faker cannot get back. -/
def gateFakeCost (payers I months usdMonth b : Nat) : Nat :=
  payers * I + months * usdMonth * b / 10000

/-- **With b = 0 the volume test costs nothing to fake:** only the fake payers cost. At 25 payers
on a $0.20 record that is $5. -/
theorem gate_free_without_share (payers I months usdMonth : Nat) :
    gateFakeCost payers I months usdMonth 0 = payers * I := by
  simp [gateFakeCost]

example : gateFakeCost 25 20 3 2500000 0 = 500 := by decide       -- cents: $5
example : gateFakeCost 25 20 3 2500000 500 = 375500 := by decide  -- cents: $3,755 at b = 5%

/-- Option B, an earned non-transferable bond: what an attack costs is the expected slash plus the
carry. If reading cannot be detected (p = 0), only the carry is left. -/
def bondCoC (pNum pDen bond carry : Nat) : Nat := pNum * bond / pDen + carry

theorem bond_undetected_is_carry (pDen bond carry : Nat) : bondCoC 0 pDen bond carry = carry := by
  simp [bondCoC]

end UnbDesign

-- Axioms used by the main results: Lean's standard ones only, never sorryAx.
#print axioms UnbDesign.minFee_least
#print axioms UnbDesign.best_threshold
#print axioms UnbDesign.majority_balances
#print axioms UnbDesign.no_share_no_issuance
#print axioms UnbDesign.net_subsidy_le
#print axioms UnbDesign.halving_period_iff

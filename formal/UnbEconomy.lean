/-
  UNB economy, lean design (notes/unb-spec.md §27): properties proved for
  every scenario.

  Amounts are natural numbers in UNB's smallest unit, so every price, stake,
  balance and sequence of operations the contracts can hold is covered.
  Shares are basis points and round down, as integer contracts do; the
  holders take the remainder.

  Check:  lean formal/UnbEconomy.lean   (Lean 4 core only, no Mathlib)
-/

namespace Unb

/-! ## 1. The split of one payment: 60% contributor, 30% website, 10% holders -/

def contribShare (p : Nat) : Nat := p * 6000 / 10000
def siteShare (p : Nat) : Nat := p * 3000 / 10000
/-- The holders that served the fetch take the remainder (at least 10%). -/
def holderShare (p : Nat) : Nat := p - contribShare p - siteShare p

/-- The three shares add up to the price exactly; rounding never creates or
loses a unit. -/
theorem split_conserves (p : Nat) :
    contribShare p + siteShare p + holderShare p = p := by
  unfold holderShare contribShare siteShare; omega

theorem holder_at_least_tenth (p : Nat) : p ≤ 10 * holderShare p := by
  unfold holderShare contribShare siteShare; omega

theorem holder_pos {p : Nat} (h : 0 < p) : 0 < holderShare p := by
  have := holder_at_least_tenth p; omega

/-- Rounding costs a contributor less than one smallest unit per fetch. -/
theorem contrib_rounding (p : Nat) : 6 * p < 10 * contribShare p + 10 := by
  unfold contribShare; omega

/-! ## 2. Paying yourself (fake volume and fake ratings)

A self-payer owns the route. It may also own the website, and it may run the
holders that serve the fetch. -/

def selfPayGain (p : Nat) (ownsSite runsHolders : Bool) : Int :=
  ((contribShare p : Nat) : Int) + (if ownsSite then (siteShare p : Int) else 0)
    + (if runsHolders then (holderShare p : Int) else 0) - p

/-- On a site it doesn't own, a self-payer loses at least the website's 30% of
every fake fee, less under one smallest unit of rounding. -/
theorem wash_real_site (p : Nat) (h : Bool) :
    (3 * p : Int) < 10 * (-(selfPayGain p false h)) + 10 := by
  have := split_conserves p
  have : 3 * p < 10 * siteShare p + 10 := by unfold siteShare; omega
  cases h <;> simp [selfPayGain] <;> omega

/-- Owning neither the site nor the holders, it loses at least 40%. -/
theorem wash_route_only (p : Nat) :
    10 * selfPayGain p false false ≤ -(4 * p : Int) := by
  have := split_conserves p
  have : 10 * contribShare p ≤ 6 * p := by unfold contribShare; omega
  simp [selfPayGain]; omega

/-- Owning the site but not the holders, it still loses the holders' share. -/
theorem wash_own_site (p : Nat) :
    selfPayGain p true false = -((holderShare p : Nat) : Int) := by
  have := split_conserves p
  simp [selfPayGain]; omega

/-- LIMIT, stated plainly: owning the route, the site and its holders, paying
yourself is free. It only boosts routes on your own domain. -/
theorem wash_own_everything (p : Nat) : selfPayGain p true true = 0 := by
  have := split_conserves p
  simp [selfPayGain]; omega

/-- Repeated on a real site, every fake fetch priced at 4 units or more loses
money. (Below 4 units the website's 30% rounds down to nothing.) -/
theorem wash_rounds_real_site (prices : List Nat) (h : Bool) (hp : ∀ p ∈ prices, 4 ≤ p) :
    (prices.map fun p => selfPayGain p false h).sum ≤ -(prices.length : Int) := by
  induction prices with
  | nil => simp
  | cons p ps ih =>
    have hp0 : 4 ≤ p := hp p (List.mem_cons_self ..)
    have := wash_real_site p h
    have ih' := ih (fun q hq => hp q (List.mem_cons_of_mem _ hq))
    simp only [List.map_cons, List.sum_cons, List.length_cons] at *
    omega

/-! ## 3. Claiming directly from signed receipts

A voucher's receipt lines are (amount, passed, spent). A payee claims a line
by index; the contract pays it only if it passed and isn't spent yet, then
marks it spent. -/

abbrev Line := Nat × Bool × Bool

/-- What is still claimable: passed lines not yet spent. -/
def claimable : List Line → Nat
  | [] => 0
  | (a, p, s) :: t => (if p && !s then a else 0) + claimable t

/-- Claim one line by index: returns (paid, updated lines). -/
def claimOne : List Line → Nat → Nat × List Line
  | [], _ => (0, [])
  | (a, p, s) :: t, 0 => if p && !s then (a, (a, p, true) :: t) else (0, (a, p, s) :: t)
  | h :: t, i + 1 => ((claimOne t i).1, h :: (claimOne t i).2)

/-- One claim moves exactly what it pays out of the claimable total. -/
theorem claimOne_conserves (ls : List Line) (i : Nat) :
    (claimOne ls i).1 + claimable (claimOne ls i).2 = claimable ls := by
  induction ls generalizing i with
  | nil => simp [claimOne, claimable]
  | cons h t ih =>
    obtain ⟨a, p, s⟩ := h
    cases i with
    | zero =>
      simp only [claimOne]
      split <;> simp_all [claimable] <;> omega
    | succ i =>
      have := ih i
      simp only [claimOne, claimable]; omega

/-- Claim a sequence of indices, in any order, with any repeats. -/
def claimAll : List Line → List Nat → Nat × List Line
  | ls, [] => (0, ls)
  | ls, i :: is => ((claimOne ls i).1 + (claimAll (claimOne ls i).2 is).1,
                    (claimAll (claimOne ls i).2 is).2)

theorem claimAll_conserves (is : List Nat) : ∀ ls : List Line,
    (claimAll ls is).1 + claimable (claimAll ls is).2 = claimable ls := by
  induction is with
  | nil => intro ls; simp [claimAll]
  | cons i is ih =>
    intro ls
    have h1 := claimOne_conserves ls i
    have h2 := ih (claimOne ls i).2
    simp only [claimAll]; omega

/-- However claims are made, in any order and repeated any number of times,
the total paid never exceeds what passed and was signed for: no line is paid
twice and failed lines pay nothing. -/
theorem claims_bounded (ls : List Line) (is : List Nat) :
    (claimAll ls is).1 ≤ claimable ls := by
  have := claimAll_conserves is ls; omega

/-- Lines that failed are never claimable. -/
theorem failed_lines_pay_nothing (t : List Line) (a : Nat) (s : Bool) :
    claimable ((a, false, s) :: t) = claimable t := by
  simp [claimable]

/-! ## 4. Stake gates capacity, never earnings (§24) -/

/-- A node's payout is what it earned; stake is not an input. -/
def payout (earned : Nat) (_stake : Nat) : Nat := earned

theorem payout_ignores_stake (e s s' : Nat) : payout e s = payout e s' := rfl

/-- With a pledge P per listed entry, a node may list n entries exactly when
its stake covers n · P. -/
theorem listing_capacity (n P s : Nat) (hP : 0 < P) : n * P ≤ s ↔ n ≤ s / P :=
  (Nat.le_div_iff_mul_le hP).symm

theorem capacity_monotone (s s' P : Nat) (h : s ≤ s') : s / P ≤ s' / P :=
  Nat.div_le_div_right h

/-! ## 5. Writes paid in UNB through relayers (§24.3) -/

def writeFee (gas marginBps : Nat) : Nat := gas + gas * marginBps / 10000

theorem write_fee_covers_gas (gas m : Nat) : gas ≤ writeFee gas m := by
  unfold writeFee; omega

theorem relayer_margin (gas m : Nat) : writeFee gas m - gas = gas * m / 10000 := by
  unfold writeFee; omega

/-! ## 6. Participation, and the ceiling on network revenue

Probabilities in basis points. `q` is the chance every candidate fails, `f` the
fee (charged only on success), `cb` the browser's cost, `τ` the expected cost
of time on failed attempts. -/

theorem revenue_below_savings (f cb τ q : Nat) (hq : q ≤ 10000)
    (h : (10000 - q) * f + q * cb + 10000 * τ < 10000 * cb) :
    (10000 - q) * f < (10000 - q) * cb := by
  have e : 10000 * cb = (10000 - q) * cb + q * cb := by
    rw [← Nat.add_mul]; congr 1; omega
  omega

/-! ## 7. Supply: no sequence of operations mints -/

structure Ledger where
  payer : Nat
  contrib : Nat
  site : Nat
  holders : Nat
  pledged : Nat
  burned : Nat
deriving Repr

def Ledger.total (l : Ledger) : Nat :=
  l.payer + l.contrib + l.site + l.holders + l.pledged + l.burned

inductive Op
  | pay (p : Nat)
  | pledge (x : Nat)
  | forfeit (x : Nat)
  | cashOut (x : Nat)

def step (l : Ledger) : Op → Ledger
  | .pay p =>
    if p ≤ l.payer then
      { l with payer := l.payer - p, contrib := l.contrib + contribShare p,
               site := l.site + siteShare p, holders := l.holders + holderShare p }
    else l
  | .pledge x => if x ≤ l.payer then { l with payer := l.payer - x, pledged := l.pledged + x } else l
  | .forfeit x =>
    let y := min x l.pledged
    { l with pledged := l.pledged - y, burned := l.burned + y }
  | .cashOut x => if x ≤ l.contrib then { l with contrib := l.contrib - x, payer := l.payer + x } else l

def run (l : Ledger) (ops : List Op) : Ledger := ops.foldl step l

theorem step_total (l : Ledger) (op : Op) : (step l op).total = l.total := by
  cases op with
  | pay p =>
    have := split_conserves p
    simp only [step]; split <;> simp only [Ledger.total] <;> omega
  | pledge x => simp only [step]; split <;> simp only [Ledger.total] <;> omega
  | forfeit x => simp only [step, Ledger.total]; omega
  | cashOut x => simp only [step]; split <;> simp only [Ledger.total] <;> omega

theorem run_total (ops : List Op) : ∀ l : Ledger, (run l ops).total = l.total := by
  induction ops with
  | nil => intro l; rfl
  | cons op ops ih => intro l; simp only [run, List.foldl_cons] at *; rw [ih, step_total]

theorem step_burned (l : Ledger) (op : Op) : l.burned ≤ (step l op).burned := by
  cases op with
  | pay p => simp only [step]; split <;> simp_all
  | pledge x => simp only [step]; split <;> simp_all
  | forfeit x => simp only [step]; omega
  | cashOut x => simp only [step]; split <;> simp_all

theorem run_burned (ops : List Op) : ∀ l : Ledger, l.burned ≤ (run l ops).burned := by
  induction ops with
  | nil => intro l; exact Nat.le_refl _
  | cons op ops ih =>
    intro l; simp only [run, List.foldl_cons] at *
    exact Nat.le_trans (step_burned l op) (ih _)

/-- Over any sequence of payments, pledges, forfeits and cash-outs, total
supply is unchanged and circulating supply never grows. -/
theorem circulating_never_grows (ops : List Op) (l : Ledger) :
    (run l ops).total - (run l ops).burned ≤ l.total - l.burned := by
  have := run_total ops l; have := run_burned ops l; omega

/-! ## 8. Onboarding (§25, §27.6): trial credits and budgets -/

inductive Funding | paid | credit

/-- A credit-funded call pays only the holders: nothing to contributor or site. -/
def contribPaid : Funding → Nat → Nat
  | .paid, p => contribShare p
  | .credit, _ => 0

def sitePaid : Funding → Nat → Nat
  | .paid, p => siteShare p
  | .credit, _ => 0

def holdersPaid : Funding → Nat → Nat
  | .paid, p => holderShare p
  | .credit, p => p

theorem funding_conserves (f : Funding) (p : Nat) :
    contribPaid f p + sitePaid f p + holdersPaid f p = p := by
  cases f
  · exact split_conserves p
  · simp [contribPaid, sitePaid, holdersPaid]

/-- Calling your own routes on your own site with free credits earns nothing,
however many calls you make. -/
theorem credit_farming_gains_nothing (prices : List Nat) :
    (prices.map fun p => contribPaid .credit p + sitePaid .credit p).sum = 0 := by
  induction prices with
  | nil => rfl
  | cons p ps ih => simp only [List.map_cons, List.sum_cons, contribPaid, sitePaid] at *; omega

/-- Budgeted issuance (sponsored writes, starter pledges, trial credits). -/
def issue : Nat → List Nat → List Nat
  | _, [] => []
  | b, r :: rs => min r b :: issue (b - min r b) rs

theorem issue_le_budget (b : Nat) (rs : List Nat) : (issue b rs).sum ≤ b := by
  induction rs generalizing b with
  | nil => simp [issue]
  | cons r rs ih =>
    have := ih (b - min r b)
    simp only [issue, List.sum_cons]; omega

/-- Limit: a farmer that also runs a route's holders collects what its credits
pay them. That is never more than the credits spent, so never more than the
epoch's credit budget, however the credits are spread across identities. -/
theorem credit_holder_take_le_budget (b : Nat) (rs prices : List Nat)
    (spent : prices.sum ≤ (issue b rs).sum) :
    (prices.map (holdersPaid .credit)).sum ≤ b := by
  have hmap : ∀ ps : List Nat, (ps.map (holdersPaid .credit)).sum = ps.sum := by
    intro ps
    induction ps with
    | nil => rfl
    | cons p ps ih => simp only [List.map_cons, List.sum_cons, holdersPaid] at *; omega
  have := issue_le_budget b rs
  rw [hmap]; omega

/-! ## 9. Friction that remains -/

/-- Prices are set in UNB, so a call's dollar cost moves with the token until
its contributor reprices. -/
def dollarCost (p π : Nat) : Nat := p * π

theorem dollar_cost_follows_price (p π π' : Nat) (hp : 0 < p) (h : π < π') :
    dollarCost p π < dollarCost p π' := Nat.mul_lt_mul_of_pos_left h hp

/-- Buying and later cashing out through the pool (0.5% each way) keeps at most
99.0025%. -/
def afterFee (x : Nat) : Nat := x * 9950 / 10000

theorem round_trip_cost (x : Nat) : 100000000 * afterFee (afterFee x) ≤ 99002500 * x := by
  have h1 : 10000 * afterFee x ≤ 9950 * x := by unfold afterFee; omega
  have h2 : 10000 * afterFee (afterFee x) ≤ 9950 * afterFee x := by unfold afterFee; omega
  omega

end Unb

/-! ## Scenario tables (computed by Lean) -/

open Unb in
#eval
  [1, 10, 100, 10000, 1000000].map fun p =>
    s!"p={p}: route only loses {-(selfPayGain p false false)}, real site with own holders loses {-(selfPayGain p false true)}, own site loses {-(selfPayGain p true false)}, own everything loses {-(selfPayGain p true true)}"

open Unb in
#eval
  -- A voucher with three lines: 100 passed, 50 failed, 70 passed. Claims: line 0
  -- twice, the failed line, line 2, and an index that doesn't exist.
  let ls : List Line := [(100, true, false), (50, false, false), (70, true, false)]
  let r := claimAll ls [0, 0, 1, 2, 7]
  s!"claimable at start {claimable ls}, paid {r.1}, claimable after {claimable r.2}"

/-! ## Axioms used (only Lean's standard ones) -/
#print axioms Unb.split_conserves
#print axioms Unb.wash_real_site
#print axioms Unb.claims_bounded
#print axioms Unb.circulating_never_grows
#print axioms Unb.credit_farming_gains_nothing
#print axioms Unb.issue_le_budget
#print axioms Unb.listing_capacity
#print axioms Unb.relayer_margin
#print axioms Unb.revenue_below_savings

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

/-! ## 3b. Claims against a deposit, across running vouchers

A payer signs running vouchers that are re-signed as calls accrue, and it may
sign conflicting ones. A payee may present a line from any voucher the payer
signed. A signed line is (line id, amount, passed). The contract pays it only
if it passed, its id is not yet spent and the deposit covers it, and then
records the id as spent. -/

abbrev SignedLine := Nat × Nat × Bool

structure Settle where
  deposit : Nat
  spent : List Nat
  paid : Nat

def claimLine (st : Settle) : SignedLine → Settle
  | (id, a, ok) =>
    if ok = true ∧ st.spent.contains id = false ∧ a ≤ st.deposit then
      { deposit := st.deposit - a, spent := id :: st.spent, paid := st.paid + a }
    else st

def claimLines (st : Settle) (ls : List SignedLine) : Settle := ls.foldl claimLine st

theorem claimLine_conserves (st : Settle) (l : SignedLine) :
    (claimLine st l).deposit + (claimLine st l).paid = st.deposit + st.paid := by
  obtain ⟨id, a, ok⟩ := l
  simp only [claimLine]
  split
  · next h => obtain ⟨_, _, ha⟩ := h; simp only; omega
  · rfl

theorem claimLines_conserves (ls : List SignedLine) : ∀ st : Settle,
    (claimLines st ls).deposit + (claimLines st ls).paid = st.deposit + st.paid := by
  induction ls with
  | nil => intro st; rfl
  | cons l ls ih =>
    intro st
    simp only [claimLines, List.foldl_cons] at *
    rw [ih]; exact claimLine_conserves st l

/-- Whatever vouchers the payer signed, conflicting or not, and in whatever
order and however often lines are presented, payees together never receive
more than the deposit. -/
theorem claims_within_deposit (ls : List SignedLine) (d : Nat) :
    (claimLines ⟨d, [], 0⟩ ls).paid ≤ d := by
  have := claimLines_conserves ls ⟨d, [], 0⟩
  simp only at this; omega

/-- A line id already paid is never paid again, from whichever voucher it is
presented. -/
theorem spent_line_pays_nothing (st : Settle) (id a : Nat) (ok : Bool)
    (h : st.spent.contains id = true) : claimLine st (id, a, ok) = st := by
  simp only [claimLine]
  rw [if_neg]
  intro hc; rw [h] at hc; exact Bool.noConfusion hc.2.1

/-- A failed line pays nothing, whatever else the payer signed. -/
theorem failed_signed_line_pays_nothing (st : Settle) (id a : Nat) :
    claimLine st (id, a, false) = st := by
  simp [claimLine]

theorem spent_stays_spent (st : Settle) (l : SignedLine) (id : Nat)
    (h : st.spent.contains id = true) : (claimLine st l).spent.contains id = true := by
  obtain ⟨i, a, ok⟩ := l
  simp only [claimLine]
  split
  · simp_all
  · exact h

/-- Once paid, a line id stays spent through any later claims, so it is paid at
most once over the deposit's whole life. -/
theorem spent_forever (ls : List SignedLine) : ∀ (st : Settle) (id : Nat),
    st.spent.contains id = true → (claimLines st ls).spent.contains id = true := by
  induction ls with
  | nil => intro st id h; exact h
  | cons l ls ih =>
    intro st id h
    simp only [claimLines, List.foldl_cons] at *
    exact ih _ id (spent_stays_spent st l id h)

/-- The other side: when the deposit covers what the payer signed as passed,
every payee presenting its own line is paid in full. A wallet's live agent caps
reserved against its deposit (caps together never above the deposit, and a
withdrawal taking only what no live cap reserves) make the deposit cover every
voucher a holder accepts, so a holder that checks the voucher against its key's
cap is never left unpaid. -/
theorem covered_lines_paid_in_full (ls : List SignedLine) : ∀ st : Settle,
    (∀ l ∈ ls, l.2.2 = true) → (ls.map (·.1)).Nodup →
    (∀ l ∈ ls, l.1 ∉ st.spent) → (ls.map (·.2.1)).sum ≤ st.deposit →
    (claimLines st ls).paid = st.paid + (ls.map (·.2.1)).sum := by
  induction ls with
  | nil => intro st _ _ _ _; simp [claimLines]
  | cons l t ih =>
    intro st hok hnd hfr hcov
    obtain ⟨id, a, ok⟩ := l
    simp only [List.mem_cons, forall_eq_or_imp, List.map_cons, List.sum_cons,
      List.nodup_cons, List.mem_map] at hok hnd hfr hcov
    have step : claimLine st (id, a, ok) =
        { deposit := st.deposit - a, spent := id :: st.spent, paid := st.paid + a } := by
      simp only [claimLine]
      rw [if_pos]
      refine ⟨hok.1, ?_, by omega⟩
      simpa using hfr.1
    simp only [claimLines, List.foldl_cons, List.map_cons, List.sum_cons]
    rw [step]
    have := ih { deposit := st.deposit - a, spent := id :: st.spent, paid := st.paid + a }
      hok.2 hnd.2
      (by
        intro l hl
        simp only [List.mem_cons, not_or]
        refine ⟨?_, hfr.2 l hl⟩
        intro he; exact hnd.1 ⟨l, hl, he⟩)
      (by simp only; omega)
    simp only [claimLines] at this
    rw [this]; omega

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

/-! ## 4b. Pledges scale with earnings; stake is pass/fail (§30)

A listing's required pledge is `max floor (k · e)`, where `e` is what its
contributor earned over the trailing window. Linear, so no boundary to game. -/

/-- The pledge an entry must hold, given its trailing earnings `e`. -/
def reqPledge (floor k e : Nat) : Nat := max floor (k * e)

/-- More earnings never lower the requirement. -/
theorem pledge_monotone_in_earnings (f k e e' : Nat) (h : e ≤ e') :
    reqPledge f k e ≤ reqPledge f k e' := by
  unfold reqPledge
  have : k * e ≤ k * e' := Nat.mul_le_mul_left k h
  omega

/-- Two parts together owe at least what the whole owes. -/
theorem split_two_never_lowers_pledge (f k a b : Nat) :
    reqPledge f k (a + b) ≤ reqPledge f k a + reqPledge f k b := by
  unfold reqPledge
  rw [Nat.mul_add]
  omega

/-- Every part owes at least the floor, so n parts owe at least n · floor. -/
theorem total_pledge_at_least_floor (f k : Nat) (es : List Nat) :
    es.length * f ≤ (es.map (reqPledge f k)).sum := by
  induction es with
  | nil => simp
  | cons a as ih =>
    simp only [List.length_cons, List.map_cons, List.sum_cons, Nat.add_mul, Nat.one_mul]
    have : f ≤ reqPledge f k a := Nat.le_max_left _ _
    omega

/-- Locked value grows at least linearly with earnings: the pledges of any
set of entries add up to at least k times their combined earnings. -/
theorem total_pledge_at_least_k_earnings (f k : Nat) (es : List Nat) :
    k * es.sum ≤ (es.map (reqPledge f k)).sum := by
  induction es with
  | nil => simp
  | cons a as ih =>
    simp only [List.map_cons, List.sum_cons, Nat.mul_add]
    have : k * a ≤ reqPledge f k a := Nat.le_max_right _ _
    omega

/-- Splitting a route into any number of entries never lowers the total
pledge: the parts together owe at least what the whole would. -/
theorem split_never_lowers_pledge (f k : Nat) (es : List Nat) (hne : es ≠ []) :
    reqPledge f k es.sum ≤ (es.map (reqPledge f k)).sum := by
  have h1 := total_pledge_at_least_k_earnings f k es
  have h2 := total_pledge_at_least_floor f k es
  have hlen : 1 ≤ es.length := by
    cases es with
    | nil => exact absurd rfl hne
    | cons a as => simp
  have h3 : f ≤ es.length * f := by
    calc f = 1 * f := (Nat.one_mul f).symm
      _ ≤ es.length * f := Nat.mul_le_mul_right f hlen
  exact Nat.max_le.mpr ⟨Nat.le_trans h3 h2, h1⟩

/-- What is held back from a claim `a` while the pledge `p` is below the
requirement `r`: half the claim (5000 bps, rounded down), capped at the
shortfall. -/
def withheld (a p r : Nat) : Nat := min (a * 5000 / 10000) (r - p)

/-- What the earner is paid now. -/
def paidNow (a p r : Nat) : Nat := a - withheld a p r

/-- Nothing is lost: paid plus withheld is the claim. -/
theorem withhold_conserves (a p r : Nat) : paidNow a p r + withheld a p r = a := by
  unfold paidNow withheld
  omega

/-- The earner gets at least half of every claim: twice what is paid is at
least the claim (the withheld half rounds down, the paid half rounds up). -/
theorem withhold_pays_at_least_half (a p r : Nat) : a ≤ 2 * paidNow a p r := by
  unfold paidNow withheld
  omega

/-- Withholding never pushes the pledge past the requirement, and an entry
that already meets it is paid in full. -/
theorem withhold_within_shortfall (a p r : Nat) :
    p + withheld a p r ≤ max p r ∧ (r ≤ p → withheld a p r = 0) := by
  unfold withheld
  constructor <;> omega

/-! ## 4c. Zero-stake start: pledges fill from payouts (whitepaper Draft 50)

No pledge is locked before an entry earns. A listing starts at pledge 0, and
the floor and the scaled requirement fill only from the withheld half of its
own claims (§4b). Write fees come out of the first claim batch. So a
contributor needs nothing before its first payout. The cost, stated plainly:
fraud on a listing that was never paid has no pledge to burn. -/

/-- Half a claim, rounded down: the most one claim can put into a pledge. -/
def half (a : Nat) : Nat := a * 5000 / 10000

/-- The pledge after a sequence of claims, against a requirement `r`. -/
def pledgeAfter (r : Nat) : Nat → List Nat → Nat
  | p, [] => p
  | p, a :: as => pledgeAfter r (p + withheld a p r) as

/-- Total withheld over a sequence of claims. -/
def withheldTotal (r : Nat) : Nat → List Nat → Nat
  | _, [] => 0
  | p, a :: as => withheld a p r + withheldTotal r (p + withheld a p r) as

/-- Total paid out over a sequence of claims. -/
def paidTotal (r : Nat) : Nat → List Nat → Nat
  | _, [] => 0
  | p, a :: as => paidNow a p r + paidTotal r (p + withheld a p r) as

/-- One claim never withholds more than the claim. -/
theorem withheld_le_claim (a p r : Nat) : withheld a p r ≤ a := by
  unfold withheld; omega

/-- The pledge is exactly what it started with plus everything withheld. -/
theorem pledge_is_withheld (r : Nat) (as : List Nat) : ∀ p : Nat,
    pledgeAfter r p as = p + withheldTotal r p as := by
  induction as with
  | nil => intro p; simp [pledgeAfter, withheldTotal]
  | cons a as ih =>
    intro p; simp only [pledgeAfter, withheldTotal]; rw [ih]; omega

/-- Over any sequence of claims, what is withheld never exceeds what was
claimed, and paid plus withheld is exactly what was claimed. -/
theorem withheld_never_exceeds_claimed (r : Nat) (as : List Nat) : ∀ p : Nat,
    withheldTotal r p as ≤ as.sum ∧ paidTotal r p as + withheldTotal r p as = as.sum := by
  induction as with
  | nil => intro p; simp [withheldTotal, paidTotal]
  | cons a as ih =>
    intro p
    have h := ih (p + withheld a p r)
    have hw := withheld_le_claim a p r
    have hc := withhold_conserves a p r
    simp only [withheldTotal, paidTotal, List.sum_cons]
    omega

/-- Over any sequence of claims, the earner is paid at least half. -/
theorem zero_start_pays_half (r : Nat) (as : List Nat) : ∀ p : Nat,
    as.sum ≤ 2 * paidTotal r p as := by
  induction as with
  | nil => intro p; simp [paidTotal]
  | cons a as ih =>
    intro p
    have h := ih (p + withheld a p r)
    have hh := withhold_pays_at_least_half a p r
    simp only [paidTotal, List.sum_cons]
    omega

/-- Starting below the requirement, the pledge after any claims is the
requirement or the halves claimed so far, whichever is less. -/
theorem fill_closed_form (r : Nat) (as : List Nat) : ∀ p : Nat, p ≤ r →
    pledgeAfter r p as = min r (p + (as.map half).sum) := by
  induction as with
  | nil => intro p hp; simp [pledgeAfter]; omega
  | cons a as ih =>
    intro p hp
    have hstep : p + withheld a p r ≤ r := by unfold withheld; omega
    simp only [pledgeAfter, List.map_cons, List.sum_cons]
    rw [ih _ hstep]
    unfold withheld half
    omega

/-- From zero, the pledge never passes the requirement. -/
theorem zero_start_within_requirement (r : Nat) (as : List Nat) :
    pledgeAfter r 0 as ≤ r := by
  rw [fill_closed_form r as 0 (Nat.zero_le r)]; omega

/-- From zero, the pledge reaches the requirement, floor included, once the
halves of its claims add up to it: about two months of steady earnings when
the requirement is one month of them. -/
theorem zero_start_reaches_requirement (r : Nat) (as : List Nat)
    (h : r ≤ (as.map half).sum) : pledgeAfter r 0 as = r := by
  rw [fill_closed_form r as 0 (Nat.zero_le r)]; omega

/-- Write fees come out of the first claim batch: what is deducted is the fee
or the batch's payout, whichever is less, and the rest of the fee waits for
the next batch. Nothing is created or lost, and the earner never owes more
than the fee. -/
def feeDeducted (fee paid : Nat) : Nat := min fee paid

theorem fee_from_payout_conserves (fee paid : Nat) :
    (paid - feeDeducted fee paid) + feeDeducted fee paid = paid ∧
    feeDeducted fee paid + (fee - feeDeducted fee paid) = fee := by
  unfold feeDeducted; omega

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

/-! ## 10. Draft 51 rules: earned refund right, stake out of picks, time vesting,
reputation that cannot be laundered

Each rule from the whitepaper's "Governing the commons" (Draft 51), stated as
arithmetic the contracts and the default client will run. -/

/-- The right not to pay for a failed use. A payer holds it once it has signed
at least `minLines` paid lines and its failure rate is at most `thrBps` basis
points. Draft 51 values: 20 lines and 2500 (25%). -/
def refundRight (minLines thrBps lines failed : Nat) : Bool :=
  decide (minLines ≤ lines) && decide (failed * 10000 ≤ thrBps * lines)

/-- What a line its payer marks failed still pays. With the right, the holders'
share only; without it, the whole fee, as if paid on fetch. -/
def failedLinePays (right : Bool) (p : Nat) : Nat :=
  if right then holderShare p else p

/-- A failed line always pays the holders their share, with or without the
right: failing is never free. -/
theorem failed_line_pays_holders (right : Bool) (p : Nat) :
    holderShare p ≤ failedLinePays right p := by
  unfold failedLinePays
  split <;> (unfold holderShare; omega)

/-- A payer with no record (fewer lines than the threshold, a fresh identity
included) pays the whole fee on every fetch, failed or not. -/
theorem fresh_payer_pays_on_fetch (minLines thrBps lines failed p : Nat)
    (h : lines < minLines) :
    failedLinePays (refundRight minLines thrBps lines failed) p = p := by
  have : decide (minLines ≤ lines) = false := by simp; omega
  simp [failedLinePays, refundRight, this]

/-- Above the threshold the payer steps back to pay-on-fetch; it is still
served at the listed price, so the step back is graduated, never a ban. -/
theorem over_threshold_pays_on_fetch (minLines thrBps lines failed p : Nat)
    (h : thrBps * lines < failed * 10000) :
    failedLinePays (refundRight minLines thrBps lines failed) p = p := by
  have : decide (failed * 10000 ≤ thrBps * lines) = false := by simp; omega
  simp [failedLinePays, refundRight, this]

/-- Paying for more passed lines never takes the right away: a payer earns its
way back to it by paying. -/
theorem passed_lines_keep_right (minLines thrBps lines failed k : Nat)
    (h : refundRight minLines thrBps lines failed = true) :
    refundRight minLines thrBps (lines + k) failed = true := by
  simp [refundRight] at h ⊢
  have hm : thrBps * lines ≤ thrBps * (lines + k) := Nat.mul_le_mul_left _ (by omega)
  omega

/-- While a payer holds the right, what it avoids by marking lines failed is at
most the threshold share of all its lines at full price: at 25%, a quarter. -/
theorem refund_avoidance_bounded (thrBps lines failed p : Nat)
    (h : failed * 10000 ≤ thrBps * lines) :
    failed * (p - holderShare p) * 10000 ≤ thrBps * lines * p := by
  have h1 : failed * (p - holderShare p) ≤ failed * p :=
    Nat.mul_le_mul_left _ (Nat.sub_le _ _)
  have h2 : failed * (p - holderShare p) * 10000 ≤ failed * p * 10000 :=
    Nat.mul_le_mul_right _ h1
  have h3 : failed * p * 10000 = failed * 10000 * p := by
    rw [Nat.mul_assoc, Nat.mul_comm p 10000, ← Nat.mul_assoc]
  have h4 : failed * 10000 * p ≤ thrBps * lines * p := Nat.mul_le_mul_right _ h
  rw [h3] at h2
  exact Nat.le_trans h2 h4

/-- The default pick. Candidates are ranked on energy alone (A8, A9); stake is
not an input, so no amount of stake changes which entry is picked. Draft 51
removes the Draft 49 demotion rule, the one place stake touched a pick. -/
def pick (energyRank : Nat) (_stake : Nat) : Nat := energyRank

theorem pick_ignores_stake (e s s' : Nat) : pick e s = pick e s' := rfl

/-- Treasury vesting (Draft 51, constitution): nothing before the cliff, then
linear over `dur`, fully vested at `cliff + dur`. Paid volume is not an input,
so faking volume unlocks nothing. Months: cliff 12, dur 36. -/
def vested (total cliff dur t : Nat) : Nat :=
  if t < cliff then 0 else min total (total * (t - cliff) / dur)

def vestedGiven (total cliff dur t : Nat) (_paidVolume : Nat) : Nat :=
  vested total cliff dur t

theorem vest_ignores_volume (total cliff dur t v v' : Nat) :
    vestedGiven total cliff dur t v = vestedGiven total cliff dur t v' := rfl

theorem vest_zero_before_cliff (total cliff dur t : Nat) (h : t < cliff) :
    vested total cliff dur t = 0 := by
  simp [vested, h]

theorem vest_le_total (total cliff dur t : Nat) : vested total cliff dur t ≤ total := by
  unfold vested; split
  · exact Nat.zero_le _
  · exact Nat.min_le_left _ _

theorem vest_monotone (total cliff dur t t' : Nat) (h : t ≤ t') :
    vested total cliff dur t ≤ vested total cliff dur t' := by
  unfold vested
  by_cases h1 : t < cliff
  · simp [h1]
  · have h2 : ¬ t' < cliff := by omega
    simp only [h1, h2, ↓reduceIte]
    have hm : total * (t - cliff) ≤ total * (t' - cliff) := Nat.mul_le_mul_left _ (by omega)
    have hd : total * (t - cliff) / dur ≤ total * (t' - cliff) / dur := Nat.div_le_div_right hm
    omega

theorem vest_full_at_end (total cliff dur t : Nat) (hd : 0 < dur) (h : cliff + dur ≤ t) :
    vested total cliff dur t = total := by
  have h1 : ¬ t < cliff := by omega
  have hm : total * dur ≤ total * (t - cliff) := Nat.mul_le_mul_left _ (by omega)
  have hq : total ≤ total * (t - cliff) / dur :=
    (Nat.le_div_iff_mul_le hd).mpr hm
  simp only [vested, h1, ↓reduceIte]
  omega

/-- Reputation that travels counts a paid use only when the payer has a record
and the domain's escrow was claimed by a wallet other than the contributor's.
An unclaimed domain (`none`) or the contributor's own counts nothing. -/
def repCounts (payerHasRecord : Bool) (claimant : Option Nat) (contributor : Nat) : Bool :=
  payerHasRecord && match claimant with
    | some w => w != contributor
    | none => false

theorem own_domain_never_counts (r : Bool) (c : Nat) : repCounts r (some c) c = false := by
  simp [repCounts]

theorem unclaimed_domain_never_counts (r : Bool) (c : Nat) : repCounts r none c = false := by
  simp [repCounts]

theorem no_record_never_counts (cl : Option Nat) (c : Nat) : repCounts false cl c = false := by
  simp [repCounts]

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
#print axioms Unb.claims_within_deposit
#print axioms Unb.covered_lines_paid_in_full
#print axioms Unb.spent_forever
#print axioms Unb.split_never_lowers_pledge
#print axioms Unb.withheld_never_exceeds_claimed
#print axioms Unb.zero_start_reaches_requirement
#print axioms Unb.zero_start_pays_half
#print axioms Unb.total_pledge_at_least_k_earnings
#print axioms Unb.withhold_pays_at_least_half
#print axioms Unb.refund_avoidance_bounded
#print axioms Unb.passed_lines_keep_right
#print axioms Unb.vest_monotone
#print axioms Unb.vest_full_at_end
#print axioms Unb.own_domain_never_counts

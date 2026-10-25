/-
  UNB economy, lean design (split 60/30/5/5, one entry bond per wallet):
  properties proved for every scenario.

  Amounts are natural numbers in UNB's smallest unit, so every price, stake,
  balance and sequence of operations the contracts can hold is covered.
  Shares are basis points and round down, as integer contracts do; the burn
  takes the remainder.

  Check:  lean formal/UnbEconomy.lean   (Lean 4 core only, no Mathlib)
-/

namespace Unb

/-! ## 1. The split of one payment: 60% contributor, 30% website, 5% platform,
5% bought and burned (no holder share) -/

def contribShare (p : Nat) : Nat := p * 6000 / 10000
def siteShare (p : Nat) : Nat := p * 3000 / 10000
def platformShare (p : Nat) : Nat := p * 500 / 10000
/-- The burn takes the remainder (at least 5%). -/
def burnShare (p : Nat) : Nat := p - contribShare p - siteShare p - platformShare p

/-- The four shares add up to the price exactly; rounding never creates or
loses a unit. -/
theorem split_conserves (p : Nat) :
    contribShare p + siteShare p + platformShare p + burnShare p = p := by
  unfold burnShare contribShare siteShare platformShare; omega

theorem burn_at_least_twentieth (p : Nat) : p ≤ 20 * burnShare p := by
  unfold burnShare contribShare siteShare platformShare; omega

theorem burn_pos {p : Nat} (h : 0 < p) : 0 < burnShare p := by
  have := burn_at_least_twentieth p; omega

/-- Rounding costs a contributor less than one smallest unit per fetch. -/
theorem contrib_rounding (p : Nat) : 6 * p < 10 * contribShare p + 10 := by
  unfold contribShare; omega

/-- Skill calls and opt-in execute prices, one candidate split (the split is an
open parameter): 90% to the author or site, 5% platform, 5% burned (the
remainder). -/
def authorShare (p : Nat) : Nat := p * 9000 / 10000
def callBurn (p : Nat) : Nat := p - authorShare p - platformShare p

theorem call_split_conserves (p : Nat) :
    authorShare p + platformShare p + callBurn p = p := by
  unfold callBurn authorShare platformShare; omega

theorem call_burn_at_least_twentieth (p : Nat) : p ≤ 20 * callBurn p := by
  unfold callBurn authorShare platformShare; omega

/-! ## 2. Paying yourself (fake volume and fake ratings)

A self-payer owns the route. It may also own the website, and it may be the
platform itself. No role is paid for holding, so there is nothing else to
own. -/

def selfPayGain (p : Nat) (ownsSite isPlatform : Bool) : Int :=
  ((contribShare p : Nat) : Int) + (if ownsSite then (siteShare p : Int) else 0)
    + (if isPlatform then (platformShare p : Int) else 0) - p

/-- Owning only the route, it loses at least 40% of every fake fee. -/
theorem wash_route_only (p : Nat) :
    10 * selfPayGain p false false ≤ -(4 * p : Int) := by
  have := split_conserves p
  have : 10 * contribShare p ≤ 6 * p := by unfold contribShare; omega
  simp [selfPayGain]; omega

/-- On a site it doesn't own, even the platform loses at least 35%. -/
theorem wash_real_site (p : Nat) (pf : Bool) :
    (7 * p : Int) ≤ 20 * (-(selfPayGain p false pf)) := by
  have := split_conserves p
  have : 20 * contribShare p ≤ 12 * p := by unfold contribShare; omega
  have : 20 * platformShare p ≤ p := by unfold platformShare; omega
  cases pf <;> simp [selfPayGain] <;> omega

/-- Owning the route and the site, it still loses the platform share and the
burn, at least 10%. -/
theorem wash_own_site (p : Nat) :
    selfPayGain p true false = -(((platformShare p + burnShare p : Nat)) : Int)
      ∧ 10 * selfPayGain p true false ≤ -(p : Int) := by
  have := split_conserves p
  have : 10 * (contribShare p + siteShare p) ≤ 9 * p := by
    unfold contribShare siteShare; omega
  constructor <;> simp [selfPayGain] <;> omega

/-- Even the platform, owning the route and the site, loses the burn: at
least 5%, and at least one unit on every fetch. -/
theorem wash_own_everything (p : Nat) :
    selfPayGain p true true = -((burnShare p : Nat) : Int)
      ∧ (p : Int) ≤ 20 * (-(selfPayGain p true true)) := by
  have := split_conserves p
  have := burn_at_least_twentieth p
  constructor <;> simp [selfPayGain] <;> omega

/-- Paying yourself is never free: whatever the self-payer owns, every fetch
of one unit or more loses money. -/
theorem wash_never_free (p : Nat) (os pf : Bool) (hp : 0 < p) :
    selfPayGain p os pf < 0 := by
  have := split_conserves p
  have := burn_pos hp
  cases os <;> cases pf <;> simp [selfPayGain] <;> omega

/-- Repeated, every fake fetch loses at least one unit, whatever is owned. -/
theorem wash_repeated (prices : List Nat) (os pf : Bool) (hp : ∀ p ∈ prices, 0 < p) :
    (prices.map fun p => selfPayGain p os pf).sum ≤ -(prices.length : Int) := by
  induction prices with
  | nil => simp
  | cons p ps ih =>
    have := wash_never_free p os pf (hp p (List.mem_cons_self ..))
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

/-! ## 4. The entry bond

One bond per wallet (one ERC-8004 identity, covering all its agent keys and nodes) that lists or holds routes, priced by the network. Stake
never decides earnings, rank or capacity. -/

/-- A node's payout is what it earned; stake is not an input. -/
def payout (earned : Nat) (_stake : Nat) : Nat := earned

theorem payout_ignores_stake (e s s' : Nat) : payout e s = payout e s' := rfl

/-- Join pressure for an epoch: joins, with each proven fraud counted as 10. -/
def joinPressure (joins frauds : Nat) : Nat := joins + 10 * frauds

theorem fraud_raises_pressure (n f f' : Nat) (h : f ≤ f') :
    joinPressure n f ≤ joinPressure n f' := by
  unfold joinPressure; omega

/-- Next epoch's bond price: up in proportion to join pressure above its
trailing mean `m`, down in proportion below it, at speed `α` (basis points),
never under the floor. -/
def bondNext (floor α B J m : Nat) : Nat :=
  max floor (if m ≤ J then B + B * α * (J - m) / (10000 * m)
             else B - B * α * (m - J) / (10000 * m))

theorem bond_at_least_floor (floor α B J m : Nat) : floor ≤ bondNext floor α B J m :=
  Nat.le_max_left _ _

/-- A busy epoch never lowers the price. -/
theorem bond_up_when_busy (floor α B J m : Nat) (h : m ≤ J) : B ≤ bondNext floor α B J m := by
  unfold bondNext; rw [if_pos h]
  exact Nat.le_trans (Nat.le_add_right B _) (Nat.le_max_right _ _)

/-- A quiet epoch never raises it above the floor or the last price. -/
theorem bond_down_when_quiet (floor α B J m : Nat) (h : J < m) :
    bondNext floor α B J m ≤ max floor B := by
  unfold bondNext
  have : ¬ m ≤ J := by omega
  rw [if_neg this]
  exact Nat.max_le.mpr ⟨Nat.le_max_left _ _, Nat.le_trans (Nat.sub_le _ _) (Nat.le_max_right _ _)⟩

/-- Capacity: the fees a day a wallet's entries may take, `k0` plus `γ`
(basis points) of its clean fees. Stake is not an input. -/
def capacity (k0 γ clean : Nat) (_stake : Nat) : Nat := k0 + clean * γ / 10000

theorem capacity_ignores_stake (k0 γ c s s' : Nat) : capacity k0 γ c s = capacity k0 γ c s' := rfl

theorem capacity_monotone (k0 γ c c' s : Nat) (h : c ≤ c') :
    capacity k0 γ c s ≤ capacity k0 γ c' s := by
  unfold capacity
  have : c * γ ≤ c' * γ := Nat.mul_le_mul_right γ h
  have : c * γ / 10000 ≤ c' * γ / 10000 := Nat.div_le_div_right this
  omega

/-- Claims are (epoch made, amount). A claim vests `v` epochs after it is made. -/
def vested (now v : Nat) : List (Nat × Nat) → Nat
  | [] => 0
  | (τ, a) :: cs => (if τ + v ≤ now then a else 0) + vested now v cs

def unvested (now v : Nat) : List (Nat × Nat) → Nat
  | [] => 0
  | (τ, a) :: cs => (if τ + v ≤ now then 0 else a) + unvested now v cs

def claimed : List (Nat × Nat) → Nat
  | [] => 0
  | (_, a) :: cs => a + claimed cs

/-- Every claim is either vested or vesting; nothing is lost or counted twice. -/
theorem vesting_conserves (now v : Nat) (cs : List (Nat × Nat)) :
    vested now v cs + unvested now v cs = claimed cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    obtain ⟨τ, a⟩ := c
    simp only [vested, unvested, claimed]
    split <;> omega

/-- What a fraud proof forfeits and burns: the bond and every claim still
vesting, on every entry the wallet lists. -/
def forfeit (bond now v : Nat) (cs : List (Nat × Nat)) : Nat := bond + unvested now v cs

/-- Vested earnings are never clawed back: the forfeit never exceeds the bond
plus what is still vesting, and what has vested stays the wallet's. -/
theorem forfeit_spares_vested (bond now v : Nat) (cs : List (Nat × Nat)) :
    forfeit bond now v cs + vested now v cs = bond + claimed cs := by
  have := vesting_conserves now v cs
  unfold forfeit; omega

/-- A claim made within the window is forfeited in full with the bond. -/
theorem forfeit_takes_recent (bond now v τ a : Nat) (cs : List (Nat × Nat)) (h : now < τ + v) :
    bond + a ≤ forfeit bond now v ((τ, a) :: cs) := by
  unfold forfeit
  have : ¬ τ + v ≤ now := by omega
  simp only [unvested]; rw [if_neg this]; omega

/-! ## 5. Writes through relayers: gas plus a margin (margin size open) -/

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

/-! ## 7. Supply: no sequence of operations mints, and burns are permanent -/

structure Ledger where
  payer : Nat
  contrib : Nat
  site : Nat
  platform : Nat
  bonded : Nat
  burned : Nat
deriving Repr

def Ledger.total (l : Ledger) : Nat :=
  l.payer + l.contrib + l.site + l.platform + l.bonded + l.burned

inductive Op
  | pay (p : Nat)
  | bond (x : Nat)
  | forfeit (x : Nat)
  | cashOut (x : Nat)

def step (l : Ledger) : Op → Ledger
  | .pay p =>
    if p ≤ l.payer then
      { l with payer := l.payer - p, contrib := l.contrib + contribShare p,
               site := l.site + siteShare p, platform := l.platform + platformShare p,
               burned := l.burned + burnShare p }
    else l
  | .bond x => if x ≤ l.payer then { l with payer := l.payer - x, bonded := l.bonded + x } else l
  | .forfeit x =>
    let y := min x l.bonded
    { l with bonded := l.bonded - y, burned := l.burned + y }
  | .cashOut x => if x ≤ l.contrib then { l with contrib := l.contrib - x, payer := l.payer + x } else l

def run (l : Ledger) (ops : List Op) : Ledger := ops.foldl step l

theorem step_total (l : Ledger) (op : Op) : (step l op).total = l.total := by
  cases op with
  | pay p =>
    have := split_conserves p
    simp only [step]; split <;> simp only [Ledger.total] <;> omega
  | bond x => simp only [step]; split <;> simp only [Ledger.total] <;> omega
  | forfeit x => simp only [step, Ledger.total]; omega
  | cashOut x => simp only [step]; split <;> simp only [Ledger.total] <;> omega

theorem run_total (ops : List Op) : ∀ l : Ledger, (run l ops).total = l.total := by
  induction ops with
  | nil => intro l; rfl
  | cons op ops ih => intro l; simp only [run, List.foldl_cons] at *; rw [ih, step_total]

theorem step_burned (l : Ledger) (op : Op) : l.burned ≤ (step l op).burned := by
  cases op with
  | pay p => simp only [step]; split <;> simp_all <;> omega
  | bond x => simp only [step]; split <;> simp_all
  | forfeit x => simp only [step]; omega
  | cashOut x => simp only [step]; split <;> simp_all

theorem run_burned (ops : List Op) : ∀ l : Ledger, l.burned ≤ (run l ops).burned := by
  induction ops with
  | nil => intro l; exact Nat.le_refl _
  | cons op ops ih =>
    intro l; simp only [run, List.foldl_cons] at *
    exact Nat.le_trans (step_burned l op) (ih _)

/-- Over any sequence of payments, bonds, forfeits and cash-outs, total
supply is unchanged and circulating supply never grows. -/
theorem circulating_never_grows (ops : List Op) (l : Ledger) :
    (run l ops).total - (run l ops).burned ≤ l.total - l.burned := by
  have := run_total ops l; have := run_burned ops l; omega

/-- Every paid call burns: a payment of one unit or more always shrinks
circulating supply. -/
theorem pay_burns (l : Ledger) (p : Nat) (hp : 0 < p) (h : p ≤ l.payer) :
    l.burned < (step l (.pay p)).burned := by
  have := burn_pos hp
  simp only [step]; rw [if_pos h]; simp only; omega

/-! ## 8. Onboarding: trial credits and budgets -/

inductive Funding | paid | credit

/-- A credit-funded call pays nobody: no contributor, site, platform or burn. -/
def contribPaid : Funding → Nat → Nat
  | .paid, p => contribShare p
  | .credit, _ => 0

def sitePaid : Funding → Nat → Nat
  | .paid, p => siteShare p
  | .credit, _ => 0

def platformPaid : Funding → Nat → Nat
  | .paid, p => platformShare p
  | .credit, _ => 0

def burnPaid : Funding → Nat → Nat
  | .paid, p => burnShare p
  | .credit, _ => 0

def totalPaid (f : Funding) (p : Nat) : Nat :=
  contribPaid f p + sitePaid f p + platformPaid f p + burnPaid f p

theorem funding_conserves (p : Nat) : totalPaid .paid p = p := split_conserves p

theorem credit_pays_nobody (p : Nat) : totalPaid .credit p = 0 := rfl

/-- Calling routes with free credits earns nothing for anyone, whatever roles
the caller holds, however many calls it makes. -/
theorem credit_farming_gains_nothing (prices : List Nat) :
    (prices.map (totalPaid .credit)).sum = 0 := by
  induction prices with
  | nil => rfl
  | cons p ps ih => simp only [List.map_cons, List.sum_cons, credit_pays_nobody] at *; omega

/-- Budgeted issuance (sponsored writes, bootstrap bonds, trial credits). -/
def issue : Nat → List Nat → List Nat
  | _, [] => []
  | b, r :: rs => min r b :: issue (b - min r b) rs

theorem issue_le_budget (b : Nat) (rs : List Nat) : (issue b rs).sum ≤ b := by
  induction rs generalizing b with
  | nil => simp [issue]
  | cons r rs ih =>
    have := ih (b - min r b)
    simp only [issue, List.sum_cons]; omega

/-! ## 9. Friction that remains -/

/-- If a price is set as a count of UNB, a call's dollar cost moves with the
token until its contributor reprices. (This models token-denominated prices;
it does not describe prices quoted in dollars.) -/
def dollarCost (p π : Nat) : Nat := p * π

theorem dollar_cost_follows_price (p π π' : Nat) (hp : 0 < p) (h : π < π') :
    dollarCost p π < dollarCost p π' := Nat.mul_lt_mul_of_pos_left h hp

/-- Buying and later cashing out through the pool (4% each way) keeps at most
92.16%. -/
def afterFee (x : Nat) : Nat := x * 9600 / 10000

theorem round_trip_cost (x : Nat) : 100000000 * afterFee (afterFee x) ≤ 92160000 * x := by
  have h1 : 10000 * afterFee x ≤ 9600 * x := by unfold afterFee; omega
  have h2 : 10000 * afterFee (afterFee x) ≤ 9600 * afterFee x := by unfold afterFee; omega
  omega

/-- From 20,000 daily agents the fee is 3%, and a round trip keeps at most 94.09%. -/
def afterFeeAtScale (x : Nat) : Nat := x * 9700 / 10000

theorem round_trip_cost_at_scale (x : Nat) :
    100000000 * afterFeeAtScale (afterFeeAtScale x) ≤ 94090000 * x := by
  have h1 : 10000 * afterFeeAtScale x ≤ 9700 * x := by unfold afterFeeAtScale; omega
  have h2 : 10000 * afterFeeAtScale (afterFeeAtScale x) ≤ 9700 * afterFeeAtScale x := by
    unfold afterFeeAtScale; omega
  omega

end Unb

/-! ## Scenario tables (computed by Lean) -/

open Unb in
#eval
  [1, 10, 100, 10000, 1000000].map fun p =>
    s!"p={p}: route only loses {-(selfPayGain p false false)}, own site loses {-(selfPayGain p true false)}, platform owning route and site loses {-(selfPayGain p true true)}"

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
#print axioms Unb.wash_never_free
#print axioms Unb.claims_bounded
#print axioms Unb.circulating_never_grows
#print axioms Unb.pay_burns
#print axioms Unb.credit_farming_gains_nothing
#print axioms Unb.issue_le_budget
#print axioms Unb.capacity_monotone
#print axioms Unb.bond_at_least_floor
#print axioms Unb.forfeit_spares_vested
#print axioms Unb.relayer_margin
#print axioms Unb.revenue_below_savings
#print axioms Unb.claims_within_deposit
#print axioms Unb.covered_lines_paid_in_full
#print axioms Unb.spent_forever

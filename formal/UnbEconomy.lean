/-
  UNB economy, lean design (route detail fees split 55/30/5/5/5, one entry
  bond per wallet): properties proved for every scenario.

  Amounts are natural numbers in a token's smallest unit (USDC's for payments
  since spec §41, UNB's for the bond and supply), so every price, stake,
  balance and sequence of operations the contracts can hold is covered.
  Shares are basis points and round down, as integer contracts do; the burn
  takes the remainder.

  Check:  lean formal/UnbEconomy.lean   (Lean 4 core only, no Mathlib)
-/

namespace Unb

/-! ## 1. The split of one route detail fee (spec §47.2, 27 October 2026):
55% contributor, 30% website escrow, 5% platform, 5% the holders that served
the use, 5% bought and burned (the remainder) -/

def contribShare (p : Nat) : Nat := p * 5500 / 10000
def siteShare (p : Nat) : Nat := p * 3000 / 10000
def platformShare (p : Nat) : Nat := p * 500 / 10000
/-- The serving holders' share: 5% of the fee, split among the holders that
served the use. Paid on passed lines and, for a payer with the refund right,
on failed lines too (section 10). -/
def holderShare (p : Nat) : Nat := p * 500 / 10000
/-- The burn takes the remainder (at least 5%). -/
def burnShare (p : Nat) : Nat :=
  p - contribShare p - siteShare p - platformShare p - holderShare p

/-- The five shares add up to the price exactly; rounding never creates or
loses a unit. -/
theorem split_conserves (p : Nat) :
    contribShare p + siteShare p + platformShare p + holderShare p + burnShare p = p := by
  unfold burnShare contribShare siteShare platformShare holderShare; omega

theorem burn_at_least_twentieth (p : Nat) : p ≤ 20 * burnShare p := by
  unfold burnShare contribShare siteShare platformShare holderShare; omega

theorem burn_pos {p : Nat} (h : 0 < p) : 0 < burnShare p := by
  have := burn_at_least_twentieth p; omega

/-- Rounding costs a contributor less than one smallest unit per fetch:
55% of p is under its share plus one. -/
theorem contrib_rounding (p : Nat) : 11 * p < 20 * contribShare p + 20 := by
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

A self-payer owns the route. It may also own the website, it may be the
platform itself, and it may own the holders that serve its own fetches. The
burn is never anyone's to own. Since §41 a self-payer pays in USDC and crosses
no pool, so the loss is exactly the shares it does not own. -/

def selfPayGain (p : Nat) (ownsSite isPlatform ownsHolders : Bool) : Int :=
  ((contribShare p : Nat) : Int) + (if ownsSite then (siteShare p : Int) else 0)
    + (if isPlatform then (platformShare p : Int) else 0)
    + (if ownsHolders then (holderShare p : Int) else 0) - p

/-- Owning only the route, it loses at least 45% of every fake fee. -/
theorem wash_route_only (p : Nat) :
    20 * selfPayGain p false false false ≤ -(9 * p : Int) := by
  have := split_conserves p
  have : 20 * contribShare p ≤ 11 * p := by unfold contribShare; omega
  simp [selfPayGain]; omega

/-- On a site it doesn't own, it loses at least the site's 30% and the burn,
35%, even as the platform owning the serving holders; and at least 40% unless
it owns the holders. -/
theorem wash_real_site (p : Nat) (pf oh : Bool) :
    (7 * p : Int) ≤ 20 * (-(selfPayGain p false pf oh))
      ∧ (oh = false → (2 * p : Int) ≤ 5 * (-(selfPayGain p false pf oh))) := by
  have := split_conserves p
  have : 20 * contribShare p ≤ 11 * p := by unfold contribShare; omega
  have : 20 * platformShare p ≤ p := by unfold platformShare; omega
  have : 20 * holderShare p ≤ p := by unfold holderShare; omega
  cases pf <;> cases oh <;> simp [selfPayGain] <;> omega

/-- Owning the route and the site, it still loses the platform share, the
holders' share and the burn, at least 15%. -/
theorem wash_own_site (p : Nat) :
    selfPayGain p true false false
        = -(((platformShare p + holderShare p + burnShare p : Nat)) : Int)
      ∧ 20 * selfPayGain p true false false ≤ -(3 * p : Int) := by
  have := split_conserves p
  have : 20 * (contribShare p + siteShare p) ≤ 17 * p := by
    unfold contribShare siteShare; omega
  constructor <;> simp [selfPayGain] <;> omega

/-- Owning the route, the site and the holders that serve it, it still loses
the platform share and the burn, at least 10%. -/
theorem wash_own_site_holders (p : Nat) :
    selfPayGain p true false true = -(((platformShare p + burnShare p : Nat)) : Int)
      ∧ 10 * selfPayGain p true false true ≤ -(p : Int) := by
  have := split_conserves p
  have : 10 * (contribShare p + siteShare p + holderShare p) ≤ 9 * p := by
    unfold contribShare siteShare holderShare; omega
  constructor <;> simp [selfPayGain] <;> omega

/-- Even the platform, owning the route, the site and the holders, loses the
burn: at least 5%, and at least one unit on every fetch. -/
theorem wash_own_everything (p : Nat) :
    selfPayGain p true true true = -((burnShare p : Nat) : Int)
      ∧ (p : Int) ≤ 20 * (-(selfPayGain p true true true)) := by
  have := split_conserves p
  have := burn_at_least_twentieth p
  constructor <;> simp [selfPayGain] <;> omega

/-- Paying yourself is never free: whatever the self-payer owns, every fetch
of one unit or more loses money. -/
theorem wash_never_free (p : Nat) (os pf oh : Bool) (hp : 0 < p) :
    selfPayGain p os pf oh < 0 := by
  have := split_conserves p
  have := burn_pos hp
  cases os <;> cases pf <;> cases oh <;> simp [selfPayGain] <;> omega

/-- Repeated, every fake fetch loses at least one unit, whatever is owned. -/
theorem wash_repeated (prices : List Nat) (os pf oh : Bool) (hp : ∀ p ∈ prices, 0 < p) :
    (prices.map fun p => selfPayGain p os pf oh).sum ≤ -(prices.length : Int) := by
  induction prices with
  | nil => simp
  | cons p ps ih =>
    have := wash_never_free p os pf oh (hp p (List.mem_cons_self ..))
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

/-! ## 4b. The bond fills from payouts (zero-stake start, whitepaper Draft 50/56)

A wallet posts nothing up front. While its bond `p` is below the network's
bond price `r`, half of each claim is held back into the bond, capped at the
shortfall; once the bond reaches the price, claims are paid in full. -/

/-- What is held back from a claim `a` while the bond `p` is below the
price `r`: half the claim (5000 bps, rounded down), capped at the shortfall. -/
def withheld (a p r : Nat) : Nat := min (a * 5000 / 10000) (r - p)

/-- What the earner is paid now. -/
def paidNow (a p r : Nat) : Nat := a - withheld a p r

/-- Nothing is lost: paid plus withheld is the claim. -/
theorem withhold_conserves (a p r : Nat) : paidNow a p r + withheld a p r = a := by
  unfold paidNow withheld
  omega

/-- The earner gets at least half of every claim. -/
theorem withhold_pays_at_least_half (a p r : Nat) : a ≤ 2 * paidNow a p r := by
  unfold paidNow withheld
  omega

/-- Withholding never pushes the bond past the price, and a wallet whose
bond already meets it is paid in full. -/
theorem withhold_within_shortfall (a p r : Nat) :
    p + withheld a p r ≤ max p r ∧ (r ≤ p → withheld a p r = 0) := by
  unfold withheld
  constructor <;> omega

/-! ## 4c. Zero-stake start: the bond fills from payouts (whitepaper Draft 50; per wallet since Draft 56)

No bond is locked before a wallet earns. A wallet starts at bond 0, and its
bond fills only from the withheld half of its own claims (§4b), up to the
network bond price. Write fees come out of the first claim batch. So a
contributor needs nothing before its first payout. The cost, stated plainly:
fraud by a wallet that was never paid has no bond to burn. -/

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

/-! ## 5. Repayment at gas plus a margin (the write relayer was removed by spec §79; this models the burnBatch caller's repayment) -/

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
  holders : Nat
  bonded : Nat
  burned : Nat
deriving Repr

def Ledger.total (l : Ledger) : Nat :=
  l.payer + l.contrib + l.site + l.platform + l.holders + l.bonded + l.burned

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
               holders := l.holders + holderShare p, burned := l.burned + burnShare p }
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

/-- A credit-funded call pays nobody: no contributor, site, platform, holder or
burn. -/
def contribPaid : Funding → Nat → Nat
  | .paid, p => contribShare p
  | .credit, _ => 0

def sitePaid : Funding → Nat → Nat
  | .paid, p => siteShare p
  | .credit, _ => 0

def platformPaid : Funding → Nat → Nat
  | .paid, p => platformShare p
  | .credit, _ => 0

def holderPaid : Funding → Nat → Nat
  | .paid, p => holderShare p
  | .credit, _ => 0

def burnPaid : Funding → Nat → Nat
  | .paid, p => burnShare p
  | .credit, _ => 0

def totalPaid (f : Funding) (p : Nat) : Nat :=
  contribPaid f p + sitePaid f p + platformPaid f p + holderPaid f p + burnPaid f p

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

/-! ## 10. Draft 51 rules: earned refund right, stake out of picks, time vesting,
reputation that cannot be laundered

Each rule from the whitepaper's "Governing the commons" (Draft 51), stated as
arithmetic the contracts and the default client will run. -/

/-- The right not to pay for a failed use. A payer holds it once it has signed
at least `minLines` paid lines and its failure rate is at most `thrBps` basis
points. Draft 51 values: 20 lines and 2500 (25%). -/
def refundRight (minLines thrBps lines failed : Nat) : Bool :=
  decide (minLines ≤ lines) && decide (failed * 10000 ≤ thrBps * lines)

/-- What a line its payer marks failed still pays. With the right, the serving
holders' 5% (`holderShare`, the same share a passed line pays them; spec §47.2,
replacing §38's 10%) and nothing to the contributor or the site; without it,
the whole fee, as if paid on fetch. -/
def failedLinePays (right : Bool) (p : Nat) : Nat :=
  if right then holderShare p else p

/-- A failed line always pays the serving holders their 5% (rounded down, as on
a passed line), with or without the right: failing is never free. -/
theorem failed_line_pays_holders (right : Bool) (p : Nat) :
    holderShare p ≤ failedLinePays right p ∧ holderShare p = p / 20 := by
  unfold failedLinePays holderShare
  constructor
  · split <;> omega
  · omega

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
def treasuryVested (total cliff dur t : Nat) : Nat :=
  if t < cliff then 0 else min total (total * (t - cliff) / dur)

def vestedGiven (total cliff dur t : Nat) (_paidVolume : Nat) : Nat :=
  treasuryVested total cliff dur t

theorem vest_ignores_volume (total cliff dur t v v' : Nat) :
    vestedGiven total cliff dur t v = vestedGiven total cliff dur t v' := rfl

theorem vest_zero_before_cliff (total cliff dur t : Nat) (h : t < cliff) :
    treasuryVested total cliff dur t = 0 := by
  simp [treasuryVested, h]

theorem vest_le_total (total cliff dur t : Nat) : treasuryVested total cliff dur t ≤ total := by
  unfold treasuryVested; split
  · exact Nat.zero_le _
  · exact Nat.min_le_left _ _

theorem vest_monotone (total cliff dur t t' : Nat) (h : t ≤ t') :
    treasuryVested total cliff dur t ≤ treasuryVested total cliff dur t' := by
  unfold treasuryVested
  by_cases h1 : t < cliff
  · simp [h1]
  · have h2 : ¬ t' < cliff := by omega
    simp only [h1, h2, ↓reduceIte]
    have hm : total * (t - cliff) ≤ total * (t' - cliff) := Nat.mul_le_mul_left _ (by omega)
    have hd : total * (t - cliff) / dur ≤ total * (t' - cliff) / dur := Nat.div_le_div_right hm
    omega

theorem vest_full_at_end (total cliff dur t : Nat) (hd : 0 < dur) (h : cliff + dur ≤ t) :
    treasuryVested total cliff dur t = total := by
  have h1 : ¬ t < cliff := by omega
  have hm : total * dur ≤ total * (t - cliff) := Nat.mul_le_mul_left _ (by omega)
  have hq : total ≤ total * (t - cliff) / dur :=
    (Nat.le_div_iff_mul_le hd).mpr hm
  simp only [treasuryVested, h1, ↓reduceIte]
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

/-! ## 11. Bounties (spec §42, 27 October 2026; values proposed)

A buyer posts a bounty of `B` in USDC's smallest unit. At payout the escrowed
USDC is swapped through the pool, which keeps a fee of `f` basis points (400,
4%, at launch), and the UNB bought is split 90 / 5 / 5 like a skill call
(`authorShare`, `platformShare`, `callBurn`): builder, platform, burn. The
rewards reserve adds a match worth `m` basis points of the bounty (proposed
500, 5%, the burn share b). Every amount is valued in USDC's smallest unit at
the swap's price, so UNB's price does not enter. A self-funded bounty is one
whose funder is also the builder. -/

/-- The UNB a bounty buys at payout, valued in USDC units: the bounty less the
pool fee. -/
def bountySwap (f B : Nat) : Nat := B * (10000 - f) / 10000

/-- At the launch fee of 4% this is the pool step `afterFee` of section 9. -/
theorem bounty_swap_at_launch (B : Nat) : bountySwap 400 B = afterFee B := by
  simp [bountySwap, afterFee]

/-- The reserve's match: worth `m` basis points of the amount it is measured on. -/
def bountyMatch (m amount : Nat) : Nat := amount * m / 10000

/-- What a self-funding builder gets back: the builder's 90% of the UNB bought,
plus the match measured on the bounty posted. -/
def bountyBack (f m B : Nat) : Nat := authorShare (bountySwap f B) + bountyMatch m B

/-- **A self-funded bounty never profits.** With the match no larger than the
burn (m ≤ 5%) and any pool fee up to 50%, a funder that builds its own bounty
gets back at most what the swap kept: it loses at least the pool fee, and
`B - bountyBack` is never negative. -/
theorem bounty_self_funding_loses (f m B : Nat) (hf : f ≤ 5000) (hm : m ≤ 500) :
    bountyBack f m B ≤ bountySwap f B := by
  unfold bountyBack bountyMatch authorShare bountySwap
  have h1 : B * m ≤ B * 500 := Nat.mul_le_mul_left _ hm
  have h2 : B * 5000 ≤ B * (10000 - f) := Nat.mul_le_mul_left _ (by omega)
  omega

/-- What a funder gets back if it is also the platform and the pool's only
liquidity provider, so the pool fee and the platform's 5% come back to it
too; only the burn is lost. The match is measured on `base`. -/
def bountyOwnerBack (f m B base : Nat) : Nat :=
  (B - bountySwap f B) + authorShare (bountySwap f B)
    + platformShare (bountySwap f B) + bountyMatch m base

/-- Mirror of `wash_profitable`: with a match above the burn (m > 5%), that
funder profits from any self-funded bounty of 30,000 units ($0.03) or more,
whatever the pool fee. So m ≤ b is needed. -/
theorem bounty_match_over_burn_profits (f m B : Nat) (hm : 500 < m) (hB : 30000 ≤ B) :
    B < bountyOwnerBack f m B B := by
  unfold bountyOwnerBack bountyMatch authorShare platformShare bountySwap
  have h1 : B * 501 ≤ B * m := Nat.mul_le_mul_left _ (by omega)
  have h2 : B * (10000 - f) ≤ B * 10000 := Nat.mul_le_mul_left _ (by omega)
  omega

/-- With the match measured on the bounty posted, m = 5% is not enough for that
funder: at the 4% launch fee a $1 bounty (1,000,000 units) returns $1.002,
because the match is on the dollar posted while the burn is on the UNB
bought, and the pool fee comes back to it as liquidity provider. -/
theorem bounty_posted_match_leaks :
    bountyOwnerBack 400 500 1000000 1000000 = 1002000 := by decide

/-- Measured on the UNB the bounty bought, a match of at most 5% never lets
any self-funder profit, platform and liquidity provider included, at any pool
fee: everything it can get back is at most the bounty. -/
theorem bounty_bought_match_never_profits (f m B : Nat) (hm : m ≤ 500) :
    bountyOwnerBack f m B (bountySwap f B) ≤ B := by
  have hb := call_burn_at_least_twentieth (bountySwap f B)
  have hs := call_split_conserves (bountySwap f B)
  have hx : bountySwap f B ≤ B := by
    unfold bountySwap
    have : B * (10000 - f) ≤ B * 10000 := Nat.mul_le_mul_left _ (by omega)
    omega
  have hmm : bountySwap f B * m ≤ bountySwap f B * 500 := Nat.mul_le_mul_left _ hm
  unfold bountyOwnerBack bountyMatch
  omega

/-! ## 12. Capability bounties: launch sponsorship and agent commitments
(spec §80, 2 November 2026; proposed)

A capability is a domain and one task. Two kinds of money pay for it.

*Launch sponsorship.* On every passed paid call on a new capability the
reserve pays the route's builder 20% of the call price and the payer 10%,
both in UNB at the call's value, on top of the 55/30/5/5/5 split. Nothing is
paid when the builder or the payer owns the site, and a site that later
claims its escrow has every sponsorship ever paid on its domain deducted from
the claim first. Amounts here are in USDC's smallest unit at the value the
sponsorship was paid at; the UNB conversion itself is not modelled.

*Agent commitments.* An agent commits UNB to a capability (no swap: bounties
are posted, escrowed and paid in UNB, owner, 2 November 2026). It is released
to the builder when other agents' passed paid volume reaches 2.5× its value
`C`, a sponsored call counting 1/4, and is then split 90/5/5. `C` is the
commitment's value in USDC's smallest unit at the rate the release is measured
at (R8.28); that rate is not modelled. -/

def sponsorBuilder (p : Nat) : Nat := p * 2000 / 10000
def sponsorPayer (p : Nat) : Nat := p * 1000 / 10000
def sponsorShare (p : Nat) : Nat := sponsorBuilder p + sponsorPayer p

/-- Sponsorship on a call never exceeds the site's escrow share of it, so the
deduction from a later escrow claim always fits inside that claim. -/
theorem sponsor_le_site (p : Nat) : sponsorShare p ≤ siteShare p := by
  unfold sponsorShare sponsorBuilder sponsorPayer siteShare; omega

/-- Over any run of calls on a domain, the sponsorship paid is at most the
escrow they put aside. -/
theorem sponsor_sum_le_site_sum (ps : List Nat) :
    (ps.map sponsorShare).sum ≤ (ps.map siteShare).sum := by
  induction ps with
  | nil => simp
  | cons p ps ih =>
    have := sponsor_le_site p
    simp only [List.map_cons, List.sum_cons]; omega

/-- What a self-payer gets back on a foreign domain while it is sponsored,
owning the route, the serving node and the paying wallet, and optionally the
platform: contributor 55%, server 5%, sponsorship 20% + 10%. -/
def sponsoredBack (p : Nat) (isPlatform : Bool) : Nat :=
  contribShare p + holderShare p + sponsorShare p
    + (if isPlatform then platformShare p else 0)

/-- **Sponsored self-payment loses at least 10%.** On a domain it doesn't
own, an attacker owning route, server and payer recovers at most 90% of every
fake dollar: 55 + 5 + 20 + 10. As the platform too, at most 95%. -/
theorem sponsored_wash_bound (p : Nat) :
    10 * sponsoredBack p false ≤ 9 * p ∧ 20 * sponsoredBack p true ≤ 19 * p := by
  unfold sponsoredBack sponsorShare sponsorBuilder sponsorPayer contribShare holderShare
    platformShare
  constructor <;> simp <;> omega

/-- Every sponsored fake call of one unit or more loses money. -/
theorem sponsored_wash_never_free (p : Nat) (pf : Bool) (hp : 0 < p) :
    sponsoredBack p pf < p := by
  have := sponsored_wash_bound p
  cases pf <;> simp at * <;> omega

/-- The site owner's case. It collected sponsorship on its domain before it
claimed (as builder and payer), then claims the escrow less every
sponsorship paid there: 55 + 5 + 30 + (30 − 30) = 90. -/
def ownSiteSponsoredBack (p : Nat) : Nat :=
  contribShare p + holderShare p + sponsorShare p + (siteShare p - sponsorShare p)

theorem own_site_sponsored_bound (p : Nat) :
    ownSiteSponsoredBack p = contribShare p + holderShare p + siteShare p
      ∧ 10 * ownSiteSponsoredBack p ≤ 9 * p := by
  have := sponsor_le_site p
  unfold ownSiteSponsoredBack
  constructor
  · omega
  · unfold contribShare holderShare siteShare at *; omega

/-- Without the deduction, owning the site would recover 120%: the
deduction is what keeps it a loss. -/
theorem own_site_no_deduction_profits :
    contribShare 1000000 + holderShare 1000000 + sponsorShare 1000000
      + siteShare 1000000 = 1200000 := by decide

/-! ### Agent commitments -/

/-- The builder's UNB from a released commitment of value `C`: 90% of it,
with no swap. -/
def commitGain (C : Nat) : Nat := authorShare C

theorem commit_gain_le (C : Nat) : 1000 * commitGain C ≤ 900 * C := by
  unfold commitGain authorShare; omega

/-- Counted volume, four times over: an unsponsored dollar counts 4, a
sponsored dollar 1. A commitment releases when this reaches 10 C (2.5 C). -/
def counted4 (U S : Nat) : Nat := 4 * U + S

/-- Loss on one unsponsored fake call on a foreign domain, owning route,
server and payer: at least 40%. -/
theorem unsponsored_call_loss (p : Nat) :
    4 * p ≤ 10 * (p - (contribShare p + holderShare p)) := by
  unfold contribShare holderShare; omega

/-- Loss on one sponsored fake call, same owner: at least 10%. -/
theorem sponsored_call_loss (p : Nat) : p ≤ 10 * (p - sponsoredBack p false) := by
  have := sponsored_wash_bound p; omega

def unsponsoredLoss (ps : List Nat) : Nat :=
  (ps.map fun p => p - (contribShare p + holderShare p)).sum
def sponsoredLoss (ps : List Nat) : Nat :=
  (ps.map fun p => p - sponsoredBack p false).sum

theorem unsponsored_loss_sum (us : List Nat) : 4 * us.sum ≤ 10 * unsponsoredLoss us := by
  induction us with
  | nil => simp [unsponsoredLoss]
  | cons p ps ih =>
    have := unsponsored_call_loss p
    simp only [unsponsoredLoss, List.map_cons, List.sum_cons] at *; omega

theorem sponsored_loss_sum (ss : List Nat) : ss.sum ≤ 10 * sponsoredLoss ss := by
  induction ss with
  | nil => simp [sponsoredLoss]
  | cons p ps ih =>
    have := sponsored_call_loss p
    simp only [sponsoredLoss, List.map_cons, List.sum_cons] at *; omega

/-- **Releasing someone else's commitment by fake volume loses money.** On a
domain the attacker doesn't own, any mix of unsponsored fake calls `us` and
sponsored ones `ss` whose counted volume reaches 2.5 C costs at least C,
more than the at most 0.9 C the builder takes from the release. -/
theorem commit_release_loses (us ss : List Nat) (C : Nat) (hC : 0 < C)
    (hrel : 10 * C ≤ counted4 us.sum ss.sum) :
    C ≤ unsponsoredLoss us + sponsoredLoss ss
      ∧ commitGain C < unsponsoredLoss us + sponsoredLoss ss := by
  have h1 := unsponsored_loss_sum us
  have h2 := sponsored_loss_sum ss
  have h3 := commit_gain_le C
  unfold counted4 at hrel
  constructor <;> omega

/-- Even as the platform taking the 5% platform share of the release too,
the builder side of a release is under C: 0.95 C. -/
theorem commit_gain_platform_lt (C : Nat) (hC : 0 < C) :
    authorShare C + platformShare C < C := by
  unfold authorShare platformShare; omega

/-- **Open: on a domain the attacker owns, the release bound fails.** Owning
route, server, payer and site, an unsponsored fake dollar loses only 10%
(55 + 5 + 30 back). Releasing a 1 USDC commitment needs 2.5 USDC of volume,
costs 0.25 USDC, and pays 0.9 USDC. -/
theorem own_site_commit_profits :
    let U := 2500000
    let back := contribShare U + holderShare U + siteShare U
    U - back = 250000 ∧ commitGain 1000000 = 900000 ∧ U - back < commitGain 1000000 := by
  decide

/-- A candidate fix (not adopted): deduct commitments released on a domain by
volume from that site's escrow claim, as sponsorship is. Then the owning
attacker's release loses, for any counted volume reaching 2.5 C. -/
theorem own_site_commit_deducted_loses (U C : Nat) (hC : 0 < C) (hrel : 10 * C ≤ 4 * U) :
    contribShare U + holderShare U + (siteShare U - C) + commitGain C < U := by
  have h3 := commit_gain_le C
  unfold contribShare holderShare siteShare at *; omega

end Unb

/-! ## Scenario tables (computed by Lean) -/

open Unb in
#eval
  [1, 10, 100, 10000, 1000000].map fun p =>
    s!"p={p}: route only loses {-(selfPayGain p false false false)}, own site loses {-(selfPayGain p true false false)}, own site and holders loses {-(selfPayGain p true false true)}, platform owning route, site and holders loses {-(selfPayGain p true true true)}"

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
#print axioms Unb.wash_own_site_holders
#print axioms Unb.failed_line_pays_holders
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
#print axioms Unb.sponsored_wash_bound
#print axioms Unb.own_site_sponsored_bound
#print axioms Unb.commit_release_loses
#print axioms Unb.own_site_commit_profits
#print axioms Unb.withheld_never_exceeds_claimed
#print axioms Unb.zero_start_reaches_requirement
#print axioms Unb.zero_start_pays_half
#print axioms Unb.withhold_pays_at_least_half
#print axioms Unb.refund_avoidance_bounded
#print axioms Unb.passed_lines_keep_right
#print axioms Unb.vest_monotone
#print axioms Unb.vest_full_at_end
#print axioms Unb.own_domain_never_counts
#print axioms Unb.bounty_self_funding_loses
#print axioms Unb.bounty_match_over_burn_profits
#print axioms Unb.bounty_bought_match_never_profits

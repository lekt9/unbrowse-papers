/-
  UNB economy: properties proved for every scenario.

  Amounts are natural numbers in UNB's smallest unit, so every price, cost
  floor, stake, balance and sequence of operations the contracts can hold is
  covered. Shares are basis points and round down, as integer contracts do;
  the network takes the remainder. Source of the rules: notes/unb-spec.md
  §14, §15 and §17.

  Check:  lean formal/UnbEconomy.lean   (Lean 4 core only, no Mathlib)
-/

namespace Unb

/-! ## 1. The split of one route-detail payment -/

/-- Contributor share: 60%, rounded down. -/
def contribShare (p : Nat) : Nat := p * 6000 / 10000
/-- Website share: 30%, rounded down. -/
def siteShare (p : Nat) : Nat := p * 3000 / 10000
/-- Network share taken from the price: the remainder (at least 10%). -/
def netShare (p : Nat) : Nat := p - contribShare p - siteShare p
/-- Cost-floor top-up, paid on top of the price: max(0, cnet − netShare). -/
def topup (p cnet : Nat) : Nat := cnet - netShare p

/-- The three shares add up to the price exactly: rounding never creates or
loses a unit. -/
theorem split_conserves (p : Nat) :
    contribShare p + siteShare p + netShare p = p := by
  unfold netShare contribShare siteShare; omega

/-- The network's share is never below 10% of the price. -/
theorem net_at_least_tenth (p : Nat) : p ≤ 10 * netShare p := by
  unfold netShare contribShare siteShare; omega

/-- Any positive price pays the network at least one unit. -/
theorem net_pos {p : Nat} (h : 0 < p) : 0 < netShare p := by
  have := net_at_least_tenth p; omega

/-- The network receives exactly max(its share, cnet). -/
theorem network_receives_floor (p cnet : Nat) :
    netShare p + topup p cnet = max (netShare p) cnet := by
  unfold topup; omega

/-- What the payer pays equals what the three receivers get. -/
theorem payment_conserves (p cnet : Nat) :
    p + topup p cnet = contribShare p + siteShare p + (netShare p + topup p cnet) := by
  have := split_conserves p; omega

/-! ## 2. Paying yourself

A self-payer owns the route (it gets the contributor share back), may own the
website, and may control service nodes that receive up to `v` of the
network's receipts. `reservePays` is true while the rewards reserve covers
the top-up. -/

/-- Net change in a self-payer's holdings from one fake fetch. -/
def selfPayGain (p cnet : Nat) (siteOwned : Bool) (v : Nat) (reservePays : Bool) : Int :=
  let paid : Int := (p : Int) + (if reservePays then 0 else (topup p cnet : Int))
  let back : Int := (contribShare p : Int) + (if siteOwned then (siteShare p : Int) else 0)
                    + (min v (netShare p + topup p cnet) : Nat)
  back - paid

/-- Owning route and site, with no service nodes: the loss is exactly the
network's receipts, max(share, cnet). -/
theorem wash_full_control_loss (p cnet : Nat) :
    selfPayGain p cnet true 0 false = -((netShare p + topup p cnet : Nat) : Int) := by
  have := split_conserves p
  simp [selfPayGain]; omega

/-- ... which is at least 10% of the price ... -/
theorem wash_full_control_tenth (p cnet : Nat) :
    10 * selfPayGain p cnet true 0 false ≤ -(p : Int) := by
  rw [wash_full_control_loss]; have := net_at_least_tenth p; omega

/-- ... and at least the cost floor. -/
theorem wash_full_control_floor (p cnet : Nat) :
    selfPayGain p cnet true 0 false ≤ -(cnet : Int) := by
  rw [wash_full_control_loss]; unfold topup; omega

/-- Owning only the route: the loss is at least 40% of the price. -/
theorem wash_route_only (p cnet : Nat) :
    10 * selfPayGain p cnet false 0 false ≤ -(4 * p : Int) := by
  have := split_conserves p
  have h6 : 10 * contribShare p ≤ 6 * p := by unfold contribShare; omega
  simp [selfPayGain]; omega

/-- Strictly loss-making whenever the price or the floor is positive. -/
theorem wash_strict (p cnet : Nat) (h : 0 < p ∨ 0 < cnet) :
    selfPayGain p cnet true 0 false ≤ -1 := by
  rcases h with hp | hc
  · have := wash_full_control_tenth p cnet; omega
  · have := wash_full_control_floor p cnet; omega

/-- Over any sequence of fake fetches, each round loses at least one unit. -/
def washRounds (prices : List Nat) (cnet : Nat) : Int :=
  (prices.map fun p => selfPayGain p cnet true 0 false).sum

theorem wash_rounds_lose (prices : List Nat) (cnet : Nat) (hc : 0 < cnet) :
    washRounds prices cnet ≤ -(prices.length : Int) := by
  induction prices with
  | nil => simp [washRounds]
  | cons p ps ih =>
    have := wash_strict p cnet (Or.inr hc)
    simp only [washRounds, List.map_cons, List.sum_cons, List.length_cons] at *
    omega

/-- FINDING. If the self-payer also controls the service nodes that receive the
network's share (it chooses which holder serves the body, and can sit near its
own route in the hash table), paying itself costs nothing. -/
theorem wash_free_with_service_capture (p cnet : Nat) :
    selfPayGain p cnet true (netShare p + topup p cnet) false = 0 := by
  have := split_conserves p
  simp [selfPayGain]; omega

/-- FINDING. While the reserve pays the top-up, such a self-payer gains the
whole top-up on every fake fetch: the reserve can be drained. -/
theorem reserve_drain (p cnet : Nat) :
    selfPayGain p cnet true (netShare p + topup p cnet) true = (topup p cnet : Int) := by
  have := split_conserves p
  simp [selfPayGain]; omega

/-- Concretely: price 1 unit, cost floor 50 units, a gain of 49 per fetch. -/
example : selfPayGain 1 50 true 50 true = 49 := by decide

/-- Repeated n times, the drain is n top-ups: nothing in the price stops it. -/
theorem reserve_drain_rounds (n p cnet : Nat) :
    ((List.replicate n p).map fun q =>
        selfPayGain q cnet true (netShare q + topup q cnet) true).sum
      = (n * topup p cnet : Nat) := by
  induction n with
  | zero => simp
  | succ n ih =>
    simp only [List.replicate_succ, List.map_cons, List.sum_cons] at *
    rw [ih, reserve_drain]; push_cast; rw [Int.add_mul, Int.one_mul]; omega

/-- FIX. If top-ups pay only randomly assigned work (replays), so a self-payer
can capture at most the network share from its own price, it never profits,
reserve or not. -/
theorem fix_no_profit (p cnet v : Nat) (hv : v ≤ netShare p) (rp : Bool) :
    selfPayGain p cnet true v rp ≤ 0 := by
  have := split_conserves p
  cases rp <;> simp [selfPayGain] <;> omega

/-- ... and loses at least the part `r` of the share paid to random replays. -/
theorem fix_loss_replay_part (p cnet v r : Nat) (hv : v + r ≤ netShare p) (rp : Bool) :
    selfPayGain p cnet true v rp ≤ -(r : Int) := by
  have := split_conserves p
  cases rp <;> simp [selfPayGain] <;> omega

/-- The proposed replay floor, ρ = 50%: when at least half of the network share
from the price funds random replays, a self-payer controlling every node it can
choose loses at least that half on every fake fetch, about 5% of the price. -/
theorem replay_floor_half (p cnet v : Nat) (hv : v + netShare p / 2 ≤ netShare p) (rp : Bool) :
    selfPayGain p cnet true v rp ≤ -((netShare p / 2 : Nat) : Int) ∧
      p ≤ 20 * (netShare p / 2) + 10 := by
  refine ⟨fix_loss_replay_part p cnet v (netShare p / 2) hv rp, ?_⟩
  have := net_at_least_tenth p; omega

/-! ## 3. Misreporting failures

Of `n` fetches of an entry in an epoch, a payer claims `r` failed. Claimed
failures beyond the allowance `a` (the entry's replay-measured failure rate
times `n`) are charged anyway. -/

/-- Fetches charged: passes, plus claimed failures beyond the allowance. -/
def charged (n r a : Nat) : Nat := (n - r) + (r - a)

/-- Whatever it reports, a payer is charged for at least n − a fetches. -/
theorem charged_floor (n r a : Nat) (hr : r ≤ n) : n - a ≤ charged n r a := by
  unfold charged; omega

/-- Misreporting gains at most the slack between the measured allowance and
the true failures `f`. -/
theorem misreport_gain_bounded (n f r a : Nat) (hf : f ≤ n) (hr : r ≤ n) :
    charged n f a ≤ charged n r a + (a - f) := by
  unfold charged; omega

/-- FINDING. The other side: when replays measure fewer failures than truly
happen (a < f), an honest payer is charged for f − a calls that really failed. -/
theorem honest_overcharge (n f a : Nat) (hf : f ≤ n) :
    charged n f a = (n - f) + (f - a) := rfl

/-- If replays measure no more failures than truly happen, misreporting
gains nothing. -/
theorem no_gain_when_measured_le_true (n f r a : Nat) (hf : f ≤ n) (hr : r ≤ n)
    (ha : a ≤ f) : charged n f a ≤ charged n r a := by
  unfold charged; omega

/-! ## 4. No earning cap (spec §22)

The earning cap (§14) is removed: a node is paid everything it earns, with no
stake needed to earn and nothing held or lapsing. Its theorems and the friction
results about it (ramp-up losses, lock-don't-lapse) were removed with it. -/

/-! ## 5. Participation, and the ceiling on network revenue

Probabilities are basis points out of 10,000. `q` is the chance every
candidate fails, `f` the route fee (charged only on success), `cb` the cost
of the browser, `τ` the expected cost of time on failed attempts. -/

/-- If trying the network first is cheaper for the agent, the fee it expects
to pay is below the browser cost the network saves it. -/
theorem revenue_below_savings (f cb τ q : Nat) (hq : q ≤ 10000)
    (h : (10000 - q) * f + q * cb + 10000 * τ < 10000 * cb) :
    (10000 - q) * f < (10000 - q) * cb := by
  have e : 10000 * cb = (10000 - q) * cb + q * cb := by
    rw [← Nat.add_mul]; congr 1; omega
  omega

/-! ## 6. Supply: no sequence of operations mints

A ledger of the accounts a payment touches. Every operation either moves
units between accounts or burns them; operations that would overdraw do
nothing. -/

structure Ledger where
  payer : Nat
  contrib : Nat
  site : Nat
  network : Nat
  reserve : Nat
  staked : Nat
  burned : Nat
deriving Repr

def Ledger.total (l : Ledger) : Nat :=
  l.payer + l.contrib + l.site + l.network + l.reserve + l.staked + l.burned

inductive Op
  | pay (p cnet : Nat) (reservePays : Bool)
  | stake (x : Nat)
  | slash (x : Nat)
  | cashOut (x : Nat)   -- an earner sells to the payer side through the pool

def step (l : Ledger) : Op → Ledger
  | .pay p cnet rp =>
    let t := topup p cnet
    if rp then
      if p ≤ l.payer ∧ t ≤ l.reserve then
        { l with payer := l.payer - p, reserve := l.reserve - t,
                 contrib := l.contrib + contribShare p, site := l.site + siteShare p,
                 network := l.network + netShare p + t }
      else l
    else
      if p + t ≤ l.payer then
        { l with payer := l.payer - (p + t),
                 contrib := l.contrib + contribShare p, site := l.site + siteShare p,
                 network := l.network + netShare p + t }
      else l
  | .stake x => if x ≤ l.payer then { l with payer := l.payer - x, staked := l.staked + x } else l
  | .slash x =>
    let y := min x l.staked
    { l with staked := l.staked - y, burned := l.burned + y }
  | .cashOut x => if x ≤ l.contrib then { l with contrib := l.contrib - x, payer := l.payer + x } else l

def run (l : Ledger) (ops : List Op) : Ledger := ops.foldl step l

theorem step_total (l : Ledger) (op : Op) : (step l op).total = l.total := by
  cases op with
  | pay p cnet rp =>
    have := split_conserves p
    simp only [step]; repeat' split
    all_goals (simp only [Ledger.total]; try omega)
  | stake x => simp only [step]; split <;> simp only [Ledger.total] <;> omega
  | slash x => simp only [step, Ledger.total]; omega
  | cashOut x => simp only [step]; split <;> simp only [Ledger.total] <;> omega

/-- For every sequence of operations, total supply is unchanged. -/
theorem run_total (ops : List Op) : ∀ l : Ledger, (run l ops).total = l.total := by
  induction ops with
  | nil => intro l; rfl
  | cons op ops ih => intro l; simp only [run, List.foldl_cons] at *; rw [ih, step_total]

theorem step_burned (l : Ledger) (op : Op) : l.burned ≤ (step l op).burned := by
  cases op with
  | pay p cnet rp =>
    simp only [step]; repeat' split
    all_goals simp
  | stake x => simp only [step]; split <;> simp_all
  | slash x => simp only [step]; omega
  | cashOut x => simp only [step]; split <;> simp_all

/-- Burned units are never un-burned ... -/
theorem run_burned (ops : List Op) : ∀ l : Ledger, l.burned ≤ (run l ops).burned := by
  induction ops with
  | nil => intro l; exact Nat.le_refl _
  | cons op ops ih =>
    intro l; simp only [run, List.foldl_cons] at *
    exact Nat.le_trans (step_burned l op) (ih _)

/-- ... so circulating supply can only stay flat or shrink. -/
theorem circulating_never_grows (ops : List Op) (l : Ledger) :
    (run l ops).total - (run l ops).burned ≤ l.total - l.burned := by
  have := run_total ops l; have := run_burned ops l; omega

/-! ## 7. Verifier panels drawn with replacement

With seats drawn independently in proportion to stake, a coalition's chance
on each seat is its total stake over all stake. Splitting one identity's
stake into two leaves every total unchanged, so splitting gains nothing. -/

theorem split_identity_neutral (l r : List Nat) (s s1 s2 : Nat) (h : s1 + s2 = s) :
    (l ++ s1 :: s2 :: r).sum = (l ++ s :: r).sum := by
  simp [List.sum_append, List.sum_cons]; omega

/-! ## 8. Delegated stake (spec §20.2)

A node holds its own stake `o` and delegated stake `d`. It publishes the share
(basis points) of its earnings that goes to its delegators. -/

/-- Delegators' payout from a node's earnings `e` at share `b` (bps), rounded down. -/
def delegatorPayout (e b : Nat) : Nat := e * b / 10000
/-- What the node keeps. -/
def nodeKeeps (e b : Nat) : Nat := e - delegatorPayout e b

theorem delegatorPayout_le (e b : Nat) (hb : b ≤ 10000) : delegatorPayout e b ≤ e := by
  unfold delegatorPayout
  have h1 : e * b ≤ e * 10000 := Nat.mul_le_mul_left e hb
  have h2 : e * b / 10000 ≤ e * 10000 / 10000 := Nat.div_le_div_right h1
  rwa [Nat.mul_div_cancel e (by decide : 0 < 10000)] at h2

/-- The node's part plus its delegators' part is exactly what it earned. -/
theorem delegation_split_conserves (e b : Nat) (hb : b ≤ 10000) :
    nodeKeeps e b + delegatorPayout e b = e := by
  have := delegatorPayout_le e b hb; unfold nodeKeeps; omega

/-- Pro-rata slash of `x` across own stake `o` and delegated stake `d`: the
delegated part is rounded down, the node bears the remainder. -/
def slashDel (o d x : Nat) : Nat := x * d / (o + d)
def slashOwn (o d x : Nat) : Nat := x - slashDel o d x

private theorem sub_le_mul_div (o d x : Nat) (hx : x ≤ o + d) :
    x - o ≤ x * d / (o + d) := by
  by_cases h0 : o + d = 0
  · have : x = 0 := by omega
    subst this; simp
  · apply (Nat.le_div_iff_mul_le (Nat.pos_of_ne_zero h0)).2
    by_cases hxo : x ≤ o
    · simp [Nat.sub_eq_zero_of_le hxo]
    · obtain ⟨y, rfl⟩ := Nat.exists_eq_add_of_le (Nat.le_of_not_le hxo)
      have hy : y ≤ d := by omega
      have h1 : y * o ≤ d * o := Nat.mul_le_mul_right o hy
      have e1 : (o + y - o) * (o + d) = y * o + y * d := by
        rw [Nat.add_sub_cancel_left, Nat.mul_add]
      have e2 : (o + y) * d = o * d + y * d := Nat.add_mul o y d
      have e3 : d * o = o * d := Nat.mul_comm d o
      omega

/-- A slash never exceeds the stake, splits exactly, and takes no more from
either side than it holds. -/
theorem slash_split (o d x : Nat) (hx : x ≤ o + d) :
    slashOwn o d x + slashDel o d x = x ∧ slashDel o d x ≤ d ∧ slashOwn o d x ≤ o := by
  have hd : slashDel o d x ≤ d := by
    unfold slashDel
    by_cases h0 : o + d = 0
    · simp [h0]
    · apply (Nat.div_le_iff_le_mul_add_pred (Nat.pos_of_ne_zero h0)).2
      have : x * d ≤ (o + d) * d := Nat.mul_le_mul_right d hx
      have : (o + d) * d = d * (o + d) := Nat.mul_comm _ _
      omega
  have ho : x - o ≤ slashDel o d x := sub_le_mul_div o d x hx
  have hx2 : slashDel o d x ≤ x := by
    unfold slashDel
    by_cases h0 : o + d = 0
    · simp [h0]
    · have h1 : x * d ≤ x * (o + d) := Nat.mul_le_mul_left x (Nat.le_add_left d o)
      have h2 := Nat.div_le_div_right (c := o + d) h1
      rwa [Nat.mul_div_cancel x (Nat.pos_of_ne_zero h0)] at h2
  refine ⟨?_, hd, ?_⟩ <;> unfold slashOwn <;> omega

/- The 10% per-identity panel-weight cap and the 10% own-stake minimum were
removed (spec §23): panels are drawn by stake alone, with replacement, where
splitting an identity gains nothing (`split_identity_neutral`, §7). -/

/-! ## 9. Friction: what honest participants pay in money, capital and time -/

/-- What a payer actually pays per fetch: the price plus any cost-floor top-up. -/
def paid (p cnet : Nat) : Nat := p + topup p cnet

/-- FRICTION 1. Once the reserve ends, the cost floor is a price floor for
payers: whatever the contributor charges, a fetch costs at least c_net. -/
theorem paid_at_least_floor (p cnet : Nat) : cnet ≤ paid p cnet := by
  have := split_conserves p
  unfold paid topup; omega

/-- The floor binds exactly when the network's share of the price is below c_net,
which happens for every price below about 10 × c_net. -/
theorem floor_binds_iff (p cnet : Nat) : 0 < topup p cnet ↔ netShare p < cnet := by
  unfold topup; omega

theorem floor_binds_below_tenfold (p cnet : Nat) (h : 10 * (p + 1) ≤ 10 * cnet - 10) :
    0 < topup p cnet := by
  unfold topup netShare contribShare siteShare; omega

/-- FRICTION 2. Prices are set in UNB, so a call's dollar cost rises with the
token until its contributor reprices. -/
def dollarCost (p π : Nat) : Nat := p * π

theorem dollar_cost_follows_price (p π π' : Nat) (hp : 0 < p) (h : π < π') :
    dollarCost p π < dollarCost p π' := Nat.mul_lt_mul_of_pos_left h hp

/-- FRICTION 3. Funding in dollars and cashing out each cross the pool (0.5%
each way): a round trip keeps at most 99.0025% of the amount. -/
def afterFee (x : Nat) : Nat := x * 9950 / 10000

theorem round_trip_cost (x : Nat) : 100000000 * afterFee (afterFee x) ≤ 99002500 * x := by
  have h1 : 10000 * afterFee x ≤ 9950 * x := by unfold afterFee; omega
  have h2 : 10000 * afterFee (afterFee x) ≤ 9950 * afterFee x := by unfold afterFee; omega
  omega

/-- FRICTION 4. Rounding: the contributor loses less than one smallest unit per
fetch to rounding down. Negligible with many decimals, real with few. -/
theorem contrib_rounding (p : Nat) : 6 * p < 10 * contribShare p + 10 := by
  unfold contribShare; omega

/-! ## 10. Stake gates capacity, never earnings (spec §24) -/

/-- What a node is paid for an epoch: everything it earned. Stake is not an
argument, so no amount of stake, or lack of it, changes the payout. -/
def payout (earned : Nat) (_stake : Nat) : Nat := earned

theorem payout_ignores_stake (e s s' : Nat) : payout e s = payout e s' := rfl

/-- Listing capacity: with a pledge of `P` per listed entry, a node may list `n`
entries exactly when its stake covers `n · P`. -/
theorem listing_capacity (n P s : Nat) (hP : 0 < P) : n * P ≤ s ↔ n ≤ s / P :=
  (Nat.le_div_iff_mul_le hP).symm

/-- More stake never lowers capacity. -/
theorem capacity_monotone (s s' P : Nat) (h : s ≤ s') : s / P ≤ s' / P :=
  Nat.div_le_div_right h

/-- The relayer's write fee: gas at the pool's price plus a margin (bps). -/
def writeFee (gas marginBps : Nat) : Nat := gas + gas * marginBps / 10000

/-- A relayer is always reimbursed at least the gas it paid ... -/
theorem write_fee_covers_gas (gas m : Nat) : gas ≤ writeFee gas m := by
  unfold writeFee; omega

/-- ... and earns exactly the margin on top. -/
theorem relayer_margin (gas m : Nat) : writeFee gas m - gas = gas * m / 10000 := by
  unfold writeFee; omega

/-! ## 11. Onboarding: trial credits and budgets (spec §25) -/

/-- How a call is funded: paid from the payer's own UNB, or from trial credit. -/
inductive Funding | paid | credit

/-- Contributor and website shares by funding: a credit-funded call pays them nothing. -/
def contribPaid : Funding → Nat → Nat
  | .paid, p => contribShare p
  | .credit, _ => 0

def sitePaid : Funding → Nat → Nat
  | .paid, p => siteShare p
  | .credit, _ => 0

/-- Randomly assigned work receives the rest, and all of a credit. -/
def randomWork : Funding → Nat → Nat
  | .paid, p => netShare p
  | .credit, p => p

/-- Either way, the shares add up exactly to the price. -/
theorem funding_conserves (f : Funding) (p : Nat) :
    contribPaid f p + sitePaid f p + randomWork f p = p := by
  cases f
  · exact split_conserves p
  · simp [contribPaid, sitePaid, randomWork]

/-- A farmer who owns every route and site it calls with free credits receives
nothing from any number of credit calls: farming credits is pointless. -/
theorem credit_farming_gains_nothing (prices : List Nat) :
    (prices.map fun p => contribPaid .credit p + sitePaid .credit p).sum = 0 := by
  induction prices with
  | nil => rfl
  | cons p ps ih => simp only [List.map_cons, List.sum_cons, contribPaid, sitePaid] at *; omega

/-- Budgeted issuance (sponsored gas, seed stake, trial credits): requests are
granted in order until the epoch's budget runs out. -/
def issue : Nat → List Nat → List Nat
  | _, [] => []
  | b, r :: rs => min r b :: issue (b - min r b) rs

/-- However many identities ask, issuance never exceeds the budget. -/
theorem issue_le_budget (b : Nat) (rs : List Nat) : (issue b rs).sum ≤ b := by
  induction rs generalizing b with
  | nil => simp [issue]
  | cons r rs ih =>
    have := ih (b - min r b)
    simp only [issue, List.sum_cons]; omega

end Unb

/-! ## Scenario tables (computed by Lean) -/

open Unb in
#eval
  let prices := [1, 3, 10, 100, 10000, 1000000]
  let floors := [0, 5, 50]
  (prices.flatMap fun p => floors.map fun c =>
    s!"p={p} cnet={c}: own route+site loses {-(selfPayGain p c true 0 false)}, route only loses {-(selfPayGain p c false 0 false)}, with service nodes {selfPayGain p c true (netShare p + topup p c) false}, with service nodes and reserve {selfPayGain p c true (netShare p + topup p c) true}")

open Unb in
#eval
  [(100, 5, 5), (100, 5, 10), (100, 5, 0), (100, 0, 5)].map fun (n, f, a) =>
    s!"n={n} true failures={f} allowance={a}: honest pays {charged n f a}, claiming all failed pays {charged n n a}"

/-! ## Axioms used (only Lean's standard ones: propext, Quot.sound, Classical.choice) -/
#print axioms Unb.split_conserves
#print axioms Unb.wash_full_control_tenth
#print axioms Unb.reserve_drain_rounds
#print axioms Unb.fix_no_profit
#print axioms Unb.replay_floor_half
#print axioms Unb.no_gain_when_measured_le_true
#print axioms Unb.revenue_below_savings
#print axioms Unb.circulating_never_grows
#print axioms Unb.split_identity_neutral
#print axioms Unb.delegation_split_conserves
#print axioms Unb.slash_split

/-! ## Friction tables (computed by Lean) -/

open Unb in
#eval
  -- Cost floor: c_net = 50 units. What the payer pays, and the contributor's cut of it.
  [1, 10, 100, 400, 499, 500, 1000, 10000].map fun p =>
    s!"price {p}: payer pays {paid p 50}, contributor gets {contribShare p} ({contribShare p * 100 / paid p 50}% of what the payer pays)"

open Unb in
#eval
  -- Round trip through the pool on 1,000,000 units: fund in, then cash out.
  s!"1000000 in, {afterFee 1000000} after buying, {afterFee (afterFee 1000000)} after cashing out"

#print axioms Unb.round_trip_cost
#print axioms Unb.listing_capacity
#print axioms Unb.relayer_margin
#print axioms Unb.credit_farming_gains_nothing
#print axioms Unb.issue_le_budget

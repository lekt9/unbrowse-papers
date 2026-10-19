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

/-! ## 4. The earning cap: E ≤ a + S / k, everything in UNB -/

def capOf (a s k : Nat) : Nat := a + s / k
def released (e a s k : Nat) : Nat := min e (capOf a s k)
def held (e a s k : Nat) : Nat := e - capOf a s k

/-- Released plus held is exactly what was earned. -/
theorem cap_conserves (e a s k : Nat) : released e a s k + held e a s k = e := by
  unfold released held; omega

theorem released_le_cap (e a s k : Nat) : released e a s k ≤ capOf a s k := by
  unfold released; omega

theorem nothing_held_iff (e a s k : Nat) : held e a s k = 0 ↔ e ≤ capOf a s k := by
  unfold held; omega

/-- Staking k times the earnings above the allowance is always enough. -/
theorem enough_stake (e a s k : Nat) (hk : 0 < k) (h : k * (e - a) ≤ s) :
    e ≤ capOf a s k := by
  unfold capOf
  have : e - a ≤ s / k := (Nat.le_div_iff_mul_le hk).2 (by rw [Nat.mul_comm]; exact h)
  omega

/-- Price neutrality: valuing earnings and stake at any positive price leaves
the stake test unchanged, so a price fall never forces a node to buy. -/
theorem cap_price_neutral (e s k π : Nat) (hπ : 0 < π) :
    k * e * π ≤ s * π ↔ k * e ≤ s :=
  ⟨fun h => Nat.le_of_mul_le_mul_right h hπ, fun h => Nat.mul_le_mul_right π h⟩

/-- Under §14 (earnings fixed in dollars, stake valued at market price) a price
fall can break a cap that held: the stabiliser §17 gives up. -/
theorem dollar_cap_can_tighten :
    ∃ d s k π π' : Nat, π' < π ∧ k * d ≤ s * π ∧ ¬ k * d ≤ s * π' :=
  ⟨300, 100, 3, 10, 5, by decide⟩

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

/-- Delegation can only raise a node's earning cap. -/
theorem delegation_raises_cap (a o d k : Nat) : capOf a o k ≤ capOf a (o + d) k := by
  unfold capOf; have := Nat.div_le_div_right (c := k) (Nat.le_add_right o d); omega

/-- Price neutrality still holds with delegated stake counted in. -/
theorem cap_price_neutral_delegated (e o d k π : Nat) (hπ : 0 < π) :
    k * e * π ≤ (o + d) * π ↔ k * e ≤ o + d := cap_price_neutral e (o + d) k π hπ

/-- FINDING. A per-identity cap on panel weight bounds one identity ... -/
def cappedWeight (s cap : Nat) : Nat := min s cap

theorem capped_weight_le (s cap : Nat) : cappedWeight s cap ≤ cap := Nat.min_le_right s cap

/-- ... but splitting stake across identities defeats it: 30 units capped at 10
weigh 10 as one identity and 30 as three. The cap limits accidental
concentration through delegation, not a coalition that can split. -/
example : cappedWeight 30 10 < cappedWeight 10 10 + cappedWeight 10 10 + cappedWeight 10 10 := by decide

/-- Splitting never lowers total capped weight. -/
theorem split_never_lowers_capped (s1 s2 cap : Nat) :
    cappedWeight (s1 + s2) cap ≤ cappedWeight s1 cap + cappedWeight s2 cap := by
  simp only [cappedWeight, Nat.min_def]
  split <;> split <;> split <;> omega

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

/-- FRICTION 2. To keep everything earned in a month, a node needs k × (earnings −
allowance) at stake: the cap is a capital requirement of k months of earnings. -/
theorem stake_needed (e a s k : Nat) (hk : 0 < k) (h : held e a s k = 0) :
    k * (e - a) ≤ s := by
  have h1 : e ≤ capOf a s k := (nothing_held_iff e a s k).1 h
  unfold capOf at h1
  have h2 : e - a ≤ s / k := by generalize s / k = q at h1 ⊢; omega
  have h3 := (Nat.le_div_iff_mul_le hk).1 h2
  rw [Nat.mul_comm]; exact h3

/-- A node that starts with no UNB, earns `e` a month, and restakes everything
released. Earnings above the cap lapse after 30 days. -/
def rampStake (e a k : Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => rampStake e a k n + released e a (rampStake e a k n) k

def rampLost (e a k : Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => rampLost e a k n + held e a (rampStake e a k n) k

/-- Everything earned is either restaked or lost: nothing else happens to it. -/
theorem ramp_conserves (e a k n : Nat) : rampStake e a k n + rampLost e a k n = n * e := by
  induction n with
  | zero => simp [rampStake, rampLost]
  | succ n ih =>
    have := cap_conserves e a (rampStake e a k n) k
    simp only [rampStake, rampLost]; rw [Nat.succ_mul]; omega

/-- ALTERNATIVE (not decided). Instead of lapsing, earnings above the cap are
locked as the node's own stake. Liquid income is what the cap releases; nothing
is lost, and the locked part raises next month's cap. -/
def lockStake (e a k : Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => lockStake e a k n + held e a (lockStake e a k n) k

def lockLiquid (e a k : Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => lockLiquid e a k n + released e a (lockStake e a k n) k

/-- Under the alternative, every unit earned is either paid out or locked as
stake: nothing is ever lost. -/
theorem lock_conserves (e a k n : Nat) : lockLiquid e a k n + lockStake e a k n = n * e := by
  induction n with
  | zero => simp [lockStake, lockLiquid]
  | succ n ih =>
    have := cap_conserves e a (lockStake e a k n) k
    simp only [lockStake, lockLiquid]; rw [Nat.succ_mul]; omega

/-- FRICTION 3. Delegation cuts the capital a newcomer needs, but with own stake at
least 10% of the total it still needs a tenth of k × (earnings − allowance). -/
theorem own_stake_needed (e a o d k : Nat) (hself : o + d ≤ 10 * o)
    (hcap : k * (e - a) ≤ o + d) : k * (e - a) ≤ 10 * o := by
  omega

/-- FRICTION 4. Prices are set in UNB, so a call's dollar cost rises with the
token until its contributor reprices. -/
def dollarCost (p π : Nat) : Nat := p * π

theorem dollar_cost_follows_price (p π π' : Nat) (hp : 0 < p) (h : π < π') :
    dollarCost p π < dollarCost p π' := Nat.mul_lt_mul_of_pos_left h hp

/-- FRICTION 5. Funding in dollars and cashing out each cross the pool (0.5%
each way): a round trip keeps at most 99.0025% of the amount. -/
def afterFee (x : Nat) : Nat := x * 9950 / 10000

theorem round_trip_cost (x : Nat) : 100000000 * afterFee (afterFee x) ≤ 99002500 * x := by
  have h1 : 10000 * afterFee x ≤ 9950 * x := by unfold afterFee; omega
  have h2 : 10000 * afterFee (afterFee x) ≤ 9950 * afterFee x := by unfold afterFee; omega
  omega

/-- FRICTION 6. Rounding: the contributor loses less than one smallest unit per
fetch to rounding down. Negligible with many decimals, real with few. -/
theorem contrib_rounding (p : Nat) : 6 * p < 10 * contribShare p + 10 := by
  unfold contribShare; omega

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
#print axioms Unb.cap_price_neutral
#print axioms Unb.revenue_below_savings
#print axioms Unb.circulating_never_grows
#print axioms Unb.split_identity_neutral
#print axioms Unb.delegation_split_conserves
#print axioms Unb.slash_split
#print axioms Unb.split_never_lowers_capped

/-! ## Friction tables (computed by Lean) -/

open Unb in
#eval
  -- Ramp-up: a new node earning e a month (dollars, at a steady price), $50 allowance,
  -- k = 3, restaking everything released, no outside UNB and no delegators.
  let e := 1000; let a := 50; let k := 3
  (List.range 13).map fun n =>
    s!"month {n}: stake {rampStake e a k n}, lost so far {rampLost e a k n} of {n * e} earned"

open Unb in
#eval
  -- The alternative, same node: held earnings locked as stake instead of lapsing.
  let e := 1000; let a := 50; let k := 3
  (List.range 7).map fun n =>
    s!"month {n}: paid out {lockLiquid e a k n}, locked as stake {lockStake e a k n}, lost 0"

open Unb in
#eval
  -- Cost floor: c_net = 50 units. What the payer pays, and the contributor's cut of it.
  [1, 10, 100, 400, 499, 500, 1000, 10000].map fun p =>
    s!"price {p}: payer pays {paid p 50}, contributor gets {contribShare p} ({contribShare p * 100 / paid p 50}% of what the payer pays)"

open Unb in
#eval
  -- Round trip through the pool on 1,000,000 units: fund in, then cash out.
  s!"1000000 in, {afterFee 1000000} after buying, {afterFee (afterFee 1000000)} after cashing out"

#print axioms Unb.stake_needed
#print axioms Unb.ramp_conserves
#print axioms Unb.lock_conserves
#print axioms Unb.round_trip_cost

/-
  Every UNB economy setting as a knob (2026-10-22).

  Part 1: one fee's settlement under any knob setting, with the properties the
  owners care about proved for every setting that meets each gate's condition.
  Part 2 (Main.lean) enumerates every setting, evaluates the gates (which are the
  hypotheses of these theorems) and runs a Monte Carlo of the flywheel on each.

  Knobs
    settleUnb   : fees priced and paid in UNB (true) or USDC (false)
    prefund     : callers hold UNB and swap to USDC to pay (Lundy's round trip)
    burnBps     : share of each fee bought (USDC) or taken (UNB) and burned
    sliceBps    : share of the holders' cut paid as UNB locked for 30 days
    pledgeMonths: contributor pledge = this many months of earnings, in UNB (0 = $1 floor)
    withholdBps : while under-pledged, share of each payout held back into the pledge
    cap         : earnings capped by pledge (no withholding; must stake to earn)
    starter     : a lent $10 starter pledge per new route
    yieldBps    : share of the contributor cut paid to stakers by stake weight
    cBps, sBps  : contributor and site shares of the fee after burn; holders get the rest
-/

namespace Knobs

structure Cfg where
  settleUnb : Bool
  prefund : Bool
  burnBps : Nat
  sliceBps : Nat
  pledgeMonths : Nat
  withholdBps : Nat
  cap : Bool
  starter : Bool
  yieldBps : Nat
  cBps : Nat
  sBps : Nat
deriving Repr, BEq

/-- Settings the contracts would accept. -/
def Cfg.valid (c : Cfg) : Prop :=
  c.burnBps ≤ 10000 ∧ c.sliceBps ≤ 10000 ∧ c.withholdBps ≤ 10000 ∧
  c.yieldBps ≤ 10000 ∧ c.cBps + c.sBps ≤ 10000

def bp (x b : Nat) : Nat := x * b / 10000

theorem bp_le (x b : Nat) (h : b ≤ 10000) : bp x b ≤ x := by
  unfold bp
  have : x * b ≤ x * 10000 := Nat.mul_le_mul_left x h
  omega

/-- Where one fee `p` goes. `short` = the route's pledge is below its requirement. -/
structure Parts where
  burn : Nat
  site : Nat
  holderCash : Nat
  holderLocked : Nat
  yieldPool : Nat
  withheld : Nat
  contribCash : Nat
deriving Repr

def Parts.total (x : Parts) : Nat :=
  x.burn + x.site + x.holderCash + x.holderLocked + x.yieldPool + x.withheld + x.contribCash

def split (c : Cfg) (p : Nat) (short : Bool) : Parts :=
  let burn := bp p c.burnBps
  let net := p - burn
  let contrib := bp net c.cBps
  let site := bp net c.sBps
  let holders := net - contrib - site
  let yieldPool := bp contrib c.yieldBps
  let work := contrib - yieldPool
  let withheld := if short && !c.cap && c.pledgeMonths > 0 then bp work c.withholdBps else 0
  let locked := bp holders c.sliceBps
  { burn, site, holderCash := holders - locked, holderLocked := locked,
    yieldPool, withheld, contribCash := work - withheld }

/-! ### P1. Conservation: under every valid setting, a fee is split exactly. -/

theorem split_conserves (c : Cfg) (hv : c.valid) (p : Nat) (short : Bool) :
    (split c p short).total = p := by
  obtain ⟨hb, hs, hw, hy, hcs⟩ := hv
  have h1 := bp_le p c.burnBps hb
  have h2 : bp (p - bp p c.burnBps) c.cBps + bp (p - bp p c.burnBps) c.sBps
      ≤ p - bp p c.burnBps := by
    unfold bp
    have e : (p - p * c.burnBps / 10000) * c.cBps + (p - p * c.burnBps / 10000) * c.sBps
        ≤ (p - p * c.burnBps / 10000) * 10000 := by
      rw [← Nat.mul_add]; exact Nat.mul_le_mul_left _ hcs
    have a := Nat.div_mul_le_self ((p - p * c.burnBps / 10000) * c.cBps) 10000
    have b := Nat.div_mul_le_self ((p - p * c.burnBps / 10000) * c.sBps) 10000
    omega
  have h3 := bp_le (bp (p - bp p c.burnBps) c.cBps) c.yieldBps hy
  have h4 := bp_le (bp (p - bp p c.burnBps) c.cBps - bp (bp (p - bp p c.burnBps) c.cBps) c.yieldBps) c.withholdBps hw
  have h5 := bp_le (p - bp p c.burnBps - bp (p - bp p c.burnBps) c.cBps - bp (p - bp p c.burnBps) c.sBps) c.sliceBps hs
  simp only [split, Parts.total]
  split <;> omega

/-! ### P2. Customers: USDC pricing keeps the dollar price fixed whatever UNB does. -/

def dollarCost (c : Cfg) (fee π : Nat) : Nat := if c.settleUnb then fee * π else fee

theorem usd_price_stable (c : Cfg) (h : c.settleUnb = false) (f π π' : Nat) :
    dollarCost c f π = dollarCost c f π' := by simp [dollarCost, h]

theorem unb_price_moves (c : Cfg) (h : c.settleUnb = true) (f π π' : Nat)
    (hf : 0 < f) (hπ : π < π') : dollarCost c f π < dollarCost c f π' := by
  simp [dollarCost, h]; exact Nat.mul_lt_mul_of_pos_left hπ hf

/-! ### P3. Only work earns: with no stake yield, a payout doesn't depend on stake. -/

def stakePay (c : Cfg) (pool myStake totalStake : Nat) : Nat :=
  if c.yieldBps = 0 ∨ totalStake = 0 then 0 else pool * myStake / totalStake

theorem no_yield_stake_irrelevant (c : Cfg) (h : c.yieldBps = 0) (pool s s' t : Nat) :
    stakePay c pool s t = stakePay c pool s' t := by simp [stakePay, h]

/-- With stake yield on, holding alone earns: a staker with no routes is paid. -/
theorem yield_pays_holding (c : Cfg) (h : c.yieldBps ≠ 0) (pool : Nat) (hp : 0 < pool) :
    0 < stakePay c pool 1 1 := by simp [stakePay, h]; omega

/-! ### P4. Paying yourself never profits, unless stake yield is on. -/

/-- A self-dealer owning route, site and holders gets back everything except burn and
yield pool; with stake share `σ` (bps) of the yield it gets that part back too. -/
def selfRecover (c : Cfg) (p σ : Nat) : Nat :=
  let x := split c p false
  x.site + x.holderCash + x.holderLocked + x.withheld + x.contribCash + bp x.yieldPool σ

theorem wash_never_profits (c : Cfg) (hv : c.valid) (p σ : Nat) (hσ : σ ≤ 10000) :
    selfRecover c p σ ≤ p := by
  have := split_conserves c hv p false
  have := bp_le (split c p false).yieldPool σ hσ
  simp only [selfRecover, Parts.total] at *
  omega

/-- But stake yield pays for others' fees: income with zero own fees. -/
theorem yield_income_without_fees (c : Cfg) (h : c.yieldBps ≠ 0) (others : Nat)
    (hp : 0 < others) : 0 < stakePay c others 1 1 := yield_pays_holding c h others hp

/-! ### P5. A builder with no money is paid from the first call. -/

def day1Pay (c : Cfg) (p : Nat) : Nat :=
  if c.cap && !c.starter then 0 else (split c p true).contribCash

theorem solo_paid (c : Cfg) (p : Nat) (hcap : c.cap = false ∨ c.starter = true)
    (hw : c.withholdBps < 10000)
    (hwork : 0 < bp (p - bp p c.burnBps) c.cBps - bp (bp (p - bp p c.burnBps) c.cBps) c.yieldBps) :
    0 < day1Pay c p := by
  have key : ∀ w : Nat, 0 < w → bp w c.withholdBps < w := by
    intro w hw0
    unfold bp
    have : w * c.withholdBps < w * 10000 := Nat.mul_lt_mul_of_pos_left hw hw0
    omega
  have := key _ hwork
  rcases hcap with h | h <;> simp [day1Pay, split, h] <;> split <;> omega

theorem capped_unfunded_pays_nothing (c : Cfg) (h1 : c.cap = true) (h2 : c.starter = false)
    (p : Nat) : day1Pay c p = 0 := by simp [day1Pay, h1, h2]

/-! ### Gates: each is the hypothesis of a theorem above, decided per setting. -/

def gConserves (c : Cfg) : Bool :=
  c.burnBps ≤ 10000 && c.sliceBps ≤ 10000 && c.withholdBps ≤ 10000 &&
  c.yieldBps ≤ 10000 && c.cBps + c.sBps ≤ 10000          -- P1, P4
def gStablePrice (c : Cfg) : Bool := !c.settleUnb          -- P2
def gOnlyWorkEarns (c : Cfg) : Bool := c.yieldBps == 0     -- P3, P4
def gSoloPaid (c : Cfg) : Bool := (!c.cap || c.starter) && c.withholdBps < 10000  -- P5

theorem gConserves_sound (c : Cfg) (h : gConserves c = true) : c.valid := by
  simp [gConserves, Cfg.valid] at *; omega

/-! ### P6. Mining pool: pre-minted, so releases never exceed it (no new issuance).

`poolRun left wants` releases `min left want` each day and returns (left, released). -/

def poolRun : Nat → List Nat → Nat × Nat
  | left, [] => (left, 0)
  | left, w :: ws =>
    let r := min left w
    let t := poolRun (left - r) ws
    (t.1, r + t.2)

theorem pool_no_issuance (left : Nat) (ws : List Nat) :
    (poolRun left ws).1 + (poolRun left ws).2 = left := by
  induction ws generalizing left with
  | nil => simp [poolRun]
  | cons w ws ih =>
    have := ih (left - min left w)
    simp only [poolRun]
    omega

theorem pool_released_le (left : Nat) (ws : List Nat) : (poolRun left ws).2 ≤ left := by
  have := pool_no_issuance left ws; omega

/-! ### P7. Wash trading with a mining pool.

A self-dealer owning route and site recovers contributor, site and withheld parts and
its stake share of yield, plus `reward` of pool UNB (valued in the fee's unit). It
loses the burn and the platform (holders') cut. -/

def washRecoverPool (c : Cfg) (p reward σ : Nat) : Nat :=
  let x := split c p false
  x.site + x.withheld + x.contribCash + bp x.yieldPool σ + reward

/-- What a wash call costs the dealer: fee burn plus platform cut. -/
def washCost (c : Cfg) (p : Nat) : Nat :=
  let x := split c p false
  x.burn + x.holderCash + x.holderLocked

/-- Pool reward at or below burn + platform cut: washing never profits. -/
theorem wash_unprofitable_with_pool (c : Cfg) (hv : c.valid) (p reward σ : Nat)
    (hσ : σ ≤ 10000) (h : reward ≤ washCost c p) : washRecoverPool c p reward σ ≤ p := by
  have := split_conserves c hv p false
  have := bp_le (split c p false).yieldPool σ hσ
  simp only [washRecoverPool, washCost, Parts.total] at *
  omega

/-- The bound is tight: a dealer holding all stake profits as soon as the reward exceeds it. -/
theorem wash_profits_above (c : Cfg) (hv : c.valid) (p reward : Nat)
    (h : washCost c p < reward) : p < washRecoverPool c p reward 10000 := by
  have := split_conserves c hv p false
  have e : bp (split c p false).yieldPool 10000 = (split c p false).yieldPool := by
    unfold bp; exact Nat.mul_div_cancel _ (by decide)
  simp only [washRecoverPool, washCost, Parts.total] at *
  omega

/-- With no pool the old result is the special case `reward = 0`. -/
theorem wash_no_pool_case (c : Cfg) (hv : c.valid) (p σ : Nat) (hσ : σ ≤ 10000) :
    washRecoverPool c p 0 σ ≤ p :=
  wash_unprofitable_with_pool c hv p 0 σ hσ (Nat.zero_le _)

/-! ### P8. Organic difficulty: a contest per site, quality first, then price.

Each site's calls go to the route that passes most often; price breaks ties. Stake is
pass/fail eligibility only: it is not an input to the ranking. -/

structure Entrant where
  pass : Nat    -- verified passes per 10,000 calls
  price : Nat
  stake : Nat
deriving Repr

def eligible (floor : Nat) (r : Entrant) : Bool := floor ≤ r.stake

/-- `a` outranks `b`: higher pass rate, or the same pass rate at a lower price. -/
def beats (a b : Entrant) : Bool := b.pass < a.pass || (a.pass == b.pass && a.price < b.price)

/-- Stake never changes the ranking. -/
theorem beats_ignores_stake (a b : Entrant) (s t : Nat) :
    beats { a with stake := s } { b with stake := t } = beats a b := rfl

/-- Quality first: a better pass rate wins at any price. -/
theorem quality_first (a b : Entrant) (h : b.pass < a.pass) : beats a b = true := by
  simp [beats, h]

/-- No price undercut beats a better route. -/
theorem price_cannot_beat_quality (a b : Entrant) (h : a.pass < b.pass) : beats a b = false := by
  have h1 : ¬ b.pass < a.pass := by omega
  have h2 : (a.pass == b.pass) = false := by simp; omega
  simp [beats, h1, h2]

/-- Price breaks ties in pass rate. -/
theorem price_breaks_ties (a b : Entrant) (h : a.pass = b.pass) (hp : a.price < b.price) :
    beats a b = true := by
  have e : (a.pass == b.pass) = true := by rw [h]; exact decide_eq_true rfl
  have f : decide (a.price < b.price) = true := decide_eq_true hp
  unfold beats; rw [e, f]; cases decide (b.pass < a.pass) <;> rfl

/-- The winner among eligible entrants (first listed wins a full tie). -/
def pick (floor : Nat) : List Entrant → Option Entrant
  | [] => none
  | r :: rs =>
    match pick floor rs with
    | none => if eligible floor r then some r else none
    | some b => if eligible floor r && !beats b r then some r else some b

def key (r : Entrant) : Nat × Nat := (r.pass, r.price)

/-- The ranking reads only (pass rate, price). -/
def beatsK (a b : Nat × Nat) : Bool := b.1 < a.1 || (a.1 == b.1 && a.2 < b.2)

theorem beats_key (a b : Entrant) : beats a b = beatsK (key a) (key b) := rfl

/-- The same pick, computed from each entrant's (pass rate, price) and pass/fail eligibility. -/
def pickK : List ((Nat × Nat) × Bool) → Option (Nat × Nat)
  | [] => none
  | (k, e) :: rs =>
    match pickK rs with
    | none => if e then some k else none
    | some b => if e && !beatsK b k then some k else some b

theorem pick_key (floor : Nat) : ∀ rs : List Entrant,
    (pick floor rs).map key = pickK (rs.map fun r => (key r, eligible floor r))
  | [] => rfl
  | r :: rs => by
    have ih := pick_key floor rs
    simp only [pick, pickK, List.map]
    rw [← ih]
    cases pick floor rs with
    | none => by_cases hc : eligible floor r = true <;> simp [hc]
    | some b =>
      simp only [beats_key, Option.map]
      by_cases hc : (eligible floor r && !beatsK (key b) (key r)) = true <;> simp [hc]

/-- Stake is pass/fail only: two fields that differ only in stakes, with each entrant's
eligibility unchanged, crown the same pass rate and price. -/
theorem pick_ignores_stake (floor : Nat) (rs rs' : List Entrant)
    (h : rs.map (fun r => (key r, eligible floor r)) = rs'.map (fun r => (key r, eligible floor r))) :
    (pick floor rs).map key = (pick floor rs').map key := by
  rw [pick_key, pick_key, h]

/-! ### P9. Challenger share: a site's calls split between incumbent and challengers exactly. -/

def chalCalls (calls chalBps : Nat) : Nat := bp calls chalBps

theorem challenger_split_conserves (calls chalBps : Nat) (h : chalBps ≤ 10000) :
    (calls - chalCalls calls chalBps) + chalCalls calls chalBps = calls := by
  have := bp_le calls chalBps h; unfold chalCalls; omega

/-- Zero challenger share leaves every call with the incumbent. -/
theorem no_challenger_share (calls : Nat) : chalCalls calls 0 = 0 := by simp [chalCalls, bp]

/-! ### P10. Organic emission: a fixed reward per verified paid call, no clock.

Releases are `rate × calls` each day until the pre-minted pool runs out: still no issuance,
and washing never pays while the per-call reward is within burn + platform cut. -/

theorem organic_no_issuance (left rate : Nat) (calls : List Nat) :
    (poolRun left (calls.map (rate * ·))).1 + (poolRun left (calls.map (rate * ·))).2 = left :=
  pool_no_issuance left _

theorem organic_wash_unprofitable (c : Cfg) (hv : c.valid) (p rate σ : Nat) (hσ : σ ≤ 10000)
    (h : rate * p ≤ washCost c p) : washRecoverPool c p (rate * p) σ ≤ p :=
  wash_unprofitable_with_pool c hv p (rate * p) σ hσ h

/-! ### P11. Demand fund (2026-10-24): pre-minted, so any payout schedule issues nothing.

Bounties, integrator grants, caller rebates and site bonuses are all paid from one fund
carved out of supply at launch. Whatever each day asks for, it pays `min left want`. -/

theorem fund_no_issuance (left : Nat) (wants : List Nat) :
    (poolRun left wants).1 + (poolRun left wants).2 = left := pool_no_issuance left wants

theorem fund_paid_le (left : Nat) (wants : List Nat) : (poolRun left wants).2 ≤ left :=
  pool_released_le left wants

/-! ### P12. Demand rewards stacked on one call must stay within burn + platform cut.

A call can earn a mapping bounty, an integrator grant and a site bonus at once. A dealer
who is mapper, integrator and site gets all three back, so the bound is on their sum. -/

theorem stacked_rewards_wash_safe (c : Cfg) (hv : c.valid) (p bounty grant bonus σ : Nat)
    (hσ : σ ≤ 10000) (h : bounty + grant + bonus ≤ washCost c p) :
    washRecoverPool c p (bounty + grant + bonus) σ ≤ p :=
  wash_unprofitable_with_pool c hv p _ σ hσ h

/-- A caller rebate of the whole fee is above the bound whenever the fee pays anyone but the
burn and the platform: a self-dealer (caller + route + site) profits from every rebated call. -/
theorem full_rebate_wash_profits (c : Cfg) (hv : c.valid) (p : Nat) (h : washCost c p < p) :
    p < washRecoverPool c p p 10000 := wash_profits_above c hv p p h

/-! ### P13. Hold-to-discount: a discount `d` for holders, paid from the platform cut.

The list price stays in USDC. A qualifying holder pays `fee - d`; losing the tier (price
crash, unbonding) moves their price by at most `d`, whatever UNB does. -/

def holderCost (fee d : Nat) (qualified : Bool) : Nat := if qualified then fee - d else fee

theorem discount_price_bounded (fee d : Nat) (q : Bool) :
    fee - d ≤ holderCost fee d q ∧ holderCost fee d q ≤ fee := by
  cases q <;> simp [holderCost]

/-- The tier change is the only thing that moves a holder's price: at most `d`. -/
theorem discount_drift_le (fee d : Nat) (q q' : Bool) :
    holderCost fee d q - holderCost fee d q' ≤ d := by
  cases q <;> cases q' <;> simp [holderCost] <;> omega

/-- A self-dealing holder also keeps the discount, so the per-call reward bound shrinks by `d`. -/
theorem discount_cuts_wash_bound (c : Cfg) (hv : c.valid) (p reward d σ : Nat)
    (hσ : σ ≤ 10000) (h : reward + d ≤ washCost c p) :
    washRecoverPool c p (reward + d) σ ≤ p :=
  wash_unprofitable_with_pool c hv p _ σ hσ h

theorem discount_wash_profits_above (c : Cfg) (hv : c.valid) (p reward d : Nat)
    (h : washCost c p < reward + d) : p < washRecoverPool c p (reward + d) 10000 :=
  wash_profits_above c hv p _ h

end Knobs

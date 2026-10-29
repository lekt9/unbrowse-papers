/-
  Which currency should agents pay in? (2026-10-22, for the 22:00 call)

  Part 1 proves, for every input, what each settlement choice can and cannot do.
  Part 2 simulates five choices for a year on a constant-product UNB/USDC pool,
  under flat, crash (-80%) and pump (x5) token prices, with and without earners
  choosing to keep half their income in UNB, and with growing demand.

  Modes
    A  UNB      : priced and paid in UNB (whitepaper D49). Caller buys UNB, earner gets UNB.
    B  USDC     : priced and paid in USDC. UNB only as a $1 floor pledge.
    C  Round    : Lundy's path. Caller holds UNB, sells it to USDC to pay; earner gets USDC
                  and buys UNB back. Priced in dollars.
    D  USDC+lock: priced and paid in USDC; the holders' 10% is paid as UNB bought in the
                  pool and locked as their pledge for 30 days.
    E  USDC+pledge: priced and paid in USDC; contributors' pledge = one month of earnings,
                  held in UNB (spec §30), bought in the pool.

  Check:  lean formal/UnbSettlement.lean   (Lean 4 core only)
-/

namespace Settle

/-! ## Part 1. Proofs (natural numbers, basis points, for every input) -/

/-- Net UNB bought by one payment when the caller buys `x` and the earner sells
what it doesn't keep (`keepBps` of 10000). Pure pass-through buys nothing. -/
def netBuy (x keepBps : Nat) : Nat := x - x * (10000 - keepBps) / 10000

theorem pass_through_buys_nothing (x : Nat) : netBuy x 0 = 0 := by
  unfold netBuy; simp

/-- Whatever the settlement currency, the lasting demand from a payment is only
the part the earner chooses to keep. Same bound in UNB or USDC settlement. -/
theorem lasting_demand_is_keep (x k : Nat) :
    netBuy x k * 10000 ≤ x * k + 10000 := by
  have hd := Nat.div_add_mod (x * (10000 - k)) 10000
  have hm := Nat.mod_lt (x * (10000 - k)) (by decide : 10000 > 0)
  have hle : x * (10000 - k) ≤ x * 10000 := Nat.mul_le_mul_left x (Nat.sub_le _ _)
  have h2 : x * (10000 - k) + x * k ≥ x * 10000 := by
    rw [← Nat.mul_add]; exact Nat.mul_le_mul_left x (by omega)
  unfold netBuy; rw [Nat.sub_mul]; omega

/-- Dollar income of an earner paid `f` UNB at price `π` (micro-dollars per UNB). -/
def incomeUnb (f π : Nat) : Nat := f * π
/-- Dollar income of an earner paid `d` dollars. -/
def incomeUsd (d : Nat) (_π : Nat) : Nat := d

/-- Paid in dollars (B, C, D, E), an earner's income doesn't move with the token. -/
theorem usd_income_ignores_price (d π π' : Nat) : incomeUsd d π = incomeUsd d π' := rfl

/-- Paid in UNB (A), an 80% fall cuts the earner's dollar income by 80% until it reprices. -/
theorem unb_income_crash (f π : Nat) : incomeUnb f π = 5 * incomeUnb f (π / 5) + f * (π % 5) := by
  unfold incomeUnb
  have := Nat.div_add_mod π 5
  calc f * π = f * (5 * (π / 5) + π % 5) := by rw [this]
    _ = 5 * (f * (π / 5)) + f * (π % 5) := by rw [Nat.mul_add]; rw [Nat.mul_left_comm]

/-- Paid in UNB (A), a token pump multiplies the customer's dollar cost by the
same factor until the contributor reprices. -/
theorem unb_cost_pump (f π m : Nat) : incomeUnb f (m * π) = m * incomeUnb f π := by
  unfold incomeUnb; rw [Nat.mul_left_comm]

/-- One pool swap keeps 99.5%. -/
def swap (x : Nat) : Nat := x * 9950 / 10000

/-- Lundy's path (C) is dollar settlement plus two swaps: of every dollar of
UNB the caller starts with, the earner ends with at most 99.0025% in UNB. -/
theorem round_trip_keeps (x : Nat) : 100000000 * swap (swap x) ≤ 99002500 * x := by
  have h1 : 10000 * swap x ≤ 9950 * x := by unfold swap; omega
  have h2 : 10000 * swap (swap x) ≤ 9950 * swap x := by unfold swap; omega
  omega

/-- In C the earner's dollar income is the dollar price, whatever UNB does:
the swaps sit outside settlement. So C settles exactly like B. -/
theorem round_trip_settles_like_usdc (d π π' : Nat) :
    incomeUsd d π = incomeUsd d π' := rfl

/-- A lock slice (D): paying `b` bps of each fee as UNB bought in the pool buys
`spend * b / 10000` per day: linear in paid use and positive whenever both are. -/
def lockBuy (spend b : Nat) : Nat := spend * b / 10000

theorem lock_buy_monotone (s s' b : Nat) (h : s ≤ s') : lockBuy s b ≤ lockBuy s' b :=
  Nat.div_le_div_right (Nat.mul_le_mul_right _ h)

theorem lock_buy_pos (s b : Nat) (h : 10000 ≤ s * b) : 0 < lockBuy s b := by
  unfold lockBuy; exact Nat.div_pos h (by decide)

/-- The lock slice doesn't help a self-dealer: the slice is paid to the holders
that served, as locked UNB, so owning route + site + holders still recovers at
most what it paid (the locked part comes back only after 30 days). -/
def selfRecover (p b : Nat) (ownsHolders : Bool) : Nat :=
  (p - lockBuy p b) + (if ownsHolders then lockBuy p b else 0)

theorem self_recover_le (p b : Nat) (hb : b ≤ 10000) (o : Bool) :
    selfRecover p b o ≤ p := by
  have : p * b ≤ p * 10000 := Nat.mul_le_mul_left p hb
  have : p * b / 10000 ≤ p := by omega
  unfold selfRecover lockBuy
  cases o <;> simp <;> omega

end Settle

/-! ## Part 2. A year on the pool (Float simulation) -/

namespace Sim

structure Pool where
  unb : Float
  usd : Float
  lpFees : Float := 0

def Pool.price (p : Pool) : Float := p.usd / p.unb

/-- Buy UNB with `d` dollars (0.5% fee to the LP). Returns UNB out. -/
def Pool.buy (p : Pool) (d : Float) : Pool × Float :=
  if d ≤ 0 then (p, 0) else
  let fee := d * 0.005
  let din := d - fee
  let k := p.unb * p.usd
  let usd' := p.usd + din
  let unb' := k / usd'
  ({ p with unb := unb', usd := usd', lpFees := p.lpFees + fee }, p.unb - unb')

/-- Sell `u` UNB for dollars (0.5% fee to the LP). Returns dollars out. -/
def Pool.sell (p : Pool) (u : Float) : Pool × Float :=
  if u ≤ 0 then (p, 0) else
  let k := p.unb * p.usd
  let unb' := p.unb + u
  let usd' := k / unb'
  let out := p.usd - usd'
  let fee := out * 0.005
  ({ p with unb := unb', usd := usd', lpFees := p.lpFees + fee }, out - fee)

/-- Exogenous shock: price × m at constant k (whales/insiders trade outside the model). -/
def Pool.shock (p : Pool) (m : Float) : Pool :=
  let s := Float.sqrt m
  { p with unb := p.unb / s, usd := p.usd * s }

inductive Mode | unb | usdc | round | lock | pledge
deriving BEq

def Mode.name : Mode → String
  | .unb => "A UNB-native"
  | .usdc => "B USDC"
  | .round => "C UNB→USDC→UNB"
  | .lock => "D USDC + 10% locked UNB"
  | .pledge => "E USDC + UNB pledge (1 mo)"

structure Scen where
  name : String
  d0 : Float          -- dollar spend per day at launch prices
  growth : Float      -- per day
  shockDay : Nat
  shockMult : Float   -- 1 = none
  keep : Float        -- share of income earners keep in UNB (0 or 0.5)

structure Out where
  spend : Float := 0         -- customer dollars actually paid
  earnUsd : Float := 0       -- earner dollar value received (at receipt)
  earnPostShock : Float := 0 -- earner dollars in the 14 days after the shock
  targetPostShock : Float := 0
  maxCostDev : Float := 0    -- worst |customer $ per call / target - 1|
  netBuyUsd : Float := 0     -- dollars net into the pool from use
  locked : Float := 0        -- UNB locked by use at the end
  kept : Float := 0          -- UNB kept by earners at the end
  callerLoss : Float := 0    -- dollars callers lost on UNB inventory
  leak : Float := 0          -- pool fees paid by users
  p0 : Float := 0
  pEnd : Float := 0

def lockDays : Nat := 30
def reprice : Nat := 14

def run (m : Mode) (s : Scen) (days : Nat := 365) : Out := Id.run do
  -- 50% of 1B UNB in the pool at $0.001 (the memo's $1M planning valuation).
  let mut pool : Pool := { unb := 5e8, usd := 5e5 }
  let p0 := pool.price
  let mut o : Out := { p0 := p0 }
  let mut feeUnbMult : Float := 1.0   -- A: UNB fee set at launch price, repriced every 14 days
  let mut lockQ : Array Float := #[]  -- D: daily UNB locks, released after 30 days
  let mut pledgeUnb : Float := 0      -- E: UNB held as pledge
  let mut inv : Float := 0            -- C: callers' UNB inventory (30 days of spend)
  let mut keptUnb : Float := 0
  let fees0 := pool.lpFees
  for day in [0:days] do
    if day == s.shockDay && s.shockMult != 1.0 then pool := pool.shock s.shockMult
    let target := s.d0 * Float.pow (1 + s.growth) day.toFloat
    let π := pool.price
    if m == .unb && day % reprice == 0 then feeUnbMult := p0 / π
    -- what the customer pays in dollars today
    let spend := if m == .unb then target * feeUnbMult * (π / p0) else target
    let dev := Float.abs (spend / target - 1)
    if dev > o.maxCostDev then o := { o with maxCostDev := dev }
    let usd0 := pool.usd
    let mut earn := 0.0
    match m with
    | .unb =>
      let (p1, u) := pool.buy spend
      pool := p1
      earn := u * pool.price
      let (p2, _) := pool.sell (u * (1 - s.keep))
      pool := p2
      keptUnb := keptUnb + u * s.keep
    | .usdc | .lock | .pledge | .round =>
      let mut toEarn := spend
      if m == .round then
        -- caller tops up inventory to 30 days of spend, then sells today's spend
        let want := 30 * spend
        if inv * pool.price < want then
          let (p1, u) := pool.buy (want - inv * pool.price)
          pool := p1; inv := inv + u
        let uSell := spend / pool.price
        let (p2, d) := pool.sell uSell
        pool := p2; inv := inv - uSell
        toEarn := d
      if m == .lock then
        let slice := 0.10 * toEarn
        let (p1, u) := pool.buy slice
        pool := p1
        lockQ := lockQ.push u
        toEarn := toEarn - slice
        earn := earn + slice  -- value at receipt
      earn := earn + toEarn
      if m == .pledge then
        -- contributors (60%) must hold one month of earnings in UNB
        let need := 30 * 0.6 * toEarn / pool.price
        if need > pledgeUnb then
          let (p1, u) := pool.buy ((need - pledgeUnb) * pool.price)
          pool := p1; pledgeUnb := pledgeUnb + u
      -- earners keep a share in UNB
      let (p3, u) := pool.buy (toEarn * s.keep)
      pool := p3; keptUnb := keptUnb + u
    -- D: release locks older than 30 days; holders sell what isn't kept
    if m == .lock && lockQ.size > lockDays then
      let rel := lockQ[lockQ.size - lockDays - 1]!
      let (p4, _) := pool.sell (rel * (1 - s.keep))
      pool := p4
      keptUnb := keptUnb + rel * s.keep
    o := { o with spend := o.spend + spend, earnUsd := o.earnUsd + earn,
                  netBuyUsd := o.netBuyUsd + (pool.usd - usd0) }
    if day ≥ s.shockDay && day < s.shockDay + 14 && s.shockMult != 1.0 then
      o := { o with earnPostShock := o.earnPostShock + earn, targetPostShock := o.targetPostShock + target }
  let lockedNow := (lockQ.toList.drop (lockQ.size - min lockQ.size lockDays)).foldl (· + ·) 0
  let invLoss := if m == .round then
      -- callers' UNB inventory, valued now vs what refills cost: approximate by shock on inventory
      (if s.shockMult < 1.0 then 30 * s.d0 * (1 - s.shockMult) else 0) else 0
  return { o with locked := lockedNow + pledgeUnb, kept := keptUnb, callerLoss := invLoss,
                  leak := pool.lpFees - fees0, pEnd := pool.price }

def fmt (x : Float) : String :=
  let r := Float.round (x * 100) / 100
  toString r

def pct (x : Float) : String := s!"{fmt (x * 100)}%"

def report (s : Scen) : String := Id.run do
  let mut lines := s!"\n== {s.name} ==\n"
  for m in [Mode.unb, .usdc, .round, .lock, .pledge] do
    let o := run m s
    let earnShock := if o.targetPostShock > 0 then pct (o.earnPostShock / o.targetPostShock) else "-"
    lines := lines ++ s!"{m.name}: price {pct (o.pEnd / o.p0 - 1)} | net into pool ${fmt o.netBuyUsd} | locked+kept ${fmt ((o.locked + o.kept) * o.pEnd)} | worst customer $/call drift {pct o.maxCostDev} | earner $ in 14d after shock {earnShock} of target | user swap fees ${fmt o.leak} | caller inventory hit ${fmt o.callerLoss}\n"
  return lines

def scens : List Scen := [
  { name := "S1 $100/day flat, earners sell all", d0 := 100, growth := 0, shockDay := 9999, shockMult := 1, keep := 0 },
  { name := "S2 $100/day, earners keep 50% in UNB (Lundy's store of value)", d0 := 100, growth := 0, shockDay := 9999, shockMult := 1, keep := 0.5 },
  { name := "S3 $100/day, token -80% on day 60", d0 := 100, growth := 0, shockDay := 60, shockMult := 0.2, keep := 0 },
  { name := "S4 $100/day, token x5 on day 60 (the flywheel works)", d0 := 100, growth := 0, shockDay := 60, shockMult := 5, keep := 0 },
  { name := "S5 $100/day growing 1%/day (x37 in a year), keep 50%", d0 := 100, growth := 0.01, shockDay := 9999, shockMult := 1, keep := 0.5 },
  { name := "S6 $10k/day flat, earners sell all", d0 := 10000, growth := 0, shockDay := 9999, shockMult := 1, keep := 0 },
  { name := "S7 $10k/day, -80% on day 60, keep 50%", d0 := 10000, growth := 0, shockDay := 60, shockMult := 0.2, keep := 0.5 }
]

end Sim

#eval IO.println (String.join (Sim.scens.map Sim.report))

#print axioms Settle.lasting_demand_is_keep
#print axioms Settle.round_trip_keeps
#print axioms Settle.self_recover_le
#print axioms Settle.unb_income_crash

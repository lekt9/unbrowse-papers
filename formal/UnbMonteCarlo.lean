/-
  Monte Carlo over the Lean model itself (formal/UnbEconomy.lean).

  The theorems already hold for every input. This file checks the other thing
  a proof can't: that the Lean definitions mean what the contract will do. It
  draws random scenarios, runs them through the exact definitions the proofs
  are about, and compares each result with an independent reference written
  the way a contract would be (arrays of flags, a set of spent ids), and with
  the theorem statements.

  Run:  sh formal/run_mc.sh
-/
import UnbEconomy

open Unb

/-! ## A seeded generator (splitmix64), so every run is reproducible -/

structure Rng where
  s : UInt64

def Rng.next (r : Rng) : UInt64 × Rng :=
  let s := r.s + 0x9E3779B97F4A7C15
  let z := (s ^^^ (s >>> 30)) * 0xBF58476D1CE4E5B9
  let z := (z ^^^ (z >>> 27)) * 0x94D049BB133111EB
  (z ^^^ (z >>> 31), ⟨s⟩)

/-- Uniform in [0, n). -/
def Rng.below (r : Rng) (n : Nat) : Nat × Rng :=
  let (x, r) := r.next
  (if n == 0 then 0 else x.toNat % n, r)

/-- True with probability pct/100. -/
def Rng.chance (r : Rng) (pct : Nat) : Bool × Rng :=
  let (x, r) := r.below 100
  (x < pct, r)

/-- A price spread over many magnitudes: tiny, small and very large. -/
def Rng.price (r : Rng) : Nat × Rng :=
  let (k, r) := r.below 4
  match k with
  | 0 => r.below 20
  | 1 => r.below 10000
  | 2 => r.below 1000000000
  | _ => r.below 1000000000000000000

/-! ## T1. The split, against a reference that rounds the contract's way -/

def t1 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  for _ in [0:n] do
    let (p, r1) := r.price; r := r1
    -- reference: 60% is 3/5 and 30% is 3/10, rounded down; holders take the rest
    let c := p * 3 / 5
    let s := p * 3 / 10
    let h := p - c - s
    if contribShare p != c || siteShare p != s || holderShare p != h
       || c + s + h != p || 10 * h < p then bad := bad + 1
  IO.println s!"T1 split            {n} prices: {bad} mismatches"
  return r

/-! ## T2. Paying yourself, against the bounds and an independent formula -/

def t2 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut freeSmall := 0
  let mut small := 0
  for _ in [0:n] do
    let (p, r1) := r.price; r := r1
    let (os, r2) := r.chance 50; r := r2
    let (rh, r3) := r.chance 50; r := r3
    let g := selfPayGain p os rh
    -- reference: what comes back to the self-payer, minus what it paid
    let back : Int := (p * 3 / 5 : Nat) + (if os then ((p * 3 / 10 : Nat) : Int) else 0)
      + (if rh then ((p - p * 3 / 5 - p * 3 / 10 : Nat) : Int) else 0)
    if g != back - p then bad := bad + 1
    if !os && !rh && 10 * g > -(4 * (p : Int)) then bad := bad + 1
    if !os && !(3 * (p : Int) < 10 * (-g) + 10) then bad := bad + 1
    if os && rh && g != 0 then bad := bad + 1
    if !os && rh && p < 4 then
      small := small + 1
      if g == 0 then freeSmall := freeSmall + 1
  IO.println s!"T2 self-payment     {n} cases: {bad} violations; fake fetches under 4 units on a real site with own holders: {freeSmall} of {small} cost nothing (the stated rounding limit)"
  return r

/-! ## T3. One voucher: `claimAll` against a contract-style reference -/

def refClaims (ls : List Line) (is : List Nat) : Nat × Nat := Id.run do
  let mut spent : Array Bool := (ls.map fun (_, _, s) => s).toArray
  let amt : Array Nat := (ls.map fun (a, _, _) => a).toArray
  let ok : Array Bool := (ls.map fun (_, p, _) => p).toArray
  let mut paid := 0
  for i in is do
    if h : i < amt.size then
      if ok[i]! && !spent[i]! then
        paid := paid + amt[i]
        spent := spent.set! i true
  let mut left := 0
  for i in [0:amt.size] do
    if ok[i]! && !spent[i]! then left := left + amt[i]!
  return (paid, left)

def t3 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  for _ in [0:n] do
    let (len, r1) := r.below 21; r := r1
    let mut ls : List Line := []
    for _ in [0:len] do
      let (a, r2) := r.below 1001; r := r2
      let (p, r3) := r.chance 70; r := r3
      let (s, r4) := r.chance 10; r := r4
      ls := ls ++ [(a, p, s)]
    let (k, r5) := r.below 41; r := r5
    let mut is : List Nat := []
    for _ in [0:k] do
      let (i, r6) := r.below (len + 4); r := r6   -- includes indices that don't exist
      is := is ++ [i]
    let (paid, after) := claimAll ls is
    let (rp, rl) := refClaims ls is
    if paid != rp || claimable after != rl || paid > claimable ls then bad := bad + 1
  IO.println s!"T3 one voucher      {n} random vouchers and claim orders: {bad} mismatches with the reference"
  return r

/-! ## T4. Running vouchers against a deposit, including conflicting ones -/

structure T4Stats where
  bad : Nat := 0
  overSigned : Nat := 0
  shortfall : Nat := 0
  owed : Nat := 0
  honestFull : Nat := 0
  honest : Nat := 0

def t4 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut st : T4Stats := {}
  for _ in [0:n] do
    -- the payer signs k running vouchers; each extends the last with new lines
    let (k, r1) := r.below 5; r := r1
    let (conflicting, r2) := r.chance 20; r := r2
    let mut cur : List SignedLine := []
    let mut vouchers : Array (List SignedLine) := #[]
    let mut nextId := 0
    for _ in [0:k+1] do
      let (m, r3) := r.below 6; r := r3
      for _ in [0:m] do
        let (a, r4) := r.below 1001; r := r4
        let (ok, r5) := r.chance 85; r := r5
        cur := cur ++ [(nextId, a, ok)]
        nextId := nextId + 1
      if conflicting then
        -- re-sign an old line differently: flip its result or change its amount
        let (j, r6) := r.below (cur.length + 1); r := r6
        let (flip, r7) := r.chance 50; r := r7
        let (a', r8) := r.below 2001; r := r8
        cur := cur.mapIdx fun i (id, a, ok) =>
          if i == j then (if flip then (id, a, !ok) else (id, a', ok)) else (id, a, ok)
      vouchers := vouchers.push cur
    -- what is owed if the payer is honest: each id's passed amount, once
    let final := cur
    let owed := (final.filter fun (_, _, ok) => ok).foldl (fun s (_, a, _) => s + a) 0
    -- most deposits cover what is owed; some don't (an over-signing payer)
    let (dk, r9) := r.below 10; r := r9
    let (dx, r10) := r.below (owed + 1); r := r10
    let d := if dk < 7 then owed + dx else dx
    -- payees present lines from any voucher, in any order, with repeats
    let (c, r11) := r.below 61; r := r11
    let mut claims : List SignedLine := []
    for _ in [0:c] do
      let (v, r12) := r.below vouchers.size; r := r12
      let vl := vouchers[v]!
      let (i, r13) := r.below (vl.length + 1); r := r13
      if h : i < vl.length then claims := claims ++ [vl[i]]
    -- honest payees eventually present every line of the final voucher
    if !conflicting then claims := claims ++ final
    let res := claimLines ⟨d, [], 0⟩ claims
    -- reference: a set of spent ids and a running deposit
    let mut spent : Array Bool := Array.replicate (nextId + 1) false
    let mut dep := d
    let mut paid := 0
    let mut timesPaid : Array Nat := Array.replicate (nextId + 1) 0
    for (id, a, ok) in claims do
      if ok && !spent[id]! && a ≤ dep then
        spent := spent.set! id true
        dep := dep - a
        paid := paid + a
        timesPaid := timesPaid.modify id (· + 1)
    let maxSigned := Id.run do
      let mut m : Array Nat := Array.replicate (nextId + 1) 0
      for v in vouchers do
        for (id, a, ok) in v do
          if ok && a > m[id]! then m := m.set! id a
      return m.foldl (· + ·) 0
    if res.paid != paid || res.deposit != dep || res.paid > d
       || timesPaid.any (· > 1) || res.paid > maxSigned then
      st := { st with bad := st.bad + 1 }
    if !conflicting then
      st := { st with honest := st.honest + 1 }
      if d ≥ owed then
        if res.paid == owed then st := { st with honestFull := st.honestFull + 1 }
        else st := { st with bad := st.bad + 1 }
      else
        st := { st with overSigned := st.overSigned + 1,
                        shortfall := st.shortfall + (owed - res.paid), owed := st.owed + owed }
  IO.println s!"T4 running vouchers {n} payers (20% signing conflicting vouchers): {st.bad} violations (paid more than the deposit, a line paid twice, or a mismatch with the reference)"
  let funded := st.honest - st.overSigned
  IO.println s!"   honest payers whose deposit covered what they signed: {st.honestFull} of {funded} paid in full once every line was claimed"
  let pct := if st.owed == 0 then 0 else st.shortfall * 100 / st.owed
  IO.println s!"   honest payers who signed more than their deposit: {st.overSigned}; payees lost {pct}% of what those payers signed for (why holders check the deposit and agent caps before releasing a share)"
  return r

/-! ## T5. Supply over random operation sequences -/

def t5 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  for _ in [0:n] do
    let (p0, r1) := r.below 1000000; r := r1
    let l0 : Ledger := ⟨p0, 0, 0, 0, 0, 0⟩
    let (k, r2) := r.below 40; r := r2
    let mut ops : List Op := []
    for _ in [0:k] do
      let (kind, r3) := r.below 4; r := r3
      let (x, r4) := r.below 200000; r := r4
      ops := ops ++ [match kind with | 0 => .pay x | 1 => .pledge x | 2 => .forfeit x | _ => .cashOut x]
    let mut l := l0
    let mut burnedOk := true
    for op in ops do
      let l' := step l op
      if l'.burned < l.burned then burnedOk := false
      l := l'
    if l.total != l0.total || !burnedOk || (run l0 ops).total != l0.total then bad := bad + 1
  IO.println s!"T5 supply           {n} random sequences of payments, pledges, forfeits and cash-outs: {bad} violations"
  return r

/-! ## T6. Onboarding budgets against many identities -/

def t6 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  for _ in [0:n] do
    let (b, r1) := r.below 2000; r := r1
    let (k, r2) := r.below 300; r := r2
    let mut rs : List Nat := []
    for _ in [0:k] do
      let (x, r3) := r.below 25; r := r3
      rs := rs ++ [x]
    let issued := issue b rs
    -- a farmer spends every credit it was issued on routes whose holders it runs
    let take := (issued.map (holdersPaid .credit)).sum
    let contribSite := (issued.map fun p => contribPaid .credit p + sitePaid .credit p).sum
    if issued.sum > b || take > b || contribSite != 0 then bad := bad + 1
  IO.println s!"T6 onboarding       {n} days of identities asking for credits: {bad} violations (issued over budget, or a farmer collecting more than the budget)"
  return r

/-! ## T7. Zero-stake start: pledges fill from payouts (Draft 50) -/

def t7 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut reached := 0
  for _ in [0:n] do
    let (req, r1) := r.below 100000; r := r1
    let (k, r2) := r.below 60; r := r2
    let mut as : List Nat := []
    for _ in [0:k] do
      let (x, r3) := r.below 20000; r := r3
      as := as ++ [x]
    -- reference, written the way the contract would: start at 0, withhold half
    -- of each claim (rounded down) until the pledge meets the requirement
    let mut pledge := 0
    let mut held := 0
    let mut paid := 0
    for a in as do
      let short := req - pledge
      let w := if a / 2 < short then a / 2 else short
      pledge := pledge + w
      held := held + w
      paid := paid + (a - w)
    let claimed := as.sum
    if pledgeAfter req 0 as != pledge || withheldTotal req 0 as != held
       || paidTotal req 0 as != paid || held > claimed || paid + held != claimed
       || pledge > req || 2 * paid < claimed
       || (req ≤ (as.map half).sum && pledge != req) then bad := bad + 1
    if pledge == req then reached := reached + 1
  IO.println s!"T7 zero-stake start {n} entries starting at pledge 0: {bad} violations (withheld over claimed, pledge past requirement, paid under half, or a mismatch with the reference); {reached} reached their requirement"
  return r

/-! ## T8. Earned refund right (Draft 51) -/

def t8 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut withRight := 0
  for _ in [0:n] do
    let (lines, r1) := r.below 200; r := r1
    let (failed, r2) := r.below (lines + 1); r := r2
    let (p, r3) := r.price; r := r3
    -- reference: 20 paid lines and a failure rate of 25% or less
    let ok := lines ≥ 20 && 4 * failed ≤ lines
    let right := refundRight 20 2500 lines failed
    let pays := failedLinePays right p
    let refPays := if ok then p - p * 3 / 5 - p * 3 / 10 else p
    let avoided := failed * (p - pays)
    if right != ok || pays != refPays || pays < holderShare p
       || (ok && avoided * 4 > lines * p)
       || (ok && refundRight 20 2500 (lines + 1) failed != true) then bad := bad + 1
    if ok then withRight := withRight + 1
  IO.println s!"T8 refund right     {n} payer records: {bad} violations (right granted wrongly, a failed line paying holders less than their share, or avoidance above 25% of fees); {withRight} held the right"
  return r

/-! ## T9. Treasury time vesting (Draft 51) -/

def t9 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  for _ in [0:n] do
    let (total, r1) := r.price; r := r1
    let (t, r2) := r.below 80; r := r2
    let (v, r3) := r.price; r := r3
    -- reference: months; nothing before 12, then linear over 36, all by 48
    let ref := if t < 12 then 0 else if t ≥ 48 then total else total * (t - 12) / 36
    let got := vestedGiven total 12 36 t v
    if got != ref || got != vestedGiven total 12 36 t 0 || got > total
       || vested total 12 36 t > vested total 12 36 (t + 1) then bad := bad + 1
  IO.println s!"T9 vesting          {n} schedules: {bad} violations (a mismatch with the reference, paid volume changing what vests, over the total, or vesting going backwards)"
  return r

def main : IO Unit := do
  IO.println "Monte Carlo over the Lean model (seed 2026)"
  let r : Rng := ⟨2026⟩
  let r ← t1 200000 r
  let r ← t2 200000 r
  let r ← t3 20000 r
  let r ← t4 20000 r
  let r ← t5 5000 r
  let r ← t6 5000 r
  let r ← t7 20000 r
  let r ← t8 20000 r
  let _ ← t9 20000 r

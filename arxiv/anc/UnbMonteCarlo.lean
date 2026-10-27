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
import UnbSeats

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
    -- reference (spec §47.2, 55/30/5/5/5): 55% is 11/20, 30% is 3/10, the
    -- platform's and the serving holders' 5% are each 1/20, rounded down; the
    -- burn takes the rest
    let c := p * 11 / 20
    let s := p * 3 / 10
    let q := p / 20
    let h := p / 20
    let b := p - c - s - q - h
    if contribShare p != c || siteShare p != s || platformShare p != q || holderShare p != h
       || burnShare p != b || c + s + q + h + b != p || 20 * b < p then bad := bad + 1
  IO.println s!"T1 split 55/30/5/5/5 {n} prices: {bad} mismatches"
  return r

/-! ## T2. Paying yourself, against the bounds and an independent formula -/

def t2 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut free := 0
  for _ in [0:n] do
    let (p, r1) := r.price; r := r1
    let (os, r2) := r.chance 50; r := r2
    let (pf, r3) := r.chance 50; r := r3
    let (oh, r3') := r.chance 50; r := r3'
    let g := selfPayGain p os pf oh
    -- reference: what comes back to the self-payer, minus what it paid
    let back : Int := (p * 11 / 20 : Nat) + (if os then ((p * 3 / 10 : Nat) : Int) else 0)
      + (if pf then ((p / 20 : Nat) : Int) else 0) + (if oh then ((p / 20 : Nat) : Int) else 0)
    if g != back - p then bad := bad + 1
    -- the bounds of spec §47.2: route only 45%, a site it doesn't own 35% (40%
    -- without the holders), route and site 15%, route, site and holders 10%,
    -- everything 5%
    if !os && !pf && !oh && 20 * g > -(9 * (p : Int)) then bad := bad + 1
    if !os && 20 * (-g) < 7 * (p : Int) then bad := bad + 1
    if !os && !oh && 5 * (-g) < 2 * (p : Int) then bad := bad + 1
    if os && !pf && !oh && 20 * g > -(3 * (p : Int)) then bad := bad + 1
    if os && !pf && oh && 10 * g > -(p : Int) then bad := bad + 1
    if os && pf && !oh && 10 * g > -(p : Int) then bad := bad + 1
    if 20 * (-g) < (p : Int) then bad := bad + 1
    if p > 0 && g >= 0 then free := free + 1
  IO.println s!"T2 self-payment     {n} cases: {bad} violations; fake fetches of 1 unit or more that cost nothing: {free}"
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
    let l0 : Ledger := ⟨p0, 0, 0, 0, 0, 0, 0⟩
    let (k, r2) := r.below 40; r := r2
    let mut ops : List Op := []
    for _ in [0:k] do
      let (kind, r3) := r.below 4; r := r3
      let (x, r4) := r.below 200000; r := r4
      ops := ops ++ [match kind with | 0 => .pay x | 1 => .bond x | 2 => .forfeit x | _ => .cashOut x]
    let mut l := l0
    let mut burnedOk := true
    for op in ops do
      let l' := step l op
      if l'.burned < l.burned then burnedOk := false
      l := l'
    if l.total != l0.total || !burnedOk || (run l0 ops).total != l0.total then bad := bad + 1
  IO.println s!"T5 supply           {n} random sequences of payments, bonds, forfeits and cash-outs: {bad} violations"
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
    -- a farmer spends every credit it was issued on its own routes and sites
    let take := (issued.map (totalPaid .credit)).sum
    if issued.sum > b || take != 0 then bad := bad + 1
  IO.println s!"T6 onboarding       {n} days of identities asking for credits: {bad} violations (issued over budget, or a credit call paying anyone)"
  return r

/-! ## T7. Zero-stake start: the bond fills from payouts (Draft 50; per wallet since Draft 56) -/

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
    -- with the right a failed line pays only the serving holders' 5% (spec §47.2)
    let refPays := if ok then p / 20 else p
    let avoided := failed * (p - pays)
    if right != ok || pays != refPays || pays < holderShare p
       || (ok && avoided * 4 > lines * p)
       || (ok && refundRight 20 2500 (lines + 1) failed != true) then bad := bad + 1
    if ok then withRight := withRight + 1
  IO.println s!"T8 refund right     {n} payer records: {bad} violations (right granted wrongly, a failed line paying other than the holders' 5% with the right or the whole fee without it, or avoidance above 25% of fees); {withRight} held the right"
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
       || treasuryVested total 12 36 t > treasuryVested total 12 36 (t + 1) then bad := bad + 1
  IO.println s!"T9 vesting          {n} schedules: {bad} violations (a mismatch with the reference, paid volume changing what vests, over the total, or vesting going backwards)"
  return r

/-! ## S. Key-share seats (UnbSeats.lean, spec §39.6)

The proofs cover the binomial formula, the exact count of 5-holder sets and
the seat-fee bound. What they cannot cover is whether the ring really deals
seats the way the exact count assumes. S1 checks it exhaustively on small
rings, S2 simulates the real ring (random 64-bit positions, the 5 nearest by
ring distance), S3 shows what ground ids do, S4 checks the exact law's
bounds at every size up to 400 holders. -/

/-- C(n,k) by the product formula: an independent reference, fast at any n. -/
def binom (n k : Nat) : Nat := Id.run do
  if k > n then return 0
  let mut x := 1
  for i in [0:k] do x := x * (n - i) / (i + 1)
  return x

def hypFast (a h : Nat) : Nat := binom a 3 * binom h 2 + binom a 4 * binom h 1 + binom a 5

def fmt (x : Float) : String :=
  let neg := x < 0
  let y := ((x.abs * 10000).round).toUInt64.toNat
  let frac := toString (y % 10000)
  s!"{if neg then "-" else ""}{y / 10000}.{"".pushn '0' (4 - frac.length)}{frac}"

def popcount (x n : Nat) : Nat := (List.range n).foldl (fun c i => if x.testBit i then c + 1 else c) 0

/-- S1. Every placement of A attackers on a ring of N slots. A route's five
nearest slots are a fixed set of five, so the chance it is read is the share
of placements with 3 or more attackers there. -/
def s1 : IO Unit := do
  let mut bad := 0
  let mut cases := 0
  for n in [5:15] do
    let mut tot := Array.replicate (n + 1) 0
    let mut hit := Array.replicate (n + 1) 0
    for m in [0:2 ^ n] do
      let a := popcount m n
      tot := tot.modify a (· + 1)
      if 3 ≤ popcount (m % 32) 5 then hit := hit.modify a (· + 1)
    for a in [0:n + 1] do
      let h := n - a
      cases := cases + 1
      let l := List.replicate a true ++ List.replicate h false
      let viaCombos := ((UnbSeats.combos 5 l).filter UnbSeats.reads).length
      if hit[a]! * binom n 5 != UnbSeats.hypNum a h * tot[a]!
         || tot[a]! != binom n a || viaCombos != UnbSeats.hypNum a h
         || UnbSeats.hypNum a h != hypFast a h || UnbSeats.choose n 5 != binom n 5 then
        bad := bad + 1
  IO.println s!"S1 ring, exact      {cases} (N, A) pairs, N = 5..14, all 2^N placements each: {bad} mismatches with the proved hypergeometric count"

/-- Ring distance between two 64-bit positions. -/
def ringDist (x y : UInt64) : UInt64 := min (x - y) (y - x)

/-- Indices of the 5 positions nearest x. -/
def nearest5 (pos : Array UInt64) (x : UInt64) : List Nat := Id.run do
  let mut best : List (UInt64 × Nat) := []
  for i in [0:pos.size] do
    let d := ringDist pos[i]! x
    if best.length < 5 || d < (best.getLast!).1 then
      let ins := (best.filter (·.1 ≤ d)) ++ [(d, i)] ++ (best.filter (·.1 > d))
      best := ins.take 5
  return best.map (·.2)

/-- S2. The real ring: N identities at random 64-bit positions (a hash), A
of them the attacker's, 20 routes at random points; repeat 1,000 times.
A mismatch is a measured capture rate more than 4 standard errors from the
exact law (errors from the spread across placements, so routes that share
holders are accounted for). -/
def s2 (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let trials := 1000
  let routes := 20
  IO.println "S2 ring, simulated  N identities at random positions, 20 routes x 1,000 placements per row"
  IO.println "   N    A   measured  exact(hyp)  binomial  meas-exact/SE  var vs independent  k=5R/N  max k  seat sum ok"
  for (n, a) in [(10, 4), (10, 6), (20, 8), (40, 20), (100, 40), (400, 160), (400, 280)] do
    let mut sum := 0.0
    let mut sumsq := 0.0
    let mut maxk := 0
    let mut seatBad := 0
    for _ in [0:trials] do
      let mut pos : Array UInt64 := #[]
      for _ in [0:n] do
        let (x, r1) := r.next; r := r1
        pos := pos.push x
      let mut held := Array.replicate n 0
      let mut got := 0
      for _ in [0:routes] do
        let (x, r1) := r.next; r := r1
        let seats := nearest5 pos x
        for i in seats do held := held.modify i (· + 1)
        if 3 ≤ (seats.filter (· < a)).length then got := got + 1
      let f := got.toFloat / routes.toFloat
      sum := sum + f
      sumsq := sumsq + f * f
      if held.foldl (· + ·) 0 != 5 * routes then seatBad := seatBad + 1
      maxk := max maxk (held.foldl max 0)
    let mean := sum / trials.toFloat
    let var := sumsq / trials.toFloat - mean * mean
    let se := Float.sqrt (var / trials.toFloat)
    let exact := (hypFast a (n - a)).toFloat / (binom n 5).toFloat
    let p := a.toFloat / n.toFloat
    let q := 1 - p
    let bin := 10 * p^3 * q^2 + 5 * p^4 * q + p^5
    let z := if se == 0 then 0 else (mean - exact) / se
    if z.abs > 4 || seatBad != 0 then bad := bad + 1
    -- variance of a trial's capture fraction if its 20 routes were independent
    let indep := exact * (1 - exact) / routes.toFloat
    IO.println s!"   {n}  {a}  {fmt mean}  {fmt exact}  {fmt bin}  {fmt z}  {fmt (var / indep)}  {fmt (5 * routes.toFloat / n.toFloat)}  {maxk}  {seatBad == 0}"
  IO.println s!"   {bad} mismatches with the exact law (|z| > 4) or seat sums other than 5R"
  return r

/-- S3. Ground ids. Positions are H(agentId) and agentId is free, so an
attacker can try ids offline until H lands where it wants. Here it puts 3
identities beside each of K target routes, among H honest identities at
random positions. -/
def s3 (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut allRead := 0
  let honest := 400
  let k := 10
  let fee := 7
  for _ in [0:200] do
    let mut pos : Array UInt64 := #[]
    let mut targets : Array UInt64 := #[]
    for _ in [0:k] do
      let (x, r1) := r.next; r := r1
      targets := targets.push x
    -- attacker identities first (indices < 3k), each 1..3 units from its target
    for t in targets do
      pos := (pos.push (t + 1)).push (t - 2) |>.push (t + 3)
    for _ in [0:honest] do
      let (x, r1) := r.next; r := r1
      pos := pos.push x
    let mut seats : List (Nat × Nat) := []
    let mut readList : List Nat := []
    for j in [0:k] do
      let s := nearest5 pos targets[j]!
      for i in s do if i < 3 * k then seats := (i, j) :: seats
      if 3 ≤ (s.filter (· < 3 * k)).length then readList := j :: readList
    -- the proved bound, on what was measured
    let cost := fee * seats.length
    if readList.length == k then allRead := allRead + 1
    if 3 * fee * readList.length > cost
       || readList.any (fun j => UnbSeats.countBy Prod.snd seats j < 3) then bad := bad + 1
  IO.println s!"S3 ground ids       200 rings of {honest} honest ids: 30 ground ids read all 10 target routes in {allRead} of 200; {bad} violations of the fee bound (cost >= 3f per route read)"
  -- for contrast: the same 30 identities at random positions
  let p := 30.0 / 430.0
  let q := 1 - p
  IO.println s!"   same 30 at random positions: each route read with chance {fmt ((hypFast 30 400).toFloat / (binom 430 5).toFloat)} (binomial {fmt (10 * p^3 * q^2 + 5 * p^4 * q + p^5)})"
  return r

/-- S4. The exact law at every size up to 400 holders: do the binomial
bounds that were proved (identities ≥ 1.9 x fraction read; fraction read ≤
1.25 x share) also hold for it? Where are 50% and 99%? -/
def s4 : IO Unit := do
  let mut v1 : List (Nat × Nat) := []
  let mut v2 : List (Nat × Nat) := []
  let mut minRatio := 1000.0
  let mut maxShare := 0.0
  for n in [5:401] do
    let c5 := binom n 5
    for a in [1:n] do
      let h := n - a
      let num := hypFast a h
      if 19 * h * num > 10 * a * c5 then v1 := (n, a) :: v1
      if 4 * n * num > 5 * a * c5 then v2 := (n, a) :: v2
      if num > 0 && n ≥ 20 then
        let c := num.toFloat / c5.toFloat
        minRatio := min minRatio ((a.toFloat / h.toFloat) / c)
        maxShare := max maxShare (c / (a.toFloat / n.toFloat))
  IO.println s!"S4 exact law, N = 5..400, every A. Identities >= 1.9 x fraction read fails at (N, A) = {v1.reverse}; fraction read <= 1.25 x share fails at {v2.reverse}"
  IO.println s!"   from N = 20 up: lowest (A/H)/c = {fmt minRatio}, highest c/p = {fmt maxShare} (binomial: about 1.996 and 1.198)"
  for h in [200, 1000] do
    let mut a50 := 0
    let mut a99 := 0
    let mut a := 0
    while a99 == 0 do
      a := a + 1
      let c := (hypFast a h).toFloat / (binom (a + h) 5).toFloat
      if a50 == 0 && c ≥ 0.5 then a50 := a
      if c ≥ 0.99 then a99 := a
    IO.println s!"   H = {h} honest: half the routes needs A = {a50}, 99% needs A = {a99} ({fmt (a99.toFloat / h.toFloat)} x H)"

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
  s1
  let s : Rng := ⟨20261026⟩
  let s ← s2 s
  let _ ← s3 s
  s4

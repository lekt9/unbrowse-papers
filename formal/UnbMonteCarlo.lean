/-
  Monte Carlo over the Lean model itself (formal/UnbEconomy.lean, the launch
  rules of formal/UnbLaunch.lean in tests L1-L10, and the route pool, stake-only
  bond and verifier rules of formal/UnbPool.lean and formal/UnbVerify.lean in
  tests P1-P6 and T7b). Tests whose rule was later retired still run, and say
  so in their line ("history: retired by §NN"); they check the model, not a
  current rule.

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
import UnbLaunch
import UnbPool
import UnbVerify
import UnbRecent
import UnbBid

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
  IO.println s!"T7 zero-stake start (history: target withholding retired by §85) {n} entries starting at pledge 0: {bad} violations (withheld over claimed, pledge past requirement, paid under half, or a mismatch with the reference); {reached} reached their requirement"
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
  IO.println s!"T8 refund right (history: replaced by the free-failure cap, §70.1) {n} payer records: {bad} violations (right granted wrongly, a failed line paying other than the holders' 5% with the right or the whole fee without it, or avoidance above 25% of fees); {withRight} held the right"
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
  IO.println s!"S1 ring, exact (history: retired by §51) {cases} (N, A) pairs, N = 5..14, all 2^N placements each: {bad} mismatches with the proved hypergeometric count"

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
  IO.println "S2 ring, simulated (history: retired by §51)  N identities at random positions, 20 routes x 1,000 placements per row"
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
  IO.println s!"S3 ground ids (history: retired by §51) 200 rings of {honest} honest ids: 30 ground ids read all 10 target routes in {allRead} of 200; {bad} violations of the fee bound (cost >= 3f per route read)"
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
  IO.println s!"S4 (history: retired by §51) exact law, N = 5..400, every A. Identities >= 1.9 x fraction read fails at (N, A) = {v1.reverse}; fraction read <= 1.25 x share fails at {v2.reverse}"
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

/-! ## L. Launch (UnbLaunch.lean, spec §47.1 and §48)

Each test runs random inputs through the definitions the launch theorems are
about and compares them with a reference written the way a contract or the
launch simulation would be (an array of balances, a set of paid ids, Int
arithmetic), and with the theorem statements. -/

/-- L1. The supply ledger: random genesis allocations and random sequences of
distributions, rewards, swaps, burns, bonds and forfeits. Reference: an array
of eight balances and a transfer that happens only when the source covers it. -/
def l1 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut paidOut := 0
  let mut cap := 0
  for _ in [0:n] do
    let (S, r1) := r.price; r := r1
    let (fb, r2) := r.below 8001; r := r2  -- the founder account at 0% to 80%, beside the 20% reserve (Unbrowse 40% since spec §65)
    let (tb, r3) := r.below (10000 - fb - 2000 + 1); r := r3
    let g := UnbLaunch.genesis S fb 2000 tb
    if g.total != S then bad := bad + 1
    -- reference balances: founder, founderBonded, reserve, treasury, pool, indexers, bonded, burned
    let mut acc : Array Nat := #[g.founder, 0, g.reserve, g.treasury, g.pool, 0, 0, 0]
    let (k, r4) := r.below 60; r := r4
    let mut ops : List UnbLaunch.LOp := []
    let mut refReward := 0
    let mut refDist := 0
    let mut burnedOk := true
    let mut founderOk := true
    for _ in [0:k] do
      let (kind, r5) := r.below 11; r := r5
      let (big, r6) := r.chance 10; r := r6
      let (x, r7) := r.below (if big then S + 2 else S / 20 + 2); r := r7
      -- (source, destination, op)
      let (src, dst, op) : Nat × Nat × UnbLaunch.LOp := match kind with
        | 0 => (0, 5, .distribute x) | 1 => (2, 5, .reward x) | 2 => (4, 5, .buy x)
        | 3 => (5, 4, .sell x) | 4 => (4, 7, .burnFee x) | 5 => (5, 6, .lock x)
        | 6 => (6, 5, .unlock x) | 7 => (6, 7, .forfeit x) | 8 => (0, 1, .founderLock x)
        | 9 => (1, 0, .founderUnlock x) | _ => (1, 7, .founderForfeit x)
      let before := acc
      if x ≤ acc[src]! then
        acc := (acc.set! src (acc[src]! - x)).set! dst (acc[dst]! + x)
        if src == 2 then refReward := refReward + x
        if src == 0 && dst == 5 then refDist := refDist + x
        if src == 2 then refDist := refDist + x
      if acc[7]! < before[7]! then burnedOk := false
      if acc[0]! + acc[1]! > before[0]! + before[1]! then founderOk := false
      ops := ops ++ [op]
    let fin := UnbLaunch.lrun g ops
    let refFin : UnbLaunch.Supply := ⟨acc[0]!, acc[1]!, acc[2]!, acc[3]!, acc[4]!, acc[5]!, acc[6]!, acc[7]!⟩
    let circ0 := g.circulating
    if fin != refFin || fin.total != S || !burnedOk || !founderOk
       || UnbLaunch.rewardsPaid g ops != refReward || refReward > S * 2000 / 10000
       || UnbLaunch.distributedTotal g ops != refDist
       || fin.circulating > circ0 + refDist
       || UnbLaunch.founderShareBps fin > UnbLaunch.founderShareBps g then bad := bad + 1
    paidOut := paidOut + refReward
    cap := cap + g.reserve
  IO.println s!"L1 launch ledger (history: reserve 10% since §68) {n} genesis allocations (founder account 0-80%, Unbrowse 40% inside the range; reserve 20%) x up to 60 random operations: {bad} violations (supply changed, a mismatch with the reference, burned shrinking, the founder gaining, circulating growing beyond distribution, or the reserve paying over its 20%); reserve paid out {if cap == 0 then 0 else paidOut * 100 / cap}% of its allocations in all"
  return r

/-- L2. The bond price rule in UNB. Reference in Int arithmetic, rounding the
change toward zero as the contract does. -/
def l2 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut clamped := 0
  for _ in [0:n] do
    let (floor, r1) := r.below 100000; r := r1
    let (B, r2) := r.price; r := r2
    let (α, r3) := r.below 2501; r := r3
    let (nj, r4) := r.below 2000; r := r4
    let (f, r5) := r.below 20; r := r5
    let (jb, r6) := r.below 200; r := r6
    let fall := 1250
    let J := nj + 10 * f
    let refRaw : Int :=
      if jb == 0 then (B : Int)
      else if jb ≤ J then (B : Int) + ((B * α * (J - jb) / (10000 * jb) : Nat) : Int)
      else (B : Int) - ((B * α * (jb - J) / (10000 * jb) : Nat) : Int)
    let refRaw : Nat := max floor refRaw.toNat
    let refJoin := max B refRaw
    let refClose := max refRaw (B - B * fall / 10000)
    let jp := UnbLaunch.joinPrice floor α B nj f jb
    let cp := UnbLaunch.closePrice floor α fall B nj f jb
    if jp != refJoin || cp != refClose || jp < floor || cp < floor || jp < B
       || UnbLaunch.joinPrice floor α B (nj + 1) f jb < jp
       || UnbLaunch.joinPrice floor α B nj (f + 1) jb < jp
       || UnbLaunch.closePrice floor α fall B (nj + 1) f jb < cp
       || UnbLaunch.closePrice floor α fall B nj (f + 1) jb < cp
       || 10000 * cp < (10000 - fall) * B
       || (α ≤ fall && cp != refRaw) then bad := bad + 1
    if cp != refRaw then clamped := clamped + 1
  IO.println s!"L2 bond price (history: retired by §85) {n} epochs (alpha 0-25%, fall limit 12.5%): {bad} violations (a mismatch with the reference, under the floor, a join under the opening price, more joins or frauds lowering it, or a fall over 12.5%); the 12.5% clamp bound in {clamped} (only where alpha > 12.5%)"
  return r

/-- Least payment the product check accepts: ⌈10000·y·d / ((x − d)(10000 − f))⌉. -/
def ceilDiv (a b : Nat) : Nat := (a + b - 1) / b

/-- L3. The pool's buy cost: random reserves, sizes and fees. -/
def l3 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut splits := 0
  let mut worst := 0       -- largest (2 cost(d)) - cost(2d) seen
  for _ in [0:n] do
    let (x, r1) := r.price; r := r1
    let x := x + 2
    let (y, r2) := r.price; r := r2
    let (fee, r3) := r.below 1001; r := r3
    let (d, r4) := r.below x; r := r4
    let den := (x - d) * (10000 - fee)
    let least := ceilDiv (10000 * y * d) den
    let c := UnbLaunch.buyCost fee x y d
    -- reference product check, as the contract writes it
    let refK (i : Nat) : Bool := d < x && 10000 * x * y ≤ (x - d) * (10000 * (y + i) - fee * i)
    if (c != least && c != least + 1) || !UnbLaunch.kCheck fee x y d c || !(refK c)
       || UnbLaunch.kCheck fee x y d least != refK least || !(refK least)
       || (least > 0 && refK (least - 1)) || y * d ≥ c * (x - d) then bad := bad + 1
    -- superlinearity
    if 2 * d < x then
      let c2 := UnbLaunch.buyCost fee x y (2 * d)
      if 2 * c > c2 + 1 then bad := bad + 1
      if 2 * c > c2 then worst := max worst (2 * c - c2)
    -- k Sybil bonds of N at once
    let (k, r5) := r.below 50; r := r5
    let N := if k == 0 then 0 else d / (k + 1)
    if k * N < x then
      if k * UnbLaunch.buyCost fee x y N > UnbLaunch.buyCost fee x y (k * N) + (k - 1)
         || y * (k * N) ≥ UnbLaunch.buyCost fee x y (k * N) * (x - k * N) then bad := bad + 1
    -- the same total bought in pieces, each at the quote of the pool as left
    let (pieces, r6) := r.below 8; r := r6
    let mut px := x
    let mut py := y
    let mut D := 0
    let mut P := 0
    let mut buys : List (Nat × Nat) := []
    for _ in [0:pieces + 1] do
      let (dd, r7) := r.below (d / (pieces + 1) + 1); r := r7
      if dd < px then
        let ci := UnbLaunch.buyCost fee px py dd
        buys := buys ++ [(dd, ci)]
        px := px - dd; py := py + ci; D := D + dd; P := P + ci
    if y * D > (x - D) * P then bad := bad + 1
    splits := splits + 1
  IO.println s!"L3 pool buy cost    {n} pools (fee 0-10%), sizes, Sybil batches and split purchases ({splits}): {bad} violations (quote not the least accepted payment or one more, under the bound y*d/(x-d), 2 cost(d) > cost(2d) + 1, k bonds at once under k x one bond less k - 1, or a split purchase under the one-shot bound); largest rounding gap 2 cost(d) - cost(2d) seen: {worst}"
  return r

/-- L4. The switch rule with the shrunk pass rate as the bound. -/
def l4 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut switched := 0
  let lcb := UnbLaunch.shrunkRate 10
  for _ in [0:n] do
    let (len, r1) := r.below 60; r := r1
    let (pPass, r2) := r.below 101; r := r2
    let mut us : List UnbLaunch.Use := []
    for _ in [0:len] do
      let (cnt, r3) := r.chance 70; r := r3
      let (ps, r4) := r.chance pPass; r := r4
      us := us ++ [⟨cnt, ps⟩]
    let (inc, r5) := r.below 10001; r := r5
    let δ := 200
    -- reference: count by hand
    let mut p := 0
    let mut u := 0
    for x in us do
      if x.counts then
        u := u + 1
        if x.passed then p := p + 1
    let refSw := inc + δ < p * 10000 / (u + 10)
    let sw := UnbLaunch.switches lcb inc δ us
    if sw != refSw then bad := bad + 1
    -- linked uses inserted anywhere change nothing
    let (m, r6) := r.below 20; r := r6
    let mut us2 := us
    for _ in [0:m] do
      let (pos, r7) := r.below (us2.length + 1); r := r7
      let (ps, r8) := r.chance 50; r := r8
      us2 := us2.take pos ++ [⟨false, ps⟩] ++ us2.drop pos
    if UnbLaunch.switches lcb inc δ us2 != sw then bad := bad + 1
    -- more counted passes never lose the switch
    let (k, r9) := r.below 20; r := r9
    if sw && !UnbLaunch.switches lcb inc δ (us ++ List.replicate k ⟨true, true⟩) then bad := bad + 1
    -- ties and losses go to the earlier listing
    if !refSw && UnbLaunch.defaultPick lcb inc δ 1 2 us != 1 then bad := bad + 1
    if refSw && UnbLaunch.defaultPick lcb inc δ 1 2 us != 2 then bad := bad + 1
    if sw then switched := switched + 1
  IO.println s!"L4 switch rule      {n} challenger records (bound = shrunk pass rate, delta 2%): {bad} violations (a mismatch with the reference, linked uses changing the decision, added passes losing the switch, or a tie not going to the earlier listing); {switched} switched"
  return r

/-- L5. The shape-hash rebuttal on small random logs. -/
def l5 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut voided := 0
  for _ in [0:n] do
    let (flagMask, r1) := r.below 64; r := r1
    let flagged : Nat → Bool := fun i => (flagMask >>> i) % 2 == 1
    let (len, r2) := r.below 12; r := r2
    let mut passes : List UnbLaunch.Report := []
    for _ in [0:len] do
      let (a, r3) := r.below 6; r := r3
      let (v, r4) := r.below 2; r := r4
      let (s, r5) := r.below 3; r := r5
      let (w, r6) := r.below 2; r := r6
      let (t, r7) := r.below 20; r := r7
      passes := passes ++ [⟨a, v, s, w, t⟩]
    let (a, r8) := r.below 6; r := r8
    let (v, r9) := r.below 2; r := r9
    let (s, r10) := r.below 3; r := r10
    let (w, r11) := r.below 2; r := r11
    let (t, r12) := r.below 20; r := r12
    let rep : UnbLaunch.Report := ⟨a, v, s, w, t⟩
    -- reference
    let mut conc := false
    let mut sameVW := false
    let mut sameShape := false
    let mut earlier := false
    for p in passes do
      if p.version == v && p.window == w then
        sameVW := true
        if p.shape == s then sameShape := true
        if p.shape == s && !flagged p.payer && p.payer != a then conc := true
      if p.payer == a && p.version == v && p.time < t then earlier := true
    let refV := conc && earlier
    let got := UnbLaunch.voids flagged passes rep
    if got != refV || (got && !sameShape) || (got && !sameVW) then bad := bad + 1
    if got then voided := voided + 1
  IO.println s!"L5 rebuttal         {n} failure claims against random pass logs: {bad} violations (a mismatch with the reference, or a claim voided with no concurrent pass on the same version, window and shape hash); {voided} voided"
  return r

/-- L6. Schedules and reserve bounty rewards. -/
def l6 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  for _ in [0:n] do
    -- schedules
    let (A, r1) := r.price; r := r1
    let (T, r2) := r.below 61; r := r2
    let (T1, r3) := r.below (T + 1); r := r3
    let (sb, r4) := r.below 10001; r := r4
    let (t, r5) := r.below 80; r := r5
    let refLin := if T ≤ t then A else A * t / T
    let a := A * sb / 10000
    let refFront := if t < T1 then a * t / T1 else if t < T then a + (A - a) * (t - T1) / (T - T1) else A
    let lin := UnbLaunch.linearRelease A T t
    let fr := UnbLaunch.frontRelease A sb T1 T t
    if lin != refLin || fr != refFront || lin > A || fr > A
       || UnbLaunch.linearRelease A T (t + 1) < lin || UnbLaunch.frontRelease A sb T1 T (t + 1) < fr
       || UnbLaunch.linearRelease A T T != A || UnbLaunch.frontRelease A sb T1 T T != A then
      bad := bad + 1
    -- demand-matched
    let (cap, r6) := r.below 1000; r := r6
    let (np, r7) := r.below 30; r := r7
    let mut ds : List Nat := []
    for _ in [0:np] do
      let (d, r8) := r.below 1500; r := r8
      ds := ds ++ [d]
    let (A2, r9) := r.below 20000; r := r9
    let mut left := A2
    let mut cum : Array Nat := #[0]
    for d in ds do
      let x := min (min d cap) left
      left := left - x
      cum := cum.push (cum.back! + x)
    for i in [0:np + 1] do
      let got := UnbLaunch.demandReleased A2 cap ds i
      if got != cum[i]! || got > A2 || (i > 0 && got < cum[i - 1]!) then bad := bad + 1
    -- reserve bounty rewards: 20 posted bounties, funder 0, 1-5 days of claims
    let mut posted : Array UnbLaunch.Posted := #[]
    for _ in [0:20] do
      let (rw, r10) := r.below 500; r := r10
      let (acc, r11) := r.chance 70; r := r11
      let (win, r12) := r.below 5; r := r12
      posted := posted.push ⟨rw, acc, win⟩
    let post : Nat → UnbLaunch.Posted := fun i => posted.getD i ⟨0, false, 0⟩
    let (R, r13) := r.below 5000; r := r13
    let (budget, r14) := r.below 1500; r := r14
    let (nd, r15) := r.below 5; r := r15
    let mut days : List (List Nat) := []
    for _ in [0:nd + 1] do
      let (nc, r16) := r.below 30; r := r16
      let mut ids : List Nat := []
      for _ in [0:nc] do
        let (i, r17) := r.below 24; r := r17
        ids := ids ++ [i]
      days := days ++ [ids]
    -- reference
    let mut res := R
    let mut paidSet : Array Bool := Array.replicate 24 false
    let mut take : Array Nat := Array.replicate 5 0
    let mut dayOk := true
    for ids in days do
      let mut leftDay := budget
      let mut dayPaid := 0
      for i in ids do
        let b := post i
        if b.accepted && !paidSet[i]! && b.winner != 0 && b.reward ≤ leftDay && b.reward ≤ res then
          paidSet := paidSet.set! i true
          res := res - b.reward
          leftDay := leftDay - b.reward
          dayPaid := dayPaid + b.reward
          take := take.modify b.winner (· + b.reward)
      if dayPaid > budget then dayOk := false
    let st := UnbLaunch.rRun post 0 budget ⟨R, 0, []⟩ days
    let total := UnbLaunch.paidOn post st.spent
    let mut takeOk := true
    for w in [0:5] do
      if UnbLaunch.takeOf post w st.spent != take[w]! then takeOk := false
    if st.reserve != res || total != R - res || total > R || !dayOk || !takeOk
       || take[0]! != 0 || !st.spent.Nodup then bad := bad + 1
  IO.println s!"L6 schedules, rewards {n} linear/front-loaded/demand-matched schedules and reserve bounty runs: {bad} violations (a mismatch with the reference, a schedule going backwards, over its allocation or short of it at T, a day over budget, rewards over the reserve, a bounty paid twice, or the funder paid)"
  return r

/-- L7. The seat bond tied to the UNB its route burned (UnbLaunch section 7):
random burn histories on random price paths. Reference: the burn share as a
contract computes it (the fee less the four shares), the pool's product check
written out (the UNB a swap takes must pass it, and one unit more must not),
the window and the requirement in multiplication form, and the seat's state
machine on plain fields with -1 for "not short". -/
def l7 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut rose := 0
  let mut reassignedN := 0
  let mut swaps := 0
  for _ in [0:n] do
    let (fee, r1) := r.below 701; r := r1            -- pool fee 0-7%
    let (floor, r2) := r.below 100000; r := r2
    let (m, r3) := r.below 30001; r := r3            -- m 0-300%
    let (now, r4) := r.below 90; r := r4
    let (k, r5) := r.below 40; r := r5
    let (x0, r6) := r.below 1000000000000; r := r6
    let (y0, r7) := r.below 1000000000; r := r7
    let mut px := x0 + 1
    let mut py := y0 + 1
    let mut hs : List UnbLaunch.Burn := []
    let mut refB := 0
    for _ in [0:k] do
      let (t, r8) := r.below 90; r := r8
      let (p, r9) := r.price; r := r9
      let (dx, r10) := r.below (px / 5 + 1); r := r10
      let (dy, r11) := r.below (py / 5 + 1); r := r11
      let (upx, r12) := r.chance 50; r := r12
      let (upy, r13) := r.chance 50; r := r13
      px := if upx then px + dx else max 1 (px - dx)
      py := if upy then py + dy else max 1 (py - dy)
      hs := hs ++ [⟨t, p, px, py⟩]
      let burnRef := p - (p * 5500 / 10000 + p * 3000 / 10000 + 2 * (p * 500 / 10000))
      let out := UnbLaunch.unbOut fee px py burnRef
      let refK (d : Nat) : Bool :=
        d < px && 10000 * px * py ≤ (px - d) * (10000 * (py + burnRef) - fee * burnRef)
      swaps := swaps + 1
      if burnRef != burnShare p || !(refK out) || (out + 1 < px && refK (out + 1))
         || UnbLaunch.kCheck fee px py out burnRef != refK out then bad := bad + 1
      if t ≤ now && now < t + 30 then refB := refB + out
    let b30 := UnbLaunch.burnedIn fee now 30 hs
    let req := UnbLaunch.seatReq floor m b30
    -- reference requirement: the largest of floor and the q with q * 10000 ≤ refB * m < (q + 1) * 10000
    let q := refB * m / 10000
    let refReq := if floor ≥ q then floor else q
    if b30 != refB || req != refReq || q * 10000 > refB * m || (q + 1) * 10000 ≤ refB * m
       || req < floor || UnbLaunch.seatReq floor m (b30 + 1) < req
       || UnbLaunch.seatReq floor (m + 1) b30 < req then bad := bad + 1
    -- the same fees after a price fall: more UNB and less USDC in the pool at each burn
    let (a, r14) := r.below 300; r := r14
    let (c, r15) := r.below 100; r := r15
    let hs' := hs.map fun b => { b with x := b.x + b.x * a / 100, y := b.y - b.y * c / 100 }
    let req' := UnbLaunch.seatReq floor m (UnbLaunch.burnedIn fee now 30 hs')
    if req' < req then bad := bad + 1
    if req' > req then rose := rose + 1
    -- a wallet's seats: the sum, and monotone in seats held
    let (ns, r16) := r.below 8; r := r16
    let mut seats : List Nat := []
    let mut refW := 0
    for _ in [0:ns] do
      let (s, r17) := r.below 10000000; r := r17
      seats := seats ++ [s]
      refW := refW + max floor (s * m / 10000)
    let (cut, r18) := r.below (ns + 1); r := r18
    let w := UnbLaunch.walletReq floor m seats
    if w != refW || UnbLaunch.walletReq floor m (seats.take cut) > w || w < floor * ns then
      bad := bad + 1
    -- the seat's state machine: 30 events at non-decreasing epochs
    let (grace, r19) := r.below 6; r := r19
    let (b0, r20) := r.below 2000; r := r20
    let mut evs : List UnbLaunch.SeatEv := []
    let mut tt := 0
    for _ in [0:30] do
      let (kind, r21) := r.below 5; r := r21
      let (v, r22) := r.below 2000; r := r22
      if kind == 0 then
        evs := evs ++ [.topUp v]
      else
        let (dt, r23) := r.below 3; r := r23
        let (nx, r24) := r.below 10; r := r24
        let (nb, r25) := r.below 2000; r := r25
        tt := tt + dt
        evs := evs ++ [.epoch tt (v + v / 2) nx nb]
    let mut h := 0
    let mut bond := b0
    let mut ss : Int := -1
    let mut gen := 0
    let mut refunds := 0
    let mut inflow := 0
    for ev in evs do
      match ev with
      | .topUp x => bond := bond + x; inflow := inflow + x
      | .epoch t rq nx nb =>
        if bond ≥ rq then ss := -1
        else
          let start : Int := if ss < 0 then t else ss
          if (t : Int) - start ≤ grace then ss := start
          else
            refunds := refunds + bond; inflow := inflow + nb
            h := nx; bond := nb; ss := -1; gen := gen + 1
            reassignedN := reassignedN + 1
    let s0 : UnbLaunch.SeatSt := ⟨0, b0, none, 0⟩
    let (fin, ret) := UnbLaunch.seatRun grace s0 evs
    let finShort : Int := match fin.short with | none => -1 | some t0 => t0
    if fin.holder != h || fin.bond != bond || fin.gen != gen || finShort != ss || ret != refunds
       || UnbLaunch.seatIn grace s0 evs != inflow || fin.bond + ret != b0 + inflow then
      bad := bad + 1
  IO.println s!"L7 burn-tied bond (history: retired by §51, §85) {n} burn histories ({swaps} burns on random price paths, fee 0-7%, m 0-300%), wallets and seat runs: {bad} violations (a swap the pool's check refuses or that could take one unit more, a mismatch with the reference, a requirement under the floor or falling as burned30 or m rise, a requirement lower after a price fall for the same fees, a wallet sum wrong or lower with more seats, or a seat run mismatched or losing a bond); requirement rose after the fall in {rose}, {reassignedN} seats reassigned with the bond returned"
  return r

/-- L8. Starter bonds lent from the reserve (UnbLaunch section 8): random loan
event sequences. Reference: arrays of debts, accepted bounties and last
activity, the cap and the repayment checked in multiplication form, and the
ledger of section 8.1 run alongside. -/
def l8 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut issued := 0
  let mut recalled := 0
  let mut burnedN := 0
  let mut repaidFull := 0
  let mut blocked := 0
  for _ in [0:n] do
    let (R0, r1) := r.below 10000000; r := r1
    let (cap, r2) := r.below 5001; r := r2
    let (budget, r3) := r.below (R0 / 10 + 1); r := r3
    let (idle, r3b) := r.below 15; r := r3b
    let R : UnbLaunch.LoanRules := ⟨3, cap, budget, idle⟩
    let mut b := UnbLaunch.Book.init R0
    let mut l : UnbLaunch.LSupply := ⟨⟨0, 0, R0, 0, 0, 0, 0, 0⟩, 0, 0⟩
    -- reference
    let mut res := R0
    let mut out := 0
    let mut owed : Array Nat := Array.replicate 6 0
    let mut acc : Array Nat := Array.replicate 6 0
    let mut last : Array Nat := Array.replicate 6 0
    let mut now := 0
    let mut dayIss := 0
    let mut rewards := 0
    let mut lb := 0
    let mut ok := true
    for _ in [0:80] do
      let (kind, r4) := r.below 13; r := r4      -- about a third of events end the day
      let (w, r5) := r.below 6; r := r5
      let (v, r6) := r.below (R0 / 20 + 2); r := r6
      let ev : UnbLaunch.BEv := match kind with
        | 0 | 1 | 2 => .bounty w v | 3 | 4 => .issue w v | 5 => .recallIdle w
        | 6 => .fraud w | 7 => .active w | _ => .day
      -- reference step
      match ev with
      | .bounty w rw =>
        let p := min rw owed[w]!
        if rw ≤ res && owed[w]! ≤ out && (out - p) * 10000 ≤ (res - rw + p) * cap then
          if p > owed[w]! then ok := false
          res := res - rw + p; out := out - p; owed := owed.set! w (owed[w]! - p)
          acc := acc.set! w (acc[w]! + 1); last := last.set! w now; rewards := rewards + rw
          if p > 0 && owed[w]! == 0 then repaidFull := repaidFull + 1
        else blocked := blocked + 1
      | .issue w x =>
        if acc[w]! ≥ 3 && owed[w]! == 0 && x ≤ res && dayIss + x ≤ budget
           && (out + x) * 10000 ≤ (res - x) * cap then
          res := res - x; out := out + x; owed := owed.set! w x; dayIss := dayIss + x
          last := last.set! w now; issued := issued + 1
      | .recallIdle w =>
        if now - last[w]! ≥ idle && owed[w]! ≤ out then
          if owed[w]! > 0 then recalled := recalled + 1
          res := res + owed[w]!; out := out - owed[w]!; owed := owed.set! w 0
      | .fraud w =>
        if owed[w]! ≤ out then
          if owed[w]! > 0 then burnedN := burnedN + 1
          lb := lb + owed[w]!; out := out - owed[w]!; owed := owed.set! w 0
      | .active w => last := last.set! w now
      | .day => now := now + 1; dayIss := 0
      let lops := ev.toOps R b
      let paidL := UnbLaunch.rewardsPaidL l lops
      let rewBefore := b.rewards
      l := UnbLaunch.llrun l lops
      b := UnbLaunch.bstep R b ev
      if paidL + rewBefore != b.rewards then ok := false
      -- compare and check the invariants after every event
      let mut sumOwed := 0
      for i in [0:6] do
        sumOwed := sumOwed + owed[i]!
        if b.owed i != owed[i]! || b.accepted i != acc[i]! || b.lastActive i != last[i]! then ok := false
        if owed[i]! > 0 && acc[i]! < 3 then ok := false
      if b.reserve != res || b.out != out || b.now != now || b.dayIssued != dayIss
         || b.rewards != rewards || b.loanBurned != lb then ok := false
      if out != sumOwed || out * 10000 > res * cap || dayIss > budget
         || res + out + lb + rewards != R0 then ok := false
      if l.s.reserve != res || l.lent != out || l.loanBurned != lb || l.total != R0 then ok := false
    if !ok then bad := bad + 1
  IO.println s!"L8 starter bonds (history: retired by §73) {n} loan books x 80 random events, about 25 days each (reserve to 10M, cap 0-50%, min 3 accepted, recall after 0-14 idle days): {bad} violations (a mismatch with the reference or the ledger, outstanding over the cap, a day over budget, a debt held under 3 accepted bounties, outstanding not the sum of debts, a repayment over the debt, or reserve + outstanding + burned from loans != reserve - rewards); {issued} loans issued, {repaidFull} repaid in full, {recalled} recalled, {burnedN} burned, {blocked} rewards held back (cap or reserve)"
  return r

/-- L9. Builders UNB and Unbrowse's own UNB (UnbLaunch section 9; spec §65):
random operation sequences, the own part with a TGE part and a vesting part. Reference: an array of seven balances, the vesting rule written
out, and a log of where each unit leaving the earmarked part went. -/
def l9 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut toIdx := 0
  let mut ownSold := 0
  for _ in [0:n] do
    let (own, r1) := r.below 100000000; r := r1
    let (tge, r1b) := r.below 100000000; r := r1b
    let (cliff, r2) := r.below 25; r := r2
    let (dur, r3) := r.below 48; r := r3
    let V : UnbLaunch.Vest := ⟨tge, own, cliff, dur + 1⟩
    let (em, r4) := r.below 100000000; r := r4
    let (pool, r5) := r.below 100000000; r := r5
    let (idx, r6) := r.below 10000000; r := r6
    let e0 : UnbLaunch.ESupply := ⟨em, 0, tge + own, 0, pool, idx, 0, 0, 0⟩
    -- reference: em, emBonded, own (TGE part + vesting part), pool, indexers, bonded, burned
    let mut a : Array Nat := #[em, 0, tge + own, pool, idx, 0, 0]
    let mut released := 0
    let mut now := 0
    let mut ops : List UnbLaunch.EOp := []
    let mut ok := true
    let mut poolIn := 0
    let mut poolOut := 0
    let mut emOut := 0
    for _ in [0:60] do
      let (kind, r7) := r.below 14; r := r7
      let (big, r8) := r.chance 10; r := r8
      let (x, r9) := r.below (if big then 200000000 else 10000000); r := r9
      let (op, src, dst) : UnbLaunch.EOp × Nat × Nat := match kind with
        | 0 => (.emReward x, 0, 4) | 1 => (.emLock x, 0, 1) | 2 => (.emUnlock x, 1, 0)
        | 3 => (.emHandover x, 1, 5) | 4 => (.emForfeit x, 1, 6) | 5 => (.ownSell x, 2, 3)
        | 6 => (.ownGive x, 2, 4) | 7 => (.buy x, 3, 4) | 8 => (.sell x, 4, 3)
        | 9 => (.burnFee x, 3, 6) | 10 => (.lock x, 4, 5) | 11 => (.unlock x, 5, 4)
        | 12 => (.forfeit x, 5, 6) | _ => (.tick, 0, 0)
      let before := a
      if kind == 13 then now := now + 1
      else
        let vested := tge + (if now < cliff then 0 else min own (own * (now - cliff) / (dur + 1)))
        let allowed := x ≤ a[src]! && (src != 2 || released + x ≤ vested)
        if allowed then
          a := (a.set! src (a[src]! - x)).set! dst (a[dst]! + x)
          if src == 2 then released := released + x
          if dst == 3 then poolIn := poolIn + x
          if src == 3 then poolOut := poolOut + x
          if src ≤ 1 && dst ≥ 4 then emOut := emOut + x
          if src ≤ 1 && dst == 4 then toIdx := toIdx + x
          if src == 2 && dst == 3 then ownSold := ownSold + x
        -- where earmarked UNB may go: indexers, their bonds, or burned
        if a[0]! + a[1]! < before[0]! + before[1]! && (dst == 3 || a[3]! != before[3]!) then ok := false
        if a[3]! > before[3]! && src ≤ 1 then ok := false
        let vestedNow := tge + (if now < cliff then 0 else min own (own * (now - cliff) / (dur + 1)))
        if released > vestedNow then ok := false
      ops := ops ++ [op]
    let fin := UnbLaunch.erun V e0 ops
    let ref : UnbLaunch.ESupply := ⟨a[0]!, a[1]!, a[2]!, released, a[3]!, a[4]!, a[5]!, a[6]!, now⟩
    let pin := UnbLaunch.poolInTotal V e0 ops
    if fin != ref || fin.total != e0.total || fin.earmarked > e0.earmarked
       || fin.earmarked + UnbLaunch.emToIndexersTotal V e0 ops + UnbLaunch.emBurnedTotal V e0 ops != e0.earmarked
       || e0.earmarked - fin.earmarked != emOut
       || pin.1 + pin.2 != poolIn || UnbLaunch.poolOutTotal V e0 ops != poolOut
       || fin.released > tge + treasuryVested own cliff (dur + 1) fin.now
       || fin.released > UnbLaunch.unlockSched V fin.now || !ok then bad := bad + 1
  IO.println s!"L9 builders and Unbrowse (history: replaced by §68) {n} sequences x 60 random operations (builders and Unbrowse's TGE and vesting parts up to 100M each, cliff 0-24, vesting 1-48 months): {bad} violations (a mismatch with the reference, supply changed, builders UNB reaching the pool or anything but indexers, their bonds or a fraud burn, the builders part growing, pool inflow not wallets' sells plus Unbrowse's sells, or Unbrowse's UNB released beyond its TGE part plus vesting); {toIdx} builders UNB handed to indexers as rewards, {ownSold} Unbrowse UNB sold to the pool as unlocked"
  return r

/-- L10. The adopted schedules (spec §68): the team's 80M of
1,000,000,000 UNB locked 3 months; treasury tranches of 50M (locked 3 months)
and 100M (locked 6 months); nothing at TGE. Checks the table values, monthly
monotonicity to month 60, the team never above 80M, Unbrowse (team plus
treasury) never above 230M and at 0 before month 3; then random sequences of
team sells and gifts under `teamVest`, against the schedule. -/
def l10 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let V := UnbLaunch.teamVest
  let sch := UnbLaunch.unlockSched V
  let ins := fun m => sch m + UnbLaunch.unlockSched UnbLaunch.treasury1Vest m
    + UnbLaunch.unlockSched UnbLaunch.treasury2Vest m
  if sch 0 != 0 || sch 2 != 0 || sch 3 != 80000000
     || ins 0 != 0 || ins 3 != 130000000 || ins 6 != 230000000 then bad := bad + 1
  for m in [0:61] do
    if sch m > sch (m + 1) || sch m > 80000000 || ins m > ins (m + 1) || ins m > 230000000 then bad := bad + 1
    if m < 3 && ins m != 0 then bad := bad + 1
  let mut maxPre := 0
  let mut sold := 0
  for _ in [0:n] do
    let e0 : UnbLaunch.ESupply := ⟨0, 0, 80000000, 0, 50000000, 0, 0, 0, 0⟩
    let mut ops : List UnbLaunch.EOp := []
    let mut e := e0
    for _ in [0:80] do
      let (kind, r1) := r.below 4; r := r1
      let (big, r2) := r.chance 10; r := r2
      let (x, r3) := r.below (if big then 80000000 else 30000000); r := r3
      let op : UnbLaunch.EOp := match kind with
        | 0 => .ownSell x | 1 => .ownGive x | 2 => .buy x | _ => .tick
      e := UnbLaunch.estep V e op
      ops := ops ++ [op]
      if e.released > sch e.now || e.released > 80000000 then bad := bad + 1
      if e.now < 3 && e.released != 0 then bad := bad + 1
      if e.now < 3 && e.released > maxPre then maxPre := e.released
    let fin := UnbLaunch.erun V e0 ops
    if fin != e || fin.total != e0.total || fin.own + fin.released != 80000000 then bad := bad + 1
    sold := sold + fin.released
  IO.println s!"L10 launch team and treasury schedule at months 0-61 and {n} sequences x 80 random operations (adopted: team 80M at month 3; treasury 50M at month 3, 100M at month 6; nothing at TGE): {bad} violations (a table value off, a schedule going backwards or above its line, any team or treasury UNB unlocked before month 3, or the team's released UNB above its schedule); most team UNB released before month 3: {maxPre} UNB"
  return r

/-! ## P. The route pool, the stake-only bond and verifiers (UnbPool, UnbVerify; spec §71, §73, §85, §91) -/

/-- P1. One passed line end to end, and the pool's pro-rata payout, against a
reference written the contract's way. -/
def p1 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut unstaked := 0
  for _ in [0:n] do
    let (p, r1) := r.price; r := r1
    let (k, r2) := r.below 8; r := r2
    let mut ss : List Nat := []
    for _ in [0:k] do
      let (z, r3) := r.below 3; r := r3
      let (x, r4) := if z == 0 then (0, r) else r.below 1000000; r := r4
      ss := ss ++ [x]
    -- reference (R4.1, R6.25, R6.9): 55/30/5/5/5, then 70/30, then half of the entry withheld
    let c := p * 11 / 20
    let s := p * 3 / 10
    let h := p / 20
    let q := p / 20
    let b := p - c - s - h - q
    let e := c * 7 / 10
    let pool := c - e
    let w := e / 2
    let f := UnbPool.lineFlow p
    if f != (s, h, q, b, e - w, w, pool) || s + h + q + b + (e - w) + w + pool != p then bad := bad + 1
    let S := ss.sum
    if S == 0 then
      unstaked := unstaked + 1
      -- no counted stake: the entry takes all of c
      if UnbPool.linePay c 0 0 true != c then bad := bad + 1
    else
      let pays := ss.map (fun x => UnbPool.payout pool x S)
      let ref := ss.map (fun x => pool * x / S)
      if pays != ref || pays.sum > pool then bad := bad + 1
      -- no wallet takes more than c on the line, served or not
      for x in ss do
        if UnbPool.linePay c x S true > c || UnbPool.linePay c x S false > c then bad := bad + 1
  IO.println s!"P1 line, end to end {n} lines at random prices and stakes (spec §71, §85): {bad} violations (a mismatch with the 55/30/5/5/5 -> 70/30 -> 50% reference, the parts not adding to the price, pool payouts over the pool, or a wallet paid more than the contributor share); {unstaked} on routes with no counted stake"
  return r

/-- Exact fractions, for the reference pro-rata share. -/
structure Frac where
  n : Nat
  d : Nat
  deriving Inhabited

def Frac.add (a b : Frac) : Frac := ⟨a.n * b.d + b.n * a.d, a.d * b.d⟩

/-- P2. The running sum per route (R6.26: `acc_r`, checkpoints `d_{a,r}`) against
exact pro-rata over random claims and stake changes. -/
def p2 (n : Nat) (r0 : Rng) : IO Rng := do
  let K := 1000000000000000000
  let mut r := r0
  let mut bad := 0
  let mut worst := 0
  for _ in [0:n] do
    let (m, r1) := r.below 5; r := r1
    let m := m + 1
    let mut st : Array Nat := Array.replicate m 0
    for i in [0:m] do
      let (x, r2) := r.below 100000; r := r2
      st := st.set! i x
    let mut dck : Array Nat := Array.replicate m 0
    let mut pend : Array Nat := Array.replicate m 0
    let mut segs : Array Nat := Array.replicate m 1
    let mut exact : Array Frac := Array.replicate m ⟨0, 1⟩
    let mut acc := 0
    let mut pooled := 0
    let (ev, r3) := r.below 30; r := r3
    for _ in [0:ev] do
      let (kind, r4) := r.below 3; r := r4
      if kind == 0 then
        -- a stake change: checkpoint, then the new stake
        let (i, r5) := r.below m; r := r5
        let (x, r6) := r.below 100000; r := r6
        pend := pend.set! i (pend[i]! + st[i]! * (acc - dck[i]!) / K)
        dck := dck.set! i acc
        st := st.set! i x
        segs := segs.set! i (segs[i]! + 1)
      else
        -- a claim adds P to the pool
        let (P, r7) := r.price; r := r7
        let S := st.foldl (· + ·) 0
        if S > 0 then
          pooled := pooled + P
          acc := acc + P * K / S
          for i in [0:m] do
            exact := exact.set! i (exact[i]!.add ⟨P * st[i]!, S⟩)
    let mut total := 0
    for i in [0:m] do
      let got := pend[i]! + st[i]! * (acc - dck[i]!) / K
      total := total + got
      let E : Frac := exact[i]!
      -- never more than the exact share, short of it by under one unit per checkpointed segment plus one
      if got * E.d > E.n || E.n ≥ (got + segs[i]! + 1) * E.d then bad := bad + 1
      let gap := E.n / E.d - got
      if gap > worst then worst := gap
    if total > pooled then bad := bad + 1
  IO.println s!"P2 pool accumulator {n} routes x up to 30 random claims and stake changes (R6.26): {bad} violations (a wallet paid over its exact pro-rata share, short of it by a checkpoint's rounding or more, or the stakers paid over the pool); largest shortfall {worst} units"
  return r

/-- P3. The withheld part across a claim's routes (spec §85 item 2). -/
def p3 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut dust := 0
  for _ in [0:n] do
    let (w, r1) := r.price; r := r1
    let (k, r2) := r.below 10; r := r2
    let mut xs : List Nat := []
    for _ in [0:k + 1] do
      let (x, r3) := r.price; r := r3
      xs := xs ++ [x]
    let T := xs.sum
    let ref := xs.map (fun x => if T == 0 then 0 else w * x / T)
    let sh := UnbPool.propShares w xs
    if sh != ref || sh.sum > w || (T > 0 && w ≥ sh.sum + xs.length)
       || (UnbPool.propExact w xs).sum != w then bad := bad + 1
    if T > 0 && w - sh.sum > dust then dust := w - sh.sum
  IO.println s!"P3 withheld split   {n} claims across 1-10 routes (spec §85 item 2): {bad} violations (a mismatch with the pro-rata reference, routes given more than was withheld, dust of a unit per route or more, or the dust-to-one-route variant not summing to the withheld part); largest dust {dust} units (where it goes is OPEN)"
  return r

/-- P4. The backing forfeit and the reporter's share (R6.16, R6.31, R6.32). -/
def p4 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut capped := 0
  for _ in [0:n] do
    let (o, r1) := r.below 1000000; r := r1
    let (z, r2) := r.below 5; r := r2
    let o := if z == 0 then 0 else o
    let (m, r3) := r.below 8; r := r3
    let mut bs : List UnbVerify.Backer := []
    for i in [0:m] do
      let (on, r4) := r.below 5000000; r := r4
      let (co, r5) := r.below 1000000; r := r5
      let (atF, r6) := r.below 6000000; r := r6
      let (un, r7) := r.below 1000000; r := r7
      let (rv, r8) := r.chance 70; r := r8
      bs := bs ++ [{ id := i, unassigned := un, onRoute := on, cooling := co, others := [un], atFraud := atF, reviewed := rv }]
    let (eq, r9) := r.chance 80; r := r9
    let (rt, r10) := r.chance 10; r := r10
    let pf := if eq then UnbVerify.Proof.equivocation else UnbVerify.Proof.credential
    let ts := UnbVerify.takes 10 o pf rt bs
    -- reference: exposure = min(atFraud, onRoute + cooling) if reviewed; capped at 10x own bond, pro rata
    let ex := bs.map (fun b => if b.reviewed then min b.atFraud (b.onRoute + b.cooling) else 0)
    let E := ex.sum
    let answer := eq && !rt
    let ref := ex.map (fun e => if !answer then 0 else if E ≤ 10 * o then e else e * (10 * o) / E)
    if ts != ref || ts.sum > 10 * o || (o == 0 && ts.sum != 0) then bad := bad + 1
    for (b, t) in bs.zip ts do
      if t > b.onRoute + b.cooling || (!b.reviewed && t != 0) then bad := bad + 1
    if answer && E > 10 * o then capped := capped + 1
    -- the reporter's share comes from the fraudster's own bond only, 25%
    let (v, r11) := r.below 1000000; r := r11
    let (paid, burned) := UnbVerify.fraudOutcome 2500 o 0 v ts.sum true
    if paid != o * 2500 / 10000 || paid + burned != o + v + ts.sum || paid > o then bad := bad + 1
  IO.println s!"P4 backing forfeit  {n} fraud proofs with up to 7 backers (R6.16, R6.31, R6.32): {bad} violations (a mismatch with the reference, backers losing over 10x the fraudster's own bond or anything when it had none, a backer losing more than its stake on the route or anything without a check through the entry, or the reporter paid other than 25% of the fraudster's own bond); the cap bound in {capped}"
  return r

/-- P5. Counting stake under spec §91, and the proposed recency rule (UnbRecent, not adopted). -/
def p5 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut dormant := 0
  for _ in [0:n] do
    let (added, r1) := r.below 1000; r := r1
    let (now, r2) := r.below 1200; r := r2
    let (last, r3) := r.below 1200; r := r3
    let (s, r4) := r.below 1000000; r := r4
    let (ch, r5) := r.chance 60; r := r5
    let (P, r6) := r.price; r := r6
    let (S0, r7) := r.below 1000000; r := r7
    let S := S0 + s
    let ref := if added < now && ch then s else 0
    let got := UnbVerify.countedOnceChecked added now s ch
    let rec_ := UnbRecent.countedRecent added last now 4 s ch
    if got != ref || rec_ > got || (!ch && UnbPool.payout P got S != 0)
       || (ch && added < now && UnbPool.payout P got S != P * s / S) then bad := bad + 1
    if ch && added < now && last + 4 < now then dormant := dormant + 1
  IO.println s!"P5 counting (§91)   {n} stakes: {bad} violations (a mismatch with the reference, unchecked stake earning, checked stake past its warm-up not earning its pro-rata part, or the proposed recency rule counting more); {dormant} were checked but idle over 4 epochs and still counted in full under §91 (the dormant-stake gap, UnbRecent)"
  return r

/-- T7b. Withholding with no target (spec §85, R6.9), and the swap ledger. -/
def t7b (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut broke := 0
  for _ in [0:n] do
    let (k, r1) := r.below 40; r := r1
    let mut ops : List UnbPool.WOp := []
    let mut cs : List Nat := []
    for _ in [0:k] do
      let (z, r2) := r.below 4; r := r2
      if z == 0 then
        let (ok, r3) := r.chance 50; r := r3
        ops := ops ++ [UnbPool.WOp.swap ok]
      else
        let (c, r4) := r.price; r := r4
        ops := ops ++ [UnbPool.WOp.claim c]
        cs := cs ++ [c]
    -- reference: half of every claim staked, the rest paid, whatever the swaps did
    let held := (cs.map (· / 2)).sum
    let paid := (cs.map (fun c => c - c / 2)).sum
    let st := UnbPool.wrun (fun x => x) ⟨0, 0, 0, 0⟩ ops
    if UnbPool.stakeAfter 0 cs != held || st.paid != paid || st.buffer + st.swapped != held
       || paid + held != cs.sum || 2 * paid > cs.sum + cs.length then bad := bad + 1
    -- the deployed rule: a claim over the swap cap is paid in full
    let cap := 1000000
    if (cs.map (UnbPool.buggyPay cap)).sum > paid then broke := broke + 1
  IO.println s!"T7b withholding (§85) {n} runs of claims and epoch swaps that succeed or fail: {bad} violations (the bond not the staked halves, the payout depending on the swaps, withheld USDC not in the buffer or swapped, or over half paid beyond one unit a claim); under the deployed pay-in-full-on-failed-swap rule {broke} runs paid out more"
  return r

/-- B1. The proposed stake ladder (UnbBid, PROPOSED): random tranche shapes, deposit
sequences, splits and restakes, against a per-unit reference loop. -/
def b1 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut early := 0
  for _ in [0:n] do
    let B := 10000
    let (mExtra, r1) := r.below 40001; r := r1
    let M := B + mExtra
    let (δ, r2) := r.below 5001; r := r2
    let (T0, r3) := r.below 300; r := r3
    let T := T0 + 1
    let (C, r4) := r.below 3000; r := r4
    let (a, r5) := r.below 800; r := r5
    let (b, r6) := r.below 800; r := r6
    let (gap, r7) := r.below 1500; r := r7
    let refW (c d : Nat) : Nat := Id.run do
      let mut acc := 0
      for x in [c:c + d] do
        acc := acc + max B (M - (x / T) * δ)
      return acc
    let w := UnbBid.W B M δ T C (a + b)
    let wa := UnbBid.W B M δ T C a
    let wb := UnbBid.W B M δ T (C + a) b
    let wl := UnbBid.W B M δ T (C + gap) (a + b)
    let wr := UnbBid.W B M δ T (C + (a + b) + gap) (a + b)
    if w != refW C (a + b) || w != wa + wb || wl > w || wr > w
       || B * (a + b) > w || w > M * (a + b)
       || UnbBid.W B B δ T C (a + b) != B * (a + b) then bad := bad + 1
    if a + b > 0 && wl < w then early := early + 1
  IO.println s!"B1 stake ladder (proposed) {n} random ladders, deposits, splits and restakes (UnbBid): {bad} violations (a mismatch with the per-unit reference, a split or many wallets weighing more, a later deposit or a restake weighing more, a weight outside 1x to the first tranche's multiple, or a flat ladder not pro rata); the same deposit weighed less when made later in {early}"
  return r

/-- P6. Early stake weighs more (spec §93, §94, R6.38): the fade against a direct
reference that halves by division, bounds, later-never-more, the flat case, splits and restaking. -/
def p6 (n : Nat) (r0 : Rng) : IO Rng := do
  let mut r := r0
  let mut bad := 0
  let mut above := 0
  for _ in [0:n] do
    let (m, r1) := r.below 190001; r := r1
    let M := 10000 + m
    let (hh, r2) := r.below 1000000000; r := r2
    let (z, r3) := r.below 20; r := r3
    let H := if z == 0 then 0 else hh + 1
    let (U, r4) := r.price; r := r4
    let (dU, r5) := r.price; r := r5
    let (a, r6) := r.price; r := r6
    let (b, r7) := r.price; r := r7
    let U' := U + dU
    let refH := fun (u : Nat) => if H == 0 then 0 else
      (if u / H ≥ 64 then 0 else (10000 / 2 ^ (u / H)) * (2 * H - u % H) / (2 * H))
    let m0 := UnbPool.earlyMult M U H
    let m1 := UnbPool.earlyMult M U' H
    let w := UnbPool.stakeWeight
    if UnbPool.earlyH U H != refH U || UnbPool.earlyH U' H != refH U'
       || m0 < 10000 || m0 > M || m1 > m0
       || UnbPool.earlyMult 10000 U H != 10000 || w a 10000 U H != a
       || w a M U H < a || w a M U H > a * M / 10000
       || w a M U H + w b M U H > w (a + b) M U H || w (a + b) M U H > w a M U H + w b M U H + 1
       || UnbPool.stakeWeight a M U' H > w a M U H then bad := bad + 1
    if m0 > 10000 then above := above + 1
  IO.println s!"P6 early weight (§94) {n} random multipliers (1x to 20x), half-lives, paid use and deposits: {bad} violations (a fade off the halving reference, a multiplier outside 1x to M, later paid use giving more weight, a flat multiplier not pro rata, stake under its UNB or over M times it, a split weighing more, or stake staked later weighing more); weighted above 1x in {above}"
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
  let l : Rng := ⟨20261027⟩
  let l ← l1 20000 l
  let l ← l2 100000 l
  let l ← l3 100000 l
  let l ← l4 20000 l
  let l ← l5 50000 l
  let l ← l6 5000 l
  let l ← l7 3000 l
  let l ← l8 3000 l
  let l ← l9 5000 l
  let _ ← l10 5000 l
  s1
  let s : Rng := ⟨20261026⟩
  let s ← s2 s
  let _ ← s3 s
  s4
  let p : Rng := ⟨20261104⟩
  let p ← p1 100000 p
  let p ← p2 2000 p
  let p ← p3 50000 p
  let p ← p4 20000 p
  let p ← p5 100000 p
  let p ← t7b 20000 p
  let _ ← b1 5000 p
  let _ ← p6 50000 ⟨20261105⟩
